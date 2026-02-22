import sys
sys.path.append('/app')

from app.database import engine
from sqlalchemy import text

print("🔄 Running database migration...")
print("Adding new columns to projects table...")

# Run this ONCE after deployment to add new columns
with engine.connect() as conn:
    try:
        conn.execute(text("""
            ALTER TABLE projects 
            ADD COLUMN IF NOT EXISTS company_name VARCHAR(255),
            ADD COLUMN IF NOT EXISTS client_full_name VARCHAR(255),
            ADD COLUMN IF NOT EXISTS client_phone VARCHAR(50),
            ADD COLUMN IF NOT EXISTS quantity INTEGER DEFAULT 1,
            ADD COLUMN IF NOT EXISTS delivery_method VARCHAR(50),
            ADD COLUMN IF NOT EXISTS delivery_address TEXT,
            ADD COLUMN IF NOT EXISTS status VARCHAR(50) DEFAULT 'pending',
            ADD COLUMN IF NOT EXISTS rejection_reason TEXT,
            ADD COLUMN IF NOT EXISTS rejected_at TIMESTAMP WITH TIME ZONE,
            ADD COLUMN IF NOT EXISTS approved_at TIMESTAMP WITH TIME ZONE
        """))
        conn.commit()
        print("✅ Database migration completed successfully!")
        print("   - Added client information fields")
        print("   - Added approval system fields")
    except Exception as e:
        print(f"❌ Migration failed: {e}")
        conn.rollback()
        raise