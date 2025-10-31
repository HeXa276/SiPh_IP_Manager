# PDK IP管理系统 - 详细实施计划

## 1. 项目概述

### 1.1 项目目标
构建一个基于Web的PDK IP管理系统，用于管理电路设计团队内部的器件(device)设计、版本控制、权限管理和评审流程。

### 1.2 核心用户角色
- **Team Leader**: 系统管理员，负责评审和最终审批
- **Device Owner**: 器件设计者，负责创建和维护device设计
- **Layout Engineer**: 布局工程师，可以查看和使用device

### 1.3 核心业务流程
1. Device创建与版本管理
2. GDS文件管理（black-box/white-box）
3. 文档管理
4. 评审流程（Ticket系统）
5. 权限控制

---

## 2. 系统架构设计

### 2.1 架构模式
采用**前后端分离**架构：
- **前端**: React/Vue.js + TypeScript
- **后端**: Python FastAPI/Django REST Framework
- **数据库**: PostgreSQL（主数据库）+ 文件存储系统
- **认证**: JWT Token + Role-Based Access Control (RBAC)

### 2.2 技术栈推荐

#### 后端技术栈
- **框架**: FastAPI (推荐) 或 Django REST Framework
  - FastAPI优势：高性能、自动API文档、现代Python特性
  - Django优势：成熟、完整的ORM、内置admin
- **数据库**: PostgreSQL 13+
- **ORM**: SQLAlchemy (FastAPI) 或 Django ORM
- **文件存储**: 
  - 本地文件系统 + MinIO (对象存储)
  - 或直接使用AWS S3 / 阿里云OSS
- **版本控制**: Git LFS (Large File Storage) 用于GDS文件
- **缓存**: Redis (可选，用于session和缓存)
- **消息队列**: Celery + Redis (用于异步任务，如文件处理)

#### 前端技术栈
- **框架**: React 18+ with TypeScript 或 Vue 3 + TypeScript
- **UI组件库**: Ant Design / Material-UI / Element Plus
- **状态管理**: Redux Toolkit / Zustand 或 Pinia
- **路由**: React Router / Vue Router
- **HTTP客户端**: Axios
- **文件上传**: react-dropzone / vue-dropzone

#### 部署与运维
- **容器化**: Docker + Docker Compose
- **Web服务器**: Nginx (反向代理)
- **进程管理**: Gunicorn (FastAPI) 或 uWSGI (Django)
- **CI/CD**: GitHub Actions / GitLab CI

---

## 3. 数据库设计

### 3.1 核心数据表

