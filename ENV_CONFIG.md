# 环境变量配置说明

## 后端环境变量

创建 `backend/.env` 文件，包含以下配置：

```bash
# Database Configuration
DATABASE_URL=postgresql://user:password@localhost:5432/siph_ip_manager
DB_HOST=localhost
DB_PORT=5432
DB_NAME=siph_ip_manager
DB_USER=user
DB_PASSWORD=password

# Application Configuration
APP_NAME=SiPh IP Manager
APP_VERSION=1.0.0
DEBUG=True
SECRET_KEY=your-secret-key-here-change-in-production
ALLOWED_HOSTS=localhost,127.0.0.1

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key-here-change-in-production
JWT_ALGORITHM=HS256
JWT_ACCESS_TOKEN_EXPIRE_MINUTES=30
JWT_REFRESH_TOKEN_EXPIRE_DAYS=7

# File Storage Configuration
STORAGE_TYPE=local
# Options: local, minio, s3, oss
STORAGE_PATH=./storage
MAX_UPLOAD_SIZE=10737418240
# 10GB in bytes

# MinIO Configuration (if using MinIO)
MINIO_ENDPOINT=localhost:9000
MINIO_ACCESS_KEY=minioadmin
MINIO_SECRET_KEY=minioadmin
MINIO_BUCKET_NAME=siph-files
MINIO_USE_SSL=False

# AWS S3 Configuration (if using S3)
AWS_ACCESS_KEY_ID=your-access-key
AWS_SECRET_ACCESS_KEY=your-secret-key
AWS_REGION=us-east-1
AWS_S3_BUCKET_NAME=siph-files

# Email Configuration (for notifications)
SMTP_HOST=smtp.gmail.com
SMTP_PORT=587
SMTP_USER=your-email@gmail.com
SMTP_PASSWORD=your-app-password
SMTP_FROM_EMAIL=noreply@siph-ip-manager.com
SMTP_USE_TLS=True

# Redis Configuration (optional, for caching)
REDIS_HOST=localhost
REDIS_PORT=6379
REDIS_DB=0
REDIS_PASSWORD=

# CORS Configuration
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
CORS_ALLOW_CREDENTIALS=True

# Logging Configuration
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# Git LFS Configuration (for GDS files)
GIT_LFS_ENABLED=False
GIT_LFS_REPO_PATH=./storage/git-lfs

# Security Settings
PASSWORD_MIN_LENGTH=8
PASSWORD_REQUIRE_UPPERCASE=True
PASSWORD_REQUIRE_LOWERCASE=True
PASSWORD_REQUIRE_DIGITS=True
PASSWORD_REQUIRE_SPECIAL=True
MAX_LOGIN_ATTEMPTS=5
LOGIN_LOCKOUT_MINUTES=15

# Pagination
DEFAULT_PAGE_SIZE=20
MAX_PAGE_SIZE=100
```

## 前端环境变量

创建 `frontend/.env` 文件（React使用Vite）或 `.env.local`（Create React App）：

```bash
# API Configuration
VITE_API_BASE_URL=http://localhost:8000/api/v1
VITE_API_TIMEOUT=30000

# Application Configuration
VITE_APP_NAME=SiPh IP Manager
VITE_APP_VERSION=1.0.0

# File Upload Configuration
VITE_MAX_FILE_SIZE=10737418240
# 10GB in bytes
VITE_CHUNK_SIZE=10485760
# 10MB chunks for large file upload

# Feature Flags
VITE_ENABLE_NOTIFICATIONS=true
VITE_ENABLE_SEARCH=true
VITE_ENABLE_EXPORT=true

# UI Configuration
VITE_PAGE_SIZE=20
VITE_THEME=light
# Options: light, dark

# Development Configuration
VITE_DEV_MODE=true
```

## 环境变量说明

### 安全相关
- `SECRET_KEY`: 用于加密session和token，生产环境必须使用强随机字符串
- `JWT_SECRET_KEY`: JWT token签名密钥，必须与SECRET_KEY不同
- 密码相关配置：设置密码策略，包括最小长度和复杂度要求

### 数据库配置
- `DATABASE_URL`: PostgreSQL连接字符串
- 也可以分别配置 `DB_HOST`, `DB_PORT`, `DB_NAME`, `DB_USER`, `DB_PASSWORD`

### 文件存储
- `STORAGE_TYPE`: 选择存储类型
  - `local`: 本地文件系统
  - `minio`: MinIO对象存储
  - `s3`: AWS S3
  - `oss`: 阿里云OSS
- `MAX_UPLOAD_SIZE`: 单个文件最大上传大小（字节）

### 邮件配置
- 用于发送通知邮件（如Ticket审批通知）
- Gmail需要使用应用专用密码，不是账户密码

### CORS配置
- `CORS_ORIGINS`: 允许的前端域名，多个用逗号分隔
- 开发环境通常包含 `http://localhost:3000` 或 `http://localhost:5173`

## 生产环境注意事项

1. **必须修改的配置**:
   - `SECRET_KEY`: 使用强随机字符串生成器生成
   - `JWT_SECRET_KEY`: 使用强随机字符串生成器生成
   - `DEBUG`: 设置为 `False`
   - `ALLOWED_HOSTS`: 设置为实际域名
   - 数据库密码: 使用强密码

2. **安全建议**:
   - 不要将 `.env` 文件提交到Git仓库
   - 使用环境变量或密钥管理服务管理敏感信息
   - 定期轮换密钥和密码
   - 启用HTTPS

3. **性能优化**:
   - 启用Redis缓存
   - 配置CDN用于静态文件
   - 使用对象存储服务存储大文件

