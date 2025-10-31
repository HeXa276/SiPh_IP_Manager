"""Database initialization and testing script"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy import create_engine, text
from app.core.config import settings
from app.core.database import Base, engine
from app.models import (
    User,
    Device,
    DeviceVersion,
    DeviceFile,
    Ticket,
    TicketAttachment,
    ActivityLog,
)


def test_database_connection():
    """Test database connection"""
    try:
        # Try to connect
        with engine.connect() as conn:
            result = conn.execute(text("SELECT version()"))
            version = result.fetchone()[0]
            print(f"[OK] Database connection successful")
            print(f"     PostgreSQL version: {version.split(',')[0]}")
            return True
    except Exception as e:
        print(f"[ERROR] Database connection failed: {e}")
        print("\nPlease check:")
        print("1. PostgreSQL is running")
        print("2. Database 'siph_ip_manager' exists")
        print("3. .env file has correct DATABASE_URL")
        return False


def create_database_tables():
    """Create all database tables"""
    try:
        print("\nCreating database tables...")
        Base.metadata.create_all(bind=engine)
        print("[OK] Database tables created successfully")
        return True
    except Exception as e:
        print(f"[ERROR] Failed to create tables: {e}")
        return False


def initialize_default_data():
    """Initialize default admin user"""
    from sqlalchemy.orm import Session
    from app.core.database import SessionLocal
    from app.core.security import get_password_hash
    from app.models.user import User, UserRole
    
    db: Session = SessionLocal()
    
    try:
        # Check if admin user exists
        admin_user = db.query(User).filter(User.username == "admin").first()
        
        if not admin_user:
            # Create default admin user
            admin_user = User(
                username="admin",
                email="admin@siph-ip-manager.com",
                password_hash=get_password_hash("admin123"),
                role=UserRole.TEAM_LEADER,
                full_name="System Administrator",
                is_active=True,
            )
            db.add(admin_user)
            db.commit()
            print("[OK] Created default admin user")
            print("     Username: admin")
            print("     Password: admin123")
            print("     WARNING: Change the default password in production!")
        else:
            print("[OK] Admin user already exists")
        
        return True
    except Exception as e:
        print(f"[ERROR] Failed to initialize default data: {e}")
        db.rollback()
        return False
    finally:
        db.close()


if __name__ == "__main__":
    print("=" * 60)
    print("Database Initialization Script")
    print("=" * 60)
    
    # Test connection
    if not test_database_connection():
        sys.exit(1)
    
    # Create tables
    if not create_database_tables():
        sys.exit(1)
    
    # Initialize default data
    if not initialize_default_data():
        sys.exit(1)
    
    print("\n" + "=" * 60)
    print("[SUCCESS] Database initialization completed!")
    print("=" * 60)

