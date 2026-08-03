' W32949 桌面快捷方式创建脚本
' 在桌面创建一个快捷方式，用 Edge 应用模式打开任务管理系统
' 窗口无地址栏、无标签栏，像桌面应用一样常驻，8秒自动同步云端

Set WshShell = CreateObject("WScript.Shell")
strDesktop = WshShell.SpecialFolders("Desktop")

' 创建快捷方式
Set shortcut = WshShell.CreateShortcut(strDesktop & "\W32949 任务管理.lnk")

' 查找 Edge 路径
Dim edgePath
edgePath = "C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe"
Set fso = CreateObject("Scripting.FileSystemObject")
If Not fso.FileExists(edgePath) Then
  edgePath = "C:\Program Files\Microsoft\Edge\Application\msedge.exe"
End If
If Not fso.FileExists(edgePath) Then
  ' 回退到 Chrome
  edgePath = "C:\Program Files\Google\Chrome\Application\chrome.exe"
End If
If Not fso.FileExists(edgePath) Then
  edgePath = "C:\Program Files (x86)\Google\Chrome\Application\chrome.exe"
End If

shortcut.TargetPath = edgePath
' --app 模式：无地址栏独立窗口；--window-size 控制初始窗口大小
shortcut.Arguments = "--app=https://w32949.github.io/w32949/ --window-size=520,900"
shortcut.WindowStyle = 1
shortcut.IconLocation = edgePath & ",0"
shortcut.Description = "W32949 工作任务管理系统"
shortcut.Save

' 提示成功
MsgBox "桌面快捷方式已创建！" & vbCrLf & vbCrLf & _
       "双击 [W32949 任务管理] 即可打开" & vbCrLf & _
       "窗口会自动同步云端数据（每8秒）" & vbCrLf & vbCrLf & _
       "登录账号: W32949" & vbCrLf & _
       "密码: 20221101", _
       vbInformation, "创建成功"
