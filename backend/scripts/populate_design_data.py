"""Fills an empty database with the colors, door designs and frame designs.

Tables that already have data are left alone, so this is safe to run again.
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.database import SessionLocal
from app.models import Wood, DoorDesign, FrameDesign

woods = [
    {"id": 99, "name": "Original Material", "texture_url": "original"},
    {"id": 1, "name": "Teak Wood", "texture_url": "/design/colors/Wood1.jpg"},
    {"id": 2, "name": "Light Oak", "texture_url": "/design/colors/Wood2.jpg"},
    {"id": 3, "name": "Mahogany", "texture_url": "/design/colors/Wood3.jpg"},
    {"id": 4, "name": "White Ash", "texture_url": "/design/colors/Wood4.jpg"},
    {"id": 5, "name": "Walnut", "texture_url": "/design/colors/Wood5.jpg"},
    {"id": 10, "name": "Dark Brown", "texture_url": "#5D4037"},
    {"id": 11, "name": "Light Gray", "texture_url": "#BDBDBD"},
    {"id": 12, "name": "Black", "texture_url": "#212121"},
    {"id": 13, "name": "White", "texture_url": "#FAFAFA"},
    {"id": 20, "name": "Realistic Oak Floor", "texture_url": "/design/colors/Wood049.jpg"},
]
# The id of a design is its number in the 3D model: design 1 is the mesh d_1
door_designs = [{"id": number, "name": f"Design {number}"} for number in range(1, 17)]
frame_designs = [{"id": 1, "name": "Standard Frame"}]

with SessionLocal() as db:
    for model, rows in [(Wood, woods), (DoorDesign, door_designs), (FrameDesign, frame_designs)]:
        table = model.__tablename__
        if db.query(model).first():
            print(f"{table}: already has data, nothing changed")
            continue
        db.add_all(model(**row) for row in rows)
        db.flush()
        # These rows choose their own ids, so move the automatic id counter past them
        db.execute(text(f"SELECT setval('{table}_id_seq', (SELECT max(id) FROM {table}))"))
        print(f"{table}: added {len(rows)}")
    db.commit()
