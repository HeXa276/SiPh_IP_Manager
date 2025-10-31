# SiPh IP Manager

基于Web的PDK IP管理系统，用于管理电路设计团队内部的器件(device)设计、版本控制、权限管理和评审流程。

## 功能特性

- 🔐 **用户权限管理**: 支持Team Leader、Device Owner、Layout Engineer三种角色
- 📦 **Device管理**: 完整的器件生命周期管理，包括创建、编辑、版本控制
- 📁 **文件管理**: GDS文件管理（Black-box/White-box），支持文档上传和下载
- 🎫 **Ticket系统**: 申请White-box访问和版本评审的工单系统
- 👀 **评审流程**: 完整的评审流程，支持状态流转和评审意见
- 📊 **活动日志**: 完整的操作审计日志

## 技术栈

### 后端
- **框架**: FastAPI / Django REST Framework
- **数据库**: PostgreSQL
- **文件存储**: 本地文件系统 / MinIO / 对象存储

### 前端
- **框架**: React / Vue 3
- **语言**: TypeScript
- **UI组件**: Ant Design / Material-UI / Element Plus

## 快速开始

### 前置要求

- Python 3.9+
- Node.js 16+
- PostgreSQL 13+
- Docker & Docker Compose (可选)

### 安装步骤

1. **克隆项目**
```bash
git clone <repository-url>
cd SiPh_IP_Manager
```

2. **后端设置**
```bash
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **前端设置**
```bash
cd frontend
npm install
```

4. **配置环境变量**
```bash
cp .env.example .env
# 编辑.env文件，配置数据库连接等信息
```

5. **启动开发服务器**
```bash
# 后端
cd backend
uvicorn app.main:app --reload

# 前端
cd frontend
npm start
```

## 项目结构

```
SiPh_IP_Manager/
├── backend/          # 后端代码
├── frontend/         # 前端代码
├── storage/          # 文件存储目录
├── docs/             # 文档
└── README.md
```

## 详细文档

请查看 [IMPLEMENTATION_PLAN.md](./IMPLEMENTATION_PLAN.md) 获取详细的实施计划和架构设计。

## 开发计划

- [x] 项目计划和架构设计
- [ ] Phase 1: 基础框架搭建
- [ ] Phase 2: 核心功能开发
- [ ] Phase 3: 评审与Ticket系统
- [ ] Phase 4: 高级功能与优化
- [ ] Phase 5: 测试与部署

## 许可证

[待定]

## 联系方式

[待定]