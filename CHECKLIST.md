# 项目初始化检查清单

## 前置准备

- [ ] Python 3.9+ 已安装
- [ ] Node.js 16+ 已安装
- [ ] PostgreSQL 13+ 已安装并运行
- [ ] Git 已安装
- [ ] Docker & Docker Compose 已安装（可选）

## 第一步：选择技术栈

- [ ] 决定后端框架（FastAPI / Django REST Framework）
- [ ] 决定前端框架（React / Vue 3）
- [ ] 决定UI组件库（Ant Design / Element Plus / Material-UI）
- [ ] 决定文件存储方案（本地 / MinIO / 云存储）

## 第二步：创建项目结构

### 后端项目初始化
- [ ] 创建 `backend/` 目录
- [ ] 创建Python虚拟环境
- [ ] 初始化后端框架（FastAPI/Django）
- [ ] 创建项目目录结构（app/, models/, api/, services/等）
- [ ] 配置 `requirements.txt` 或 `pyproject.toml`

### 前端项目初始化
- [ ] 创建 `frontend/` 目录
- [ ] 使用 `create-react-app` 或 `Vite` 初始化项目
- [ ] 配置TypeScript
- [ ] 安装UI组件库
- [ ] 配置路由和状态管理

## 第三步：配置开发环境

- [ ] 创建后端 `.env` 文件（参考 ENV_CONFIG.md）
- [ ] 创建前端 `.env` 文件
- [ ] 配置数据库连接
- [ ] 配置CORS设置
- [ ] 创建 `.gitignore` 文件

## 第四步：数据库设置

- [ ] 创建PostgreSQL数据库
- [ ] 运行数据库迁移（如果使用Django）
- [ ] 创建初始数据表结构
- [ ] 创建测试数据（可选）

## 第五步：基础功能实现

### 用户认证
- [ ] 用户模型创建
- [ ] 注册API实现
- [ ] 登录API实现
- [ ] JWT Token生成和验证
- [ ] 前端登录页面
- [ ] 路由保护

### 权限系统
- [ ] 角色定义（Team Leader, Device Owner, Layout Engineer）
- [ ] 权限中间件实现
- [ ] 权限装饰器/装饰器实现
- [ ] 前端权限控制

## 第六步：核心功能开发顺序

### Phase 1: Device管理
- [ ] Device模型设计
- [ ] Device CRUD API
- [ ] Device列表页面
- [ ] Device详情页面
- [ ] Device创建/编辑表单

### Phase 2: 文件管理
- [ ] 文件上传API
- [ ] 文件存储服务实现
- [ ] 文件下载API（权限控制）
- [ ] 文件上传前端组件
- [ ] Black-box/White-box区分

### Phase 3: 版本管理
- [ ] Device版本模型
- [ ] 版本创建API
- [ ] 版本列表和对比
- [ ] 版本管理界面

### Phase 4: Ticket系统
- [ ] Ticket模型
- [ ] Ticket CRUD API
- [ ] Ticket创建页面
- [ ] Ticket列表和详情
- [ ] Ticket审批流程

### Phase 5: 评审流程
- [ ] 评审API实现
- [ ] 评审状态流转
- [ ] 评审界面
- [ ] 评审通知

## 第七步：测试

- [ ] 单元测试框架设置
- [ ] API端点测试
- [ ] 前端组件测试
- [ ] 集成测试
- [ ] 权限测试

## 第八步：部署准备

- [ ] Docker化应用
- [ ] Docker Compose配置
- [ ] Nginx配置
- [ ] 生产环境变量配置
- [ ] 数据库备份策略
- [ ] 监控和日志配置

## 开发工具配置

- [ ] ESLint / Prettier（前端）
- [ ] Black / Flake8（后端）
- [ ] Pre-commit hooks
- [ ] Git工作流配置

## 文档

- [ ] API文档（Swagger/OpenAPI）
- [ ] 代码注释
- [ ] 用户手册
- [ ] 部署文档

---

## 快速命令参考

### 后端开发
```bash
# 创建虚拟环境
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate

# 安装依赖
pip install -r requirements.txt

# 运行开发服务器（FastAPI）
uvicorn app.main:app --reload

# 运行开发服务器（Django）
python manage.py runserver

# 数据库迁移（Django）
python manage.py makemigrations
python manage.py migrate

# 创建超级用户（Django）
python manage.py createsuperuser
```

### 前端开发
```bash
# 安装依赖
npm install

# 运行开发服务器（React）
npm start

# 运行开发服务器（Vite）
npm run dev

# 构建生产版本
npm run build

# 运行测试
npm test
```

### 数据库
```bash
# 连接到PostgreSQL
psql -U user -d siph_ip_manager

# 创建数据库
createdb -U user siph_ip_manager
```

