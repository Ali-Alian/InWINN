import sys
sys.path.append('/app')

from app.database import SessionLocal
from app.models import Wood, DoorDesign, FrameDesign

db = SessionLocal()

print("🧹 Cleaning existing data...")
db.query(Wood).delete()
db.query(DoorDesign).delete()
db.query(FrameDesign).delete()
db.commit()

print("🌳 Adding wood textures...")
woods = [
    {"id": 99, "name": "Original Material", "texture_url": "original", "is_active": True},
    {"id": 1, "name": "Teak Wood", "texture_url": "/design/Colors/Wood1.jpg", "is_active": True},
    {"id": 2, "name": "Light Oak", "texture_url": "/design/Colors/Wood2.jpg", "is_active": True},
    {"id": 3, "name": "Mahogany", "texture_url": "/design/Colors/Wood3.jpg", "is_active": True},
    {"id": 4, "name": "White Ash", "texture_url": "/design/Colors/Wood4.jpg", "is_active": True},
    {"id": 5, "name": "Walnut", "texture_url": "/design/Colors/Wood5.jpg", "is_active": True},
]

for wood_data in woods:
    wood = Wood(**wood_data)
    db.add(wood)
    print(f"  ✓ Added: {wood_data['name']}")

print("\n🚪 Adding door designs...")
door_designs = [
    {"id": 1, "name": "Flat Panel Door", "design_url": None, "is_active": True},
    {"id": 2, "name": "3-Panel Door", "design_url": None, "is_active": True},
    {"id": 3, "name": "Modern Door", "design_url": None, "is_active": True},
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
print(f"   - {len(woods)} wood types")
print(f"   - {len(door_designs)} door designs")
print(f"   - {len(frame_designs)} frame designs")

db.close()