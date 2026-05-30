// W32949 Server - Cloud storage + WebSocket real-time sync
const express = require('express');
const fs = require('fs');
const path = require('path');
const http = require('http');
const WebSocket = require('ws');

const app = express();
const PORT = process.env.PORT || 3000;

// ========== Data Storage - Auto-detect: Supabase (cloud) or Local File (dev) ==========
const SUPABASE_URL = process.env.SUPABASE_URL;
const SUPABASE_KEY = process.env.SUPABASE_KEY;
const USE_SUPABASE = !!(SUPABASE_URL && SUPABASE_KEY);

let supabase = null;
let readData, writeData;

if (USE_SUPABASE) {
  const { createClient } = require('@supabase/supabase-js');
  supabase = createClient(SUPABASE_URL, SUPABASE_KEY);
  console.log('[DB] Using Supabase cloud database');

  readData = async function() {
    const { data, error } = await supabase
      .from('app_data')
      .select('tasks, next_id, version')
      .eq('id', 1)
      .single();
    if (error || !data) {
      console.error('[DB] Read error:', error);
      return { tasks: [], nextId: 1, _version: 0 };
    }
    return {
      tasks: data.tasks || [],
      nextId: data.next_id || 1,
      _version: data.version || 0
    };
  };

  writeData = async function(data) {
    data._version = (data._version || 0) + 1;
    data._updatedAt = new Date().toISOString();
    const { error } = await supabase
      .from('app_data')
      .update({
        tasks: data.tasks,
        next_id: data.nextId,
        version: data._version,
        updated_at: data._updatedAt
      })
      .eq('id', 1);
    if (error) {
      console.error('[DB] Write error:', error);
      return false;
    }
    return true;
  };
} else {
  // Local filesystem storage
  const DATA_FILE = path.join(__dirname, 'data', 'tasks.json');
  console.log('[DB] Using local filesystem: ' + DATA_FILE);

  function ensureDataFile() {
    const dir = path.dirname(DATA_FILE);
    if (!fs.existsSync(dir)) fs.mkdirSync(dir, { recursive: true });
    if (!fs.existsSync(DATA_FILE)) {
      fs.writeFileSync(DATA_FILE, JSON.stringify({ tasks: [], nextId: 1, _version: 0 }, null, 2));
    }
  }

  readData = function() {
    ensureDataFile();
    try {
      const raw = fs.readFileSync(DATA_FILE, 'utf-8');
      const data = JSON.parse(raw);
      if (!data.tasks) data.tasks = [];
      if (!data.nextId) data.nextId = 1;
      if (data._version === undefined) data._version = 0;
      return data;
    } catch (e) {
      console.error('Error reading data:', e.message);
      return { tasks: [], nextId: 1, _version: 0 };
    }
  };

  writeData = function(data) {
    ensureDataFile();
    data._version = (data._version || 0) + 1;
    data._updatedAt = new Date().toISOString();
    try {
      fs.writeFileSync(DATA_FILE, JSON.stringify(data, null, 2));
      return true;
    } catch (e) {
      console.error('Error writing data:', e.message);
      return false;
    }
  };
}

// ========== HTTP + WebSocket ==========
const server = http.createServer(app);
const wss = new WebSocket.Server({ server });

let onlineCount = 0;

function broadcast(data) {
  const msg = JSON.stringify(data);
  wss.clients.forEach(function each(ws) {
    if (ws.readyState === WebSocket.OPEN) {
      ws.send(msg);
    }
  });
}

wss.on('connection', function connection(ws) {
  onlineCount++;
  console.log('[WS] Client connected, online:', onlineCount);
  readData().then(function(data) {
    ws.send(JSON.stringify({ type: 'init', version: data._version }));
  });
  ws.on('close', function() {
    onlineCount--;
    console.log('[WS] Client disconnected, online:', onlineCount);
  });
});

// ========== Middleware ==========
app.use(express.json({ limit: '10mb' }));
app.use(express.static(path.join(__dirname, 'public')));

// ========== API Routes ==========

// GET /api/tasks - Fetch all tasks
app.get('/api/tasks', async (req, res) => {
  try {
    const data = await readData();
    res.json({
      success: true,
      data: { tasks: data.tasks, nextId: data.nextId },
      version: data._version
    });
  } catch (e) {
    res.status(500).json({ success: false, error: e.message });
  }
});

// POST /api/tasks - Save all tasks (with real-time broadcast)
app.post('/api/tasks', async (req, res) => {
  const { tasks, nextId } = req.body;
  if (!Array.isArray(tasks)) {
    return res.status(400).json({ success: false, error: 'tasks must be an array' });
  }

  const currentData = await readData();
  const newData = {
    tasks: tasks,
    nextId: nextId || currentData.nextId,
    _version: currentData._version
  };

  const ok = await writeData(newData);
  if (ok) {
    const updated = await readData();
    broadcast({
      type: 'data-updated',
      version: updated._version,
      updatedAt: updated._updatedAt
    });
    console.log('[Sync] Broadcast v' + updated._version + ' to ' + wss.clients.size + ' clients');
    res.json({ success: true, version: updated._version, message: 'Data saved' });
  } else {
    res.status(500).json({ success: false, error: 'Failed to save data' });
  }
});

// GET /api/health - Health check
app.get('/api/health', async (req, res) => {
  const data = await readData();
  res.json({
    status: 'ok',
    storage: USE_SUPABASE ? 'supabase' : 'local',
    version: data._version,
    online: wss.clients.size,
    timestamp: new Date().toISOString()
  });
});

// SPA fallback
app.get('/{*splat}', (req, res) => {
  res.sendFile(path.join(__dirname, 'public', 'index.html'));
});

// ========== Start ==========
server.listen(PORT, '0.0.0.0', () => {
  console.log('==========================================');
  console.log('  W32949 Server Running');
  console.log('  Storage: ' + (USE_SUPABASE ? 'Supabase (Cloud)' : 'Local Filesystem'));
  console.log('  URL: http://localhost:' + PORT);
  console.log('  WebSocket: enabled');
  console.log('==========================================');
});
