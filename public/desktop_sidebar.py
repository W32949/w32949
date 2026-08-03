"""
W32949 桌面悬浮侧栏
- 无边框、始终置顶、停靠在屏幕右侧
- 内嵌任务管理网页，实时同步云端
- 点击右上角 x 关闭
- 点击左侧竖条可收起/展开面板
"""
import ctypes
import os
import webview
import json

LOG_FILE = os.path.join(os.path.dirname(__file__), "sidebar_debug.log")

def log(msg):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

log("=" * 40)
log("Sidebar starting (collapsible mode)...")

# 获取逻辑屏幕分辨率
user32 = ctypes.windll.user32
screen_w = user32.GetSystemMetrics(0)
screen_h = user32.GetSystemMetrics(1)
log(f"Screen: {screen_w} x {screen_h}")

# 侧栏尺寸
WIDGET_W = 480
WIDGET_H = screen_h - 48
POS_X = screen_w - WIDGET_W
POS_Y = 0
# 收起时宽度
COLLAPSED_W = 14
COLLAPSED_X = screen_w - COLLAPSED_W
log(f"Window: {WIDGET_W} x {WIDGET_H} at ({POS_X}, {POS_Y})")

URL = "https://w32949.github.io/w32949/"

inject_js = """
(function() {
  /* ---- 关闭按钮 ---- */
  var btn = document.createElement('div');
  btn.id = 'desktop-close-btn';
  btn.innerHTML = '&times;';
  btn.style.cssText = 'position:fixed;top:4px;right:4px;width:32px;height:32px;' +
    'line-height:30px;text-align:center;font-size:26px;color:#666;' +
    'cursor:pointer;z-index:99999;border-radius:50%;background:rgba(255,255,255,0.85);' +
    'transition:all .2s;user-select:none;font-family:Arial,sans-serif;box-shadow:0 1px 4px rgba(0,0,0,0.15);';
  btn.onmouseenter = function() { this.style.background='rgba(204,128,128,0.3)'; this.style.color='#CC5555'; };
  btn.onmouseleave = function() { this.style.background='rgba(255,255,255,0.85)'; this.style.color='#666'; };
  btn.onclick = function() { window.close(); };
  document.body.appendChild(btn);

  /* ---- 收起/展开竖条 ---- */
  var toggle = document.createElement('div');
  toggle.id = 'desktop-toggle-btn';
  toggle.innerHTML = '<span style="writing-mode:vertical-rl;text-orientation:upright;font-size:11px;letter-spacing:2px;">W32949</span>';
  toggle.style.cssText = 'position:fixed;top:0;left:0;width:14px;height:100vh;' +
    'background:linear-gradient(180deg,#70B070,#5A9A5A);' +
    'cursor:pointer;z-index:99998;display:flex;align-items:center;justify-content:center;' +
    'transition:width .15s,opacity .15s;user-select:none;box-shadow:2px 0 6px rgba(0,0,0,0.2);';
  toggle.onmouseenter = function() { this.style.opacity = '0.85'; };
  toggle.onmouseleave = function() { this.style.opacity = '1'; };

  var isCollapsed = false;
  toggle.onclick = function() {
    if (!isCollapsed) {
      // 收起
      isCollapsed = true;
      toggle.innerHTML = '<span style="writing-mode:vertical-rl;text-orientation:upright;font-size:11px;letter-spacing:2px;color:#fff;">展开</span>';
      pywebview.api.collapse();
    } else {
      // 展开
      isCollapsed = false;
      toggle.innerHTML = '<span style="writing-mode:vertical-rl;text-orientation:upright;font-size:11px;letter-spacing:2px;color:#fff;">W32949</span>';
      pywebview.api.expand();
    }
  };
  document.body.appendChild(toggle);

  // 左侧留出竖条空间
  var style = document.createElement('style');
  style.textContent = 'body { margin-left: 14px !important; }';
  document.head.appendChild(style);
})();
"""

class Api:
    def __init__(self, window):
        self.window = window
        self.collapsed = False

    def collapse(self):
        self.collapsed = True
        self.window.resize(COLLAPSED_W, WIDGET_H)
        self.window.move(COLLAPSED_X, POS_Y)
        log(f"Collapsed: {COLLAPSED_W}x{WIDGET_H} at ({COLLAPSED_X}, {POS_Y})")

    def expand(self):
        self.collapsed = False
        self.window.resize(WIDGET_W, WIDGET_H)
        self.window.move(POS_X, POS_Y)
        log(f"Expanded: {WIDGET_W}x{WIDGET_H} at ({POS_X}, {POS_Y})")

def on_loaded(window):
    log("Page loaded, injecting JS...")
    window.evaluate_js(inject_js)

try:
    api = Api(None)
    window = webview.create_window(
        title='W32949',
        url=URL,
        x=POS_X,
        y=POS_Y,
        width=WIDGET_W,
        height=WIDGET_H,
        frameless=True,
        easy_drag=True,
        on_top=True,
        resizable=True,
    )
    api.window = window
    window.expose(api.collapse, api.expand)
    window.events.loaded += lambda: on_loaded(window)
    log("Starting webview...")
    webview.start(debug=False)
    log("Webview exited.")
except Exception as e:
    log(f"ERROR: {e}")
    import traceback
    log(traceback.format_exc())
