# W32949 云端部署指南

按此步骤操作，约 **15 分钟** 完成，之后手机/电脑/平板都能通过公网地址访问。

---

## 步骤 1：创建 Supabase 数据库（约 5 分钟）

1. 打开 https://supabase.com ，点击 **Start your project**
2. 用 GitHub 账号登录（没有的话点 Sign up 免费注册）
3. 点击 **New project**
   - Name：`w32949`
   - Database Password：**设置一个密码并记住**
   - Region：选择 **Northeast Asia (Tokyo)** 或 **Southeast Asia (Singapore)**
   - 点击 **Create new project**（等待约 2 分钟初始化）
4. 进入项目后，左侧菜单 → **SQL Editor** → 点击 **New query**
5. 复制 `supabase-setup.sql` 的全部内容，粘贴到 SQL Editor
6. 点击右下角 **Run** 执行（看到绿色 Success 即可）
7. 左侧菜单 → **Project Settings** → **API**
   - 复制 **Project URL**（类似 `https://xxxxx.supabase.co`）
   - 复制 **anon public key**（类似 `eyJhbGciOi...` 一大串）
   - **保存好这两个值**，步骤 3 会用到

---

## 步骤 2：推送代码到 GitHub（约 3 分钟）

在命令行依次执行：

```bash
cd "C:\Users\Administrator\WorkBuddy\2026-05-29-23-04-01"

# 初始化 Git
git init
git add -A
git commit -m "W32949 cloud deployment"

# 推送到 GitHub（如果还没创建仓库）
# 去 https://github.com/new 创建一个叫 w32949 的仓库（不要勾选 README）
git remote add origin https://github.com/你的用户名/w32949.git
git branch -M main
git push -u origin main
```

---

## 步骤 3：部署到 Render.com（约 5 分钟）

1. 打开 https://render.com ，用 GitHub 账号登录
2. 点击 **New +** → **Web Service**
3. 选择你刚创建的 `w32949` 仓库
4. 配置如下：
   - **Name**：`w32949`（自动识别）
   - **Runtime**：`Node`
   - **Build Command**：`npm install`
   - **Start Command**：`node server.js`
   - **Instance Type**：`Free`
5. 滚动到 **Environment Variables**，添加两个变量：
   - Key：`SUPABASE_URL`  Value：粘贴步骤 1 第 7 步的 **Project URL**
   - Key：`SUPABASE_KEY`  Value：粘贴步骤 1 第 7 步的 **anon public key**
6. 点击 **Create Web Service**
7. 等待约 3 分钟构建部署完成
8. 部署完成后，你会得到一个地址 `https://w32949.onrender.com`
9. **测试**：用手机打开这个地址，输入账号 `W32949` 密码 `20221101` 登录

---

## 使用说明

| 功能 | 说明 |
|------|------|
| **登录** | 账号 `W32949`，密码 `20221101` |
| **多端同步** | 手机/电脑/平板打开同一网址，一端修改、其他端实时刷新 |
| **同步机制** | WebSocket 实时推送 + 云端数据库持久化 |
| **休眠唤醒** | 15 分钟无访问会休眠，下次访问约需 30 秒唤醒 |

---

## 文件说明

| 文件 | 用途 |
|------|------|
| `server.js` | 后端服务（支持 Supabase 和本地文件两种模式） |
| `public/index.html` | 前端界面 |
| `supabase-setup.sql` | Supabase 数据库建表脚本 |
| `render.yaml` | Render 部署配置 |
| `render-deploy.ps1` | Render 一键部署辅助脚本 |

## 常见问题

**Q：部署后网页打不开？**
A：等 3 分钟让 Render 完成构建，然后刷新页面。

**Q：数据会丢失吗？**
A：不会。数据存在 Supabase 云端 PostgreSQL 数据库，永久保存。

**Q：想同时用本地版本？**
A：本地直接运行 `node server.js`，不设 SUPABASE 环境变量时会自动使用本地文件存储。
