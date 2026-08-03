"""
W32949 桌面悬浮侧栏
- 无边框、始终置顶、停靠在屏幕右侧
- 内嵌任务管理网页，实时同步云端
- 点击右上角 × 关闭
"""
import ctypes
import os
import webview

LOG_FILE = os.path.join(os.path.dirname(__file__), "sidebar_debug.log")

def log(msg):
    with open(LOG_FILE, "a", encoding="utf-8") as f:
        f.write(msg + "\n")

log("=" * 40)
log("Sidebar starting (no DPI aware, logical pixels)...")

# 获取逻辑屏幕分辨率（pywebview 使用逻辑像素）
user32 = ctypes.windll.user32
screen_w = user32.GetSystemMetrics(0)
screen_h = user32.GetSystemMetrics(1)
log(f"Screen: {screen_w} x {screen_h}")

# 侧栏尺寸（逻辑像素）
WIDGET_W = 480
WIDGET_H = screen_h - 48  # 留出任务栏
POS_X = screen_w - WIDGET_W
POS_Y = 0
log(f"Window: {WIDGET_W} x {WIDGET_H} at ({POS_X}, {POS_Y})")

URL = "https://w32949.github.io/w32949/"

inject_js = """
(function() {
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
})();
"""

def on_loaded(window):
    log("Page loaded, injecting close button...")
    window.evaluate_js(inject_js)

try:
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
    window.events.loaded += lambda: on_loaded(window)
    log("Starting webview...")
    webview.start(debug=False)
    log("Webview exited.")
except Exception as e:
    log(f"ERROR: {e}")
    import traceback
    log(traceback.format_exc())
