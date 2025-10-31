# Backend Setup and Running Guide

## 环境要求

- Python 3.9+
- PostgreSQL 13+
- pip

## 安装步骤

1. **创建虚拟环境**
```bash
cd backend
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

2. **安装依赖**
```bash
pip install -r requirements.txt
```

3. **配置环境变量**
```bash
# 复制环境变量示例文件
cp .env.example .env

# 编辑 .env 文件，配置数据库连接等信息
# 特别注意：
# - DATABASE_URL: PostgreSQL连接字符串
# - SECRET_KEY: 用于加密的密钥（生产环境必须修改）
# - JWT_SECRET_KEY: JWT密钥（生产环境必须修改）
```

4. **创建数据库**
```bash
# 使用PostgreSQL命令行或pgAdmin创建数据库
createdb -U postgres siph_ip_manager

# 或者使用psql
psql -U postgres
CREATE DATABASE siph_ip_manager;
```

5. **初始化数据库（可选）**
```bash
# 使用Alembic创建迁移
alembic revision --autogenerate -m "Initial migration"
alembic upgrade head

# 或者直接使用SQLAlchemy创建表（开发环境）
# 代码中已经包含 Base.metadata.create_all(bind=engine)
```

6. **运行应用**
```bash
# 方式1: 使用run.py
python run.py

# 方式2: 使用uvicorn直接运行
uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
```

7. **访问API文档**
- Swagger UI: http://localhost:8000/api/docs
- ReDoc: http://localhost:8000/api/redoc

## 数据库迁移

使用Alembic进行数据库迁移：

```bash
# 创建迁移
alembic revision --autogenerate -m "Description"

# 应用迁移
alembic upgrade head

# 回滚迁移
alembic downgrade -1
```

## 测试

```bash
# 运行测试
pytest

# 运行测试并显示覆盖率
pytest --cov=app
```

## 开发工具

```bash
# 代码格式化
black app/

# 代码检查
flake8 app/

# 类型检查
mypy app/
```

## 常见问题

1. **数据库连接错误**
   - 检查PostgreSQL是否运行
   - 检查DATABASE_URL配置是否正确
   - 检查数据库用户权限

2. **导入错误**
   - 确保虚拟环境已激活
   - 确保所有依赖已安装
   - 检查Python路径设置

3. **端口被占用**
   - 修改run.py中的端口号
   - 或使用 `--port` 参数指定其他端口

