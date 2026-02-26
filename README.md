# 实时聊天 (Realtime Chat)

基于 **FastAPI + WebSocket** 后端和 **Vue 3 + Vite** 前端的实时聊天应用。

## 项目结构

```
realtime-chat/
├── backend/           # FastAPI 后端
│   ├── main.py        # 服务入口 (WebSocket + REST API)
│   └── requirements.txt
├── frontend/          # Vue 3 前端
│   ├── src/
│   │   ├── App.vue
│   │   └── components/
│   │       ├── Login.vue
│   │       └── Chat.vue
│   ├── vite.config.js
│   └── package.json
├── render.yaml        # Render 部署配置
└── README.md
```

## 功能

- 实时消息收发 (WebSocket)
- 在线用户列表
- 自动重连
- 消息历史记录
- 系统消息 (加入/离开通知)
- 响应式设计，支持移动端

## 本地开发

### 后端

```bash
cd backend
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
uvicorn main:app --reload --port 8000
```

后端运行在 `http://localhost:8000`

### 前端

```bash
cd frontend
npm install
npm run dev
```

前端运行在 `http://localhost:5173`

## 部署到 Render

### 方式一：使用 render.yaml (Blueprint)

1. 将代码推送到 GitHub 仓库
2. 在 Render Dashboard 点击 **New** → **Blueprint**
3. 关联 GitHub 仓库，Render 会自动读取 `render.yaml`
4. 修改 `render.yaml` 中的 `repo` 地址为你的实际仓库地址
5. 部署后修改 `ALLOWED_ORIGINS` 和 `VITE_WS_URL` 为实际域名

### 方式二：手动部署

#### 部署后端

1. Render Dashboard → **New** → **Web Service**
2. 关联 GitHub，Root Directory 填 `backend`
3. Runtime 选 **Python**
4. Build Command: `pip install -r requirements.txt`
5. Start Command: `uvicorn main:app --host 0.0.0.0 --port $PORT`
6. 添加环境变量:
   - `ALLOWED_ORIGINS` = 前端部署后的 URL

#### 部署前端

1. Render Dashboard → **New** → **Static Site**
2. 关联 GitHub，Root Directory 填 `frontend`
3. Build Command: `npm install && npm run build`
4. Publish Directory: `dist`
5. 添加环境变量:
   - `VITE_WS_URL` = `wss://你的后端服务名.onrender.com`

> **注意**: 前端环境变量 `VITE_WS_URL` 需要在 build 阶段就设置好（Vite 在构建时注入），部署后端后拿到后端 URL 再构建前端。

## API

| 端点              | 方法      | 说明           |
| ----------------- | --------- | -------------- |
| `/api/health`     | GET       | 健康检查       |
| `/api/history`    | GET       | 获取消息历史   |
| `/api/online`     | GET       | 获取在线用户   |
| `/ws/{client_id}` | WebSocket | 实时消息通信   |

## 技术栈

- **后端**: Python / FastAPI / WebSocket / Uvicorn
- **前端**: Vue 3 / Vite
- **部署**: Render
