"""
W32949 桌面悬浮侧栏
- 无边框、始终置顶、停靠在屏幕右侧
- 内嵌任务管理网页，实时同步云端
- 按 Esc 或点击右上角 × 关闭
"""
import ctypes
import webview

# 获取屏幕分辨率
user32 = ctypes.windll.user32
user32.SetProcessDPIAware()
screen_w = user32.GetSystemMetrics(0)
screen_h = user32.GetSystemMetrics(1)

# 侧栏尺寸
WIDGET_W = 460
WIDGET_H = screen_h
POS_X = screen_w - WIDGET_W
POS_Y = 0

URL = "https://w32949.github.io/w32949/"

# 注入的 CSS/JS：添加关闭按钮 + 隐藏滚动条美化
inject_js = """
(function() {
  // 关闭按钮
  var btn = document.createElement('div');
  btn.id = 'desktop-close-btn';
  btn.innerHTML = '×';
  btn.style.cssText = 'position:fixed;top:2px;right:2px;width:28px;height:28px;' +
    'line-height:26px;text-align:center;font-size:22px;color:#999;' +
    'cursor:pointer;z-index:99999;border-radius:50%;background:rgba(255,255,255,0.6);' +
    'transition:all .2s;user-select:none;';
  btn.onmouseenter = function() { this.style.background='rgba(204,128,128,0.3)'; this.style.color='#CC5555'; };
  btn.onmouseleave = function() { this.style.background='rgba(255,255,255,0.6)'; this.style.color='#999'; };
  btn.onclick = function() { window.close(); };
  document.body.appendChild(btn);
})();
"""

def on_loaded(window):
    window.evaluate_js(inject_js)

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

webview.start(debug=False)
