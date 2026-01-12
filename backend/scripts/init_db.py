"""
Initialize database with default data (woods, designs, etc.)
Run this script after database is created.
"""
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from app.database import SessionLocal, engine, Base
from app.models import Wood, DoorDesign, FrameDesign, Model3D

def init_default_data():
    # Create database tables if they don't exist
    Base.metadata.create_all(bind=engine)
    
    db = SessionLocal()
    
    try:
        # Check if data already exists
        if db.query(Wood).count() > 0:
            print("Database already initialized with default data.")
            return
        
        # Add default wood types
        woods = [
            Wood(name="Wood 1", texture_url="/Design/Colors/Wood1.jpg"),
            Wood(name="Wood 2", texture_url="/Design/Colors/Wood2.jpg"),
            Wood(name="Wood 3", texture_url="/Design/Colors/Wood3.jpg"),
            Wood(name="Wood 4", texture_url="/Design/Colors/Wood4.jpg"),
            Wood(name="Wood 5", texture_url="/Design/Colors/Wood5.jpg"),
        ]
        
        for wood in woods:
            db.add(wood)
        
        # Add default 3D model
        model = Model3D(
            name="Default Door",
            model_url="/Design/3D model/door_gltF/door.gltf"
        )
        db.add(model)
        
        db.commit()
        print("Default data initialized successfully!")
        
    except Exception as e:
        print(f"Error initializing database: {e}")
        db.rollback()
    finally:
        db.close()

if __name__ == "__main__":
    init_default_data()



