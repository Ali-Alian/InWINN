import sys
sys.path.append('/app')

from app.database import SessionLocal
from app.models import Wood, DoorDesign, FrameDesign, Project

db = SessionLocal()

print("🧹 Cleaning existing data...")
# DELETE PROJECTS FIRST (they reference woods and designs)
db.query(Project).delete()
db.query(Wood).delete()
db.query(DoorDesign).delete()
db.query(FrameDesign).delete()
db.commit()

print("🌳 Adding colors...")
woods = [
    {"id": 99, "name": "Original Material", "texture_url": "original", "is_active": True},
    {"id": 1, "name": "Teak Wood", "texture_url": "/design/colors/Wood1.jpg", "is_active": True},
    {"id": 2, "name": "Light Oak", "texture_url": "/design/colors/Wood2.jpg", "is_active": True},
    {"id": 3, "name": "Mahogany", "texture_url": "/design/colors/Wood3.jpg", "is_active": True},
    {"id": 4, "name": "White Ash", "texture_url": "/design/colors/Wood4.jpg", "is_active": True},
    {"id": 5, "name": "Walnut", "texture_url": "/design/colors/Wood5.jpg", "is_active": True},
    # Example hex colors
    {"id": 10, "name": "Dark Brown", "texture_url": "#5D4037", "is_active": True},
    {"id": 11, "name": "Light Gray", "texture_url": "#BDBDBD", "is_active": True},
    {"id": 12, "name": "Black", "texture_url": "#212121", "is_active": True},
    {"id": 13, "name": "White", "texture_url": "#FAFAFA", "is_active": True},
     {"id": 20, "name": "Realistic Oak Floor", "texture_url": "/design/colors/Wood049.jpg", "is_active": True},
]

for wood_data in woods:
    wood = Wood(**wood_data)
    db.add(wood)
    print(f"  ✓ Added: {wood_data['name']}")

print("\n🚪 Adding door designs (16 designs)...")
door_designs = [
    {"id": 1, "name": "Design 1", "design_url": None, "is_active": True},
    {"id": 2, "name": "Design 2", "design_url": None, "is_active": True},
    {"id": 3, "name": "Design 3", "design_url": None, "is_active": True},
    {"id": 4, "name": "Design 4", "design_url": None, "is_active": True},
    {"id": 5, "name": "Design 5", "design_url": None, "is_active": True},
    {"id": 6, "name": "Design 6", "design_url": None, "is_active": True},
    {"id": 7, "name": "Design 7", "design_url": None, "is_active": True},
    {"id": 8, "name": "Design 8", "design_url": None, "is_active": True},
    {"id": 9, "name": "Design 9", "design_url": None, "is_active": True},
    {"id": 10, "name": "Design 10", "design_url": None, "is_active": True},
    {"id": 11, "name": "Design 11", "design_url": None, "is_active": True},
    {"id": 12, "name": "Design 12", "design_url": None, "is_active": True},
    {"id": 13, "name": "Design 13", "design_url": None, "is_active": True},
    {"id": 14, "name": "Design 14", "design_url": None, "is_active": True},
    {"id": 15, "name": "Design 15", "design_url": None, "is_active": True},
    {"id": 16, "name": "Design 16", "design_url": None, "is_active": True},
]

for design_data in door_designs:
    design = DoorDesign(**design_data)
    db.add(design)
    print(f"  ✓ Added: {design_data['name']}")

print("\n🖼️ Adding frame designs...")
frame_designs = [
    {"id": 1, "name": "Standard Frame", "design_url": None, "is_active": True},
]

for frame_data in frame_designs:
    frame = FrameDesign(**frame_data)
    db.add(frame)
    print(f"  ✓ Added: {frame_data['name']}")

db.commit()
print("\n✅ Database populated successfully!")
print(f"   - {len(woods)} colors")
print(f"   - {len(door_designs)} door designs (NEW: 16 designs!)")
print(f"   - {len(frame_designs)} frame designs")
print("\n⚠️  Note: All existing projects were deleted")

db.close()