#### Users (用户表)
```sql
CREATE TABLE users (
    id SERIAL PRIMARY KEY,
    username VARCHAR(50) UNIQUE NOT NULL,
    email VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    role VARCHAR(20) NOT NULL CHECK (role IN ('team_leader', 'device_owner', 'layout_engineer')),
    full_name VARCHAR(100),
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Devices (器件表)
```sql
CREATE TABLE devices (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    description TEXT,
    owner_id INTEGER REFERENCES users(id) NOT NULL,
    current_version VARCHAR(20) NOT NULL,
    status VARCHAR(20) NOT NULL CHECK (status IN ('draft', 'pending_review', 'approved', 'rejected', 'archived')),
    fab_name VARCHAR(50),
    tapeout_run VARCHAR(50),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_by INTEGER REFERENCES users(id),
    reviewed_at TIMESTAMP,
    UNIQUE(name, current_version)
);
```

#### Device_Versions (器件版本表)
```sql
CREATE TABLE device_versions (
    id SERIAL PRIMARY KEY,
    device_id INTEGER REFERENCES devices(id) ON DELETE CASCADE NOT NULL,
    version_number VARCHAR(20) NOT NULL,
    changelog TEXT,
    created_by INTEGER REFERENCES users(id) NOT NULL,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    status VARCHAR(20) NOT NULL CHECK (status IN ('draft', 'pending_review', 'approved', 'rejected')),
    reviewed_by INTEGER REFERENCES users(id),
    reviewed_at TIMESTAMP,
    review_comment TEXT,
    UNIQUE(device_id, version_number)
);
```

#### Device_Files (器件文件表)
```sql
CREATE TABLE device_files (
    id SERIAL PRIMARY KEY,
    device_version_id INTEGER REFERENCES device_versions(id) ON DELETE CASCADE NOT NULL,
    file_type VARCHAR(20) NOT NULL CHECK (file_type IN ('gds_blackbox', 'gds_whitebox', 'documentation', 'other')),
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    file_size BIGINT,
    mime_type VARCHAR(100),
    uploader_id INTEGER REFERENCES users(id) NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_public BOOLEAN DEFAULT FALSE
);
```

#### Tickets (工单表)
```sql
CREATE TABLE tickets (
    id SERIAL PRIMARY KEY,
    device_id INTEGER REFERENCES devices(id) NOT NULL,
    device_version_id INTEGER REFERENCES device_versions(id),
    requester_id INTEGER REFERENCES users(id) NOT NULL,
    ticket_type VARCHAR(20) NOT NULL CHECK (ticket_type IN ('whitebox_access', 'version_review', 'other')),
    title VARCHAR(200) NOT NULL,
    description TEXT,
    status VARCHAR(20) NOT NULL DEFAULT 'pending' CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
    priority VARCHAR(10) DEFAULT 'medium' CHECK (priority IN ('low', 'medium', 'high', 'urgent')),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    reviewed_by INTEGER REFERENCES users(id),
    reviewed_at TIMESTAMP,
    review_comment TEXT
);
```

#### Ticket_Attachments (工单附件表)
```sql
CREATE TABLE ticket_attachments (
    id SERIAL PRIMARY KEY,
    ticket_id INTEGER REFERENCES tickets(id) ON DELETE CASCADE NOT NULL,
    file_name VARCHAR(255) NOT NULL,
    file_path VARCHAR(500) NOT NULL,
    uploaded_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

#### Activity_Logs (活动日志表)
```sql
CREATE TABLE activity_logs (
    id SERIAL PRIMARY KEY,
    user_id INTEGER REFERENCES users(id),
    action_type VARCHAR(50) NOT NULL,
    resource_type VARCHAR(50) NOT NULL,
    resource_id INTEGER,
    details JSONB,
    ip_address VARCHAR(45),
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### 3.2 索引设计
```sql
-- 性能优化索引
CREATE INDEX idx_devices_owner ON devices(owner_id);
CREATE INDEX idx_devices_status ON devices(status);
CREATE INDEX idx_device_versions_device ON device_versions(device_id);
CREATE INDEX idx_device_versions_status ON device_versions(status);
CREATE INDEX idx_device_files_version ON device_files(device_version_id);
CREATE INDEX idx_device_files_type ON device_files(file_type);
CREATE INDEX idx_tickets_device ON tickets(device_id);
CREATE INDEX idx_tickets_status ON tickets(status);
CREATE INDEX idx_tickets_requester ON tickets(requester_id);
CREATE INDEX idx_activity_logs_user ON activity_logs(user_id);
CREATE INDEX idx_activity_logs_resource ON activity_logs(resource_type, resource_id);
```

---

## 4. 功能模块设计

### 4.1 用户认证与权限管理模块

#### 功能点
- 用户注册/登录（JWT认证）
- 密码重置
- 角色权限控制（RBAC）
- Session管理

#### 权限矩阵
| 操作 | Team Leader | Device Owner | Layout Engineer |
|------|------------|--------------|-----------------|
| 查看设备列表 | ✅ | ✅ | ✅ |
| 查看Black-box GDS | ✅ | ✅ | ✅ |
| 查看White-box GDS | ✅ | ✅ | ❌ (需ticket) |
| 创建Device | ✅ | ✅ | ❌ |
| 编辑Device | ✅ | ✅ (自己的) | ❌ |
| 上传GDS文件 | ✅ | ✅ (自己的) | ❌ |
| 上传文档 | ✅ | ✅ (自己的) | ❌ |
| 提交评审 | ✅ | ✅ | ❌ |
| 审批评审 | ✅ | ❌ | ❌ |
| 审批Ticket | ✅ | ❌ | ❌ |
| 管理系统设置 | ✅ | ❌ | ❌ |

### 4.2 Device管理模块

#### 功能点
- Device列表展示（支持搜索、筛选）
- Device详情查看
- Device创建/编辑
- Device版本管理
- Device状态流转（draft → pending_review → approved/rejected）

#### API端点设计
```
GET    /api/devices/              # 获取设备列表
GET    /api/devices/{id}          # 获取设备详情
POST   /api/devices/              # 创建新设备
PUT    /api/devices/{id}          # 更新设备信息
DELETE /api/devices/{id}          # 删除设备（软删除）
GET    /api/devices/{id}/versions # 获取设备版本列表
POST   /api/devices/{id}/versions # 创建新版本
POST   /api/devices/{id}/submit-review # 提交评审
```

### 4.3 文件管理模块

#### 功能点
- GDS文件上传（支持大文件分片上传）
- Black-box/White-box文件区分存储
- 文档文件上传（PDF、Word、Markdown等）
- 文件版本控制
- 文件下载（权限控制）
- 文件预览（如果可能）

#### 文件存储结构
```
storage/
├── devices/
│   ├── {device_id}/
│   │   ├── v{version}/
│   │   │   ├── gds/
│   │   │   │   ├── blackbox/
│   │   │   │   │   └── {device_name}_bb_v{version}.gds
│   │   │   │   └── whitebox/
│   │   │   │       └── {device_name}_wb_v{version}.gds
│   │   │   ├── docs/
│   │   │   │   └── {document_name}.pdf
│   │   │   └── metadata.json
```

### 4.4 Ticket系统模块

#### 功能点
- 创建Ticket（申请White-box访问、版本评审等）
- Ticket列表查看（支持筛选）
- Ticket详情查看
- Ticket审批流程
- Ticket通知（邮件/站内消息）

#### API端点设计
```
GET    /api/tickets/              # 获取工单列表
GET    /api/tickets/{id}          # 获取工单详情
POST   /api/tickets/              # 创建工单
PUT    /api/tickets/{id}          # 更新工单
POST   /api/tickets/{id}/approve  # 审批工单
POST   /api/tickets/{id}/reject   # 拒绝工单
```

### 4.5 评审流程模块

#### 功能点
- 提交评审请求
- 评审列表管理
- 评审详情查看
- 评审意见填写
- 评审状态更新
- 评审通知

#### 状态流转
```
Device Version:
draft → pending_review → approved/rejected

Ticket:
pending → approved/rejected/cancelled
```

### 4.6 活动日志模块

#### 功能点
- 记录所有关键操作
- 日志查询和筛选
- 审计追踪

---

## 5. 安全设计

### 5.1 认证安全
- 密码使用bcrypt加密存储
- JWT Token设置合理过期时间
- 支持Token刷新机制
- 防止暴力破解（登录失败次数限制）

### 5.2 权限安全
- 基于角色的访问控制（RBAC）
- API端点权限验证中间件
- 文件访问权限验证
- 防止越权访问

### 5.3 数据安全
- SQL注入防护（使用ORM）
- XSS防护（前端转义、CSP）
- CSRF防护（Token验证）
- 文件上传验证（类型、大小限制）
- 敏感数据加密存储

### 5.4 文件安全
- 文件类型白名单验证
- 文件大小限制
- 病毒扫描（可选）
- 文件访问日志记录

---

## 6. 实施步骤

### Phase 1: 项目初始化与基础框架搭建 (Week 1-2)

#### 任务清单
1. **项目环境搭建**
   - [ ] 创建项目目录结构
   - [ ] 配置开发环境（Python虚拟环境、Node.js环境）
   - [ ] 初始化Git仓库
   - [ ] 配置开发工具（ESLint、Prettier、Black等）

2. **后端基础框架**
   - [ ] 选择并初始化后端框架（FastAPI/Django）
   - [ ] 配置数据库连接
   - [ ] 创建数据库迁移系统
   - [ ] 配置日志系统
   - [ ] 设置CORS和中间件

3. **前端基础框架**
   - [ ] 创建React/Vue项目
   - [ ] 配置路由系统
   - [ ] 设置状态管理
   - [ ] 配置UI组件库
   - [ ] 设置API请求封装

4. **基础认证系统**
   - [ ] 实现用户注册/登录API
   - [ ] 实现JWT Token生成和验证
   - [ ] 实现密码加密和验证
   - [ ] 实现权限中间件
   - [ ] 前端登录页面和路由保护

### Phase 2: 核心功能开发 (Week 3-5)

#### 任务清单
1. **用户管理模块**
   - [ ] 用户CRUD API
   - [ ] 用户列表和详情页面
   - [ ] 角色管理

2. **Device管理模块**
   - [ ] Device数据模型设计
   - [ ] Device CRUD API
   - [ ] Device列表页面（搜索、筛选、分页）
   - [ ] Device详情页面
   - [ ] Device创建/编辑表单

3. **文件上传模块**
   - [ ] 文件上传API（支持分片上传）
   - [ ] 文件存储服务实现
   - [ ] 文件下载API（权限控制）
   - [ ] 文件上传前端组件

4. **版本管理模块**
   - [ ] Device版本数据模型
   - [ ] 版本创建API
   - [ ] 版本列表和对比功能
   - [ ] 版本管理前端界面

### Phase 3: 评审与Ticket系统 (Week 6-7)

#### 任务清单
1. **Ticket系统**
   - [ ] Ticket数据模型
   - [ ] Ticket CRUD API
   - [ ] Ticket创建页面
   - [ ] Ticket列表和详情页面
   - [ ] Ticket审批流程

2. **评审流程**
   - [ ] 评审API实现
   - [ ] 评审状态流转逻辑
   - [ ] 评审界面开发
   - [ ] 评审通知功能

3. **权限控制**
   - [ ] Black-box/White-box访问控制
   - [ ] 文件下载权限验证
   - [ ] 前端权限显示控制

### Phase 4: 高级功能与优化 (Week 8-9)

#### 任务清单
1. **活动日志**
   - [ ] 日志记录系统
   - [ ] 日志查询API
   - [ ] 日志查看界面

2. **通知系统**
   - [ ] 邮件通知集成
   - [ ] 站内消息功能
   - [ ] 通知设置

3. **搜索与筛选**
   - [ ] 全文搜索功能（Elasticsearch可选）
   - [ ] 高级筛选功能
   - [ ] 排序功能

4. **性能优化**
   - [ ] 数据库查询优化
   - [ ] 缓存策略实现
   - [ ] 前端代码分割和懒加载
   - [ ] 文件上传进度显示

### Phase 5: 测试与部署 (Week 10-11)

#### 任务清单
1. **测试**
   - [ ] 单元测试编写
   - [ ] 集成测试
   - [ ] 前端测试
   - [ ] 安全测试

2. **文档**
   - [ ] API文档（Swagger/OpenAPI）
   - [ ] 用户手册
   - [ ] 部署文档

3. **部署准备**
   - [ ] Docker化应用
   - [ ] Docker Compose配置
   - [ ] 环境变量配置
   - [ ] Nginx配置
   - [ ] 数据库备份策略

4. **部署上线**
   - [ ] 生产环境部署
   - [ ] 监控和日志系统
   - [ ] 用户培训

---

## 7. 项目目录结构

```
SiPh_IP_Manager/
├── backend/                    # 后端代码
│   ├── app/
│   │   ├── api/               # API路由
│   │   │   ├── v1/
│   │   │   │   ├── auth.py
│   │   │   │   ├── devices.py
│   │   │   │   ├── tickets.py
│   │   │   │   └── files.py
│   │   ├── core/              # 核心配置
│   │   │   ├── config.py
│   │   │   ├── security.py
│   │   │   └── database.py
│   │   ├── models/            # 数据模型
│   │   │   ├── user.py
│   │   │   ├── device.py
│   │   │   ├── ticket.py
│   │   │   └── file.py
│   │   ├── schemas/           # Pydantic schemas
│   │   ├── services/          # 业务逻辑
│   │   │   ├── device_service.py
│   │   │   ├── file_service.py
│   │   │   └── ticket_service.py
│   │   ├── utils/             # 工具函数
│   │   └── main.py            # 应用入口
│   ├── alembic/               # 数据库迁移
│   ├── tests/                 # 测试代码
│   ├── requirements.txt
│   └── Dockerfile
│
├── frontend/                   # 前端代码
│   ├── src/
│   │   ├── components/         # 组件
│   │   ├── pages/             # 页面
│   │   ├── services/          # API服务
│   │   ├── store/             # 状态管理
│   │   ├── utils/             # 工具函数
│   │   ├── hooks/             # 自定义Hooks
│   │   ├── types/             # TypeScript类型
│   │   └── App.tsx
│   ├── public/
│   ├── package.json
│   └── Dockerfile
│
├── storage/                    # 文件存储目录
├── docker-compose.yml          # Docker Compose配置
├── .env.example                # 环境变量示例
├── .gitignore
├── README.md
└── IMPLEMENTATION_PLAN.md      # 本文档
```

---

## 8. 技术选型建议

### 推荐方案A: FastAPI + React
**优势:**
- 高性能，异步支持好
- 自动生成API文档
- 现代Python特性
- React生态丰富

**适用场景:** 需要高性能、快速开发

### 推荐方案B: Django REST + Vue 3
**优势:**
- Django成熟稳定
- 内置Admin后台
- ORM功能强大
- Vue 3 Composition API易用

**适用场景:** 需要快速开发、团队熟悉Django

---

## 9. 关键考虑点

### 9.1 GDS文件处理
- GDS文件可能很大（几MB到几GB）
- 需要支持分片上传
- 考虑使用Git LFS或对象存储
- 可能需要预览功能（需要专门的GDS查看器）

### 9.2 版本控制
- 语义化版本号（如：1.0.0, 1.1.0）
- 版本对比功能
- 版本回滚能力

### 9.3 并发控制
- 多用户同时编辑同一Device的处理
- 文件上传并发控制
- 数据库事务管理

### 9.4 可扩展性
- 考虑未来可能的微服务拆分
- API设计要支持版本化
- 数据库设计要考虑扩展性

---

## 10. 下一步行动

1. **确定技术栈**: 根据团队技术栈选择FastAPI或Django
2. **创建项目骨架**: 按照目录结构创建初始项目
3. **设置开发环境**: 配置数据库、开发工具等
4. **开始Phase 1**: 按照实施步骤逐步开发

---

## 11. 参考资料

- FastAPI文档: https://fastapi.tiangolo.com/
- Django REST Framework: https://www.django-rest-framework.org/
- PostgreSQL文档: https://www.postgresql.org/docs/
- React文档: https://react.dev/
- Vue 3文档: https://vuejs.org/
- JWT认证: https://jwt.io/

---

**文档版本**: v1.0  
**创建日期**: 2024  
**最后更新**: 2024

