"""Initialize database with default data"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from sqlalchemy.orm import Session
from app.core.database import SessionLocal, engine, Base
from app.core.security import get_password_hash
from app.models.user import User, UserRole
from app.core.config import settings


def init_db():
    """Initialize database with default data"""
    # Create all tables
    Base.metadata.create_all(bind=engine)
    
    db: Session = SessionLocal()
    
    try:
        # Check if admin user exists
        admin_user = db.query(User).filter(User.username == "admin").first()
        
        if not admin_user:
            # Create default admin user
            admin_user = User(
                username="admin",
                email="admin@siph-ip-manager.com",
                password_hash=get_password_hash("admin123"),  # Change this in production!
                role=UserRole.TEAM_LEADER,
                full_name="System Administrator",
                is_active=True,
            )
            db.add(admin_user)
            db.commit()
            print("✓ Created default admin user")
            print("  Username: admin")
            print("  Password: admin123")
            print("  ⚠ WARNING: Change the default password in production!")
        else:
            print("✓ Admin user already exists")
        
        print("\n✓ Database initialized successfully!")
        
    except Exception as e:
        print(f"✗ Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()


if __name__ == "__main__":
    print("Initializing database...")
    init_db()

