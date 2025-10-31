# 数据库配置说明

## 快速开始

使用自动化配置脚本（推荐）：

```bash
cd backend
python setup_database.py
```

该脚本会自动：
1. 检查 `.env` 文件是否存在
2. 检查 PostgreSQL 是否已安装
3. 测试数据库连接
4. 如果数据库不存在，可以自动创建
5. 提供下一步操作指引

## 手动配置步骤

### 1. 安装PostgreSQL

如果尚未安装PostgreSQL，请先安装：

**Windows:**
- 下载安装程序：https://www.postgresql.org/download/windows/
- 或使用 winget: `winget install PostgreSQL.PostgreSQL`
- 安装时记住设置的 postgres 用户密码

**Linux:**
```bash
sudo apt-get update
sudo apt-get install postgresql postgresql-contrib
```

**Mac:**
```bash
brew install postgresql
brew services start postgresql
```

### 2. 启动PostgreSQL服务

**Windows:**
```powershell
# 检查PostgreSQL服务状态
Get-Service -Name postgresql*

# 如果未运行，启动服务（版本号可能不同）
net start postgresql-x64-13
# 或
net start postgresql-x64-14
# 或
net start postgresql-x64-15
```

**Linux:**
```bash
# 检查PostgreSQL服务状态
sudo systemctl status postgresql

# 启动PostgreSQL服务
sudo systemctl start postgresql

# 设置开机自启
sudo systemctl enable postgresql
```

**Mac:**
```bash
brew services start postgresql
```

### 3. 创建数据库

**方法一：使用 psql 命令行**

```bash
# 连接到PostgreSQL
psql -U postgres

# 在psql中执行
CREATE DATABASE siph_ip_manager;

# 退出psql
\q
```

**方法二：使用命令行工具**

```bash
createdb -U postgres siph_ip_manager
```

**方法三：使用 setup_database.py 脚本**

运行 `python setup_database.py`，脚本会提示是否自动创建数据库。

### 4. 配置.env文件

确保 `backend/.env` 文件存在并包含正确的数据库配置：

```bash
# Database Configuration
DATABASE_URL=postgresql://postgres:your_password@localhost:5432/siph_ip_manager
DB_HOST=localhost
DB_PORT=5432
DB_NAME=siph_ip_manager
DB_USER=postgres
DB_PASSWORD=your_password
```

**重要提示：**
- 将 `your_password` 替换为您的实际 postgres 用户密码
- 如果使用不同的数据库用户，请相应修改 `DB_USER` 和 `DB_PASSWORD`
- `.env` 文件已添加到 `.gitignore`，不会被提交到版本控制

### 5. 测试数据库连接

运行配置脚本验证连接：

```bash
cd backend
python setup_database.py
```

或手动测试：

```bash
psql -U postgres -d siph_ip_manager -c "SELECT version();"
```

### 6. 初始化数据库表结构

创建所有必要的数据库表和默认数据：

```bash
cd backend
python init_database.py
```

该脚本会：
- 创建所有数据库表（User, Device, DeviceVersion, DeviceFile, Ticket, TicketAttachment, ActivityLog）
- 创建默认管理员用户：
  - 用户名: `admin`
  - 密码: `admin123`
  - ⚠️ **生产环境请务必修改默认密码！**

### 7. 验证配置

启动应用后，访问以下地址验证：

- API文档: http://localhost:8000/api/docs
- 健康检查: http://localhost:8000/health
- 根路径: http://localhost:8000/

## 使用 Alembic 进行数据库迁移（可选）

如果项目使用 Alembic 进行数据库版本管理：

```bash
# 创建迁移文件
alembic revision --autogenerate -m "Initial migration"

# 应用迁移
alembic upgrade head

# 查看迁移历史
alembic history
```

## 故障排除

### 连接被拒绝

**错误信息：** `could not connect to server: Connection refused`

**解决方案：**
1. 确认 PostgreSQL 服务正在运行
2. 检查端口是否正确（默认 5432）
3. 确认防火墙允许连接

### 认证失败

**错误信息：** `password authentication failed`

**解决方案：**
1. 确认 `.env` 文件中的密码正确
2. 重置 postgres 用户密码：
   ```bash
   psql -U postgres -c "ALTER USER postgres PASSWORD 'new_password';"
   ```
3. 更新 `.env` 文件中的 `DB_PASSWORD`

### 数据库不存在

**错误信息：** `database "siph_ip_manager" does not exist`

**解决方案：**
运行 `python setup_database.py` 自动创建，或手动创建：
```bash
createdb -U postgres siph_ip_manager
```

### Windows 找不到 psql 命令

**解决方案：**
1. 找到 PostgreSQL 安装目录（通常在 `C:\Program Files\PostgreSQL\<version>\bin`）
2. 将该目录添加到系统 PATH 环境变量
3. 或在 PowerShell 中临时添加：
   ```powershell
   $env:Path += ";C:\Program Files\PostgreSQL\<version>\bin"
   ```

## 使用SQLite（临时开发选项）

如果暂时无法使用PostgreSQL，可以修改配置使用SQLite：

**修改 `backend/.env` 文件：**
```bash
DATABASE_URL=sqlite:///./siph_ip_manager.db
```

**注意：**
- SQLite不支持所有PostgreSQL特性，仅用于开发测试
- 不支持并发写入，不适合生产环境
- 某些SQL功能可能不可用

## 生产环境建议

1. **使用强密码：** 为数据库用户设置强密码
2. **限制访问：** 配置防火墙，只允许必要的IP访问数据库
3. **定期备份：** 设置自动数据库备份策略
4. **监控：** 使用数据库监控工具监控性能
5. **连接池：** 已配置连接池（pool_size=10, max_overflow=20）
6. **SSL连接：** 生产环境建议启用SSL连接：
   ```bash
   DATABASE_URL=postgresql://user:password@host:5432/dbname?sslmode=require
   ```

