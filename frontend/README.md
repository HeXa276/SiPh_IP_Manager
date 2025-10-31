# Frontend Project Setup

## 项目结构

```
frontend/
├── public/
├── src/
│   ├── components/       # 可复用组件
│   ├── pages/           # 页面组件
│   ├── services/        # API服务
│   ├── store/           # 状态管理
│   ├── utils/           # 工具函数
│   ├── hooks/           # 自定义Hooks
│   ├── types/           # TypeScript类型
│   ├── App.tsx          # 根组件
│   └── main.tsx         # 入口文件
├── package.json
└── vite.config.ts
```

## 安装步骤

### 1. 安装Node.js

从 https://nodejs.org/ 下载并安装Node.js (推荐LTS版本，v18+)

### 2. 创建React项目

```bash
# 使用Vite创建React项目
npm create vite@latest frontend -- --template react-ts

cd frontend
npm install
```

### 3. 安装依赖

```bash
npm install
npm install axios react-router-dom @tanstack/react-query
npm install antd @ant-design/icons
npm install dayjs
```

### 4. 配置环境变量

创建 `frontend/.env`:
```
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_APP_NAME=SiPh IP Manager
```

### 5. 启动开发服务器

```bash
npm run dev
```

访问 http://localhost:5173

