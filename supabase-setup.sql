-- ============================================
-- W32949 云端数据库初始化脚本
-- 在 Supabase SQL Editor 中执行
-- ============================================

-- 创建应用数据表（单行存储全部任务）
CREATE TABLE IF NOT EXISTS app_data (
  id INTEGER PRIMARY KEY DEFAULT 1,
  tasks JSONB NOT NULL DEFAULT '[]'::jsonb,
  next_id INTEGER NOT NULL DEFAULT 1,
  version INTEGER NOT NULL DEFAULT 0,
  updated_at TIMESTAMP WITH TIME ZONE DEFAULT NOW(),
  CONSTRAINT single_row CHECK (id = 1)
);

-- 插入初始数据
INSERT INTO app_data (id, tasks, next_id, version)
VALUES (1, '[]'::jsonb, 1, 0)
ON CONFLICT (id) DO NOTHING;

-- 启用 Row Level Security
ALTER TABLE app_data ENABLE ROW LEVEL SECURITY;

-- 允许匿名访问（supabase anon key）
CREATE POLICY "Allow all access"
  ON app_data
  FOR ALL
  TO anon
  USING (true)
  WITH CHECK (true);

-- 验证数据
SELECT * FROM app_data;
