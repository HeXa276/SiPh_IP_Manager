"""Database setup helper script"""
import sys
import subprocess
import os
from pathlib import Path

def check_postgresql_installed():
    """Check if PostgreSQL is installed"""
    try:
        result = subprocess.run(
            ["psql", "--version"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0:
            print(f"[OK] PostgreSQL found: {result.stdout.strip()}")
            return True
    except (FileNotFoundError, subprocess.TimeoutExpired):
        pass
    
    print("[ERROR] PostgreSQL not found in PATH")
    return False


def check_postgresql_service():
    """Check if PostgreSQL service is running (Windows)"""
    try:
        result = subprocess.run(
            ["powershell", "-Command", "Get-Service -Name postgresql* | Select-Object -ExpandProperty Status"],
            capture_output=True,
            text=True,
            timeout=5
        )
        if result.returncode == 0 and result.stdout.strip():
            print(f"[OK] PostgreSQL service status: {result.stdout.strip()}")
            return True
    except Exception as e:
        pass
    
    print("[WARNING] Could not check PostgreSQL service status")
    return False


def test_database_connection():
    """Test database connection using the configured settings"""
    try:
        from app.core.config import settings
        from sqlalchemy import create_engine, text
        
        print(f"\nTesting database connection...")
        print(f"  Database URL: {settings.DATABASE_URL.split('@')[0]}@***")
        
        engine = create_engine(settings.DATABASE_URL, connect_args={"connect_timeout": 5})
        
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"[OK] Database connection successful!")
            print(f"  PostgreSQL version: {version.split(',')[0]}")
            return True
            
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")
        return False


def check_database_exists():
    """Check if the database exists"""
    try:
        from app.core.config import settings
        from sqlalchemy import create_engine, text
        
        # Connect to postgres database to check if target database exists
        db_url = settings.DATABASE_URL.rsplit('/', 1)[0] + '/postgres'
        engine = create_engine(db_url, connect_args={"connect_timeout": 5})
        
        with engine.connect() as conn:
            result = conn.execute(
                text(f"SELECT 1 FROM pg_database WHERE datname = '{settings.DB_NAME}'")
            )
            exists = result.fetchone() is not None
            
            if exists:
                print(f"[OK] Database '{settings.DB_NAME}' exists")
            else:
                print(f"[ERROR] Database '{settings.DB_NAME}' does not exist")
                print(f"\nTo create the database, run:")
                print(f"  psql -U {settings.DB_USER} -c \"CREATE DATABASE {settings.DB_NAME};\"")
                print(f"\nOr:")
                print(f"  createdb -U {settings.DB_USER} {settings.DB_NAME}")
            
            return exists
            
    except Exception as e:
        print(f"[WARNING] Could not check database existence: {e}")
        return False


def create_database():
    """Create the database if it doesn't exist"""
    try:
        from app.core.config import settings
        from sqlalchemy import create_engine, text
        
        # Connect to postgres database
        db_url = settings.DATABASE_URL.rsplit('/', 1)[0] + '/postgres'
        engine = create_engine(db_url, connect_args={"connect_timeout": 5})
        
        with engine.connect() as conn:
            conn.execute(text("COMMIT"))  # End any transaction
            conn.execute(text(f"CREATE DATABASE {settings.DB_NAME}"))
            conn.commit()
            print(f"[OK] Database '{settings.DB_NAME}' created successfully")
            return True
            
    except Exception as e:
        print(f"[ERROR] Failed to create database: {e}")
        print(f"\nPlease create the database manually:")
        print(f"  psql -U {settings.DB_USER} -c \"CREATE DATABASE {settings.DB_NAME};\"")
        return False


def main():
    """Main setup function"""
    print("=" * 60)
    print("Database Setup Helper")
    print("=" * 60)
    
    # Check .env file
    env_file = Path(".env")
    if not env_file.exists():
        print("\n[ERROR] .env file not found!")
        print("  Please create backend/.env file first.")
        print("  See ENV_CONFIG.md for configuration details.")
        sys.exit(1)
    
    print("\n[OK] .env file found")
    
    # Check PostgreSQL installation
    print("\n[1/4] Checking PostgreSQL installation...")
    pg_installed = check_postgresql_installed()
    
    if not pg_installed:
        print("\n[WARNING] PostgreSQL is not installed or not in PATH")
        print("\nInstallation options:")
        print("  Windows: Download from https://www.postgresql.org/download/windows/")
        print("  Or use: winget install PostgreSQL.PostgreSQL")
        print("\n  Linux: sudo apt-get install postgresql postgresql-contrib")
        print("  Mac: brew install postgresql")
        sys.exit(1)
    
    # Check service status (Windows)
    if sys.platform == "win32":
        print("\n[2/4] Checking PostgreSQL service...")
        check_postgresql_service()
    
    # Check database connection
    print("\n[3/4] Checking database connection...")
    if not test_database_connection():
        print("\n[WARNING] Database connection failed. Checking if database exists...")
        if not check_database_exists():
            print("\nWould you like to create the database? (y/n): ", end="")
            response = input().strip().lower()
            if response == 'y':
                if create_database():
                    print("\nRe-testing connection...")
                    if test_database_connection():
                        print("\n[OK] Database is ready!")
                    else:
                        print("\n[ERROR] Database created but connection still fails.")
                        print("  Please check your .env configuration.")
                        sys.exit(1)
                else:
                    sys.exit(1)
            else:
                print("\nPlease create the database manually and run this script again.")
                sys.exit(1)
        else:
            print("\n[WARNING] Database exists but connection failed.")
            print("  Please check:")
            print("  1. PostgreSQL service is running")
            print("  2. Database credentials in .env are correct")
            print("  3. Database user has proper permissions")
            sys.exit(1)
    
    # Initialize database
    print("\n[4/4] Database is ready!")
    print("\n" + "=" * 60)
    print("Next steps:")
    print("=" * 60)
    print("Run the initialization script to create tables and default data:")
    print("  python init_database.py")
    print("\nOr use Alembic for migrations:")
    print("  alembic upgrade head")
    print("=" * 60)


if __name__ == "__main__":
    main()

