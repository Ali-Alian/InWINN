"""Fills an empty database with the colors, door designs and frame designs.

Tables that already have data are left alone, so this is safe to run again.
"""
import os
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from sqlalchemy import text
from app.database import SessionLocal
from app.models import Wood, DoorDesign, FrameDesign

# The photos are made by tools/wood
wood_names = [
    "White Oak", "Natural Oak", "Honey Oak", "Gray Oak", "Smoked Oak", "Ash",
    "Beech", "Cherry", "Teak", "Mahogany", "Walnut", "Wenge",
]
woods = [
    *({"name": name, "texture_url": f"/design/colors/{name.lower().replace(' ', '-')}.jpg"} for name in wood_names),
    {"name": "Dark Brown", "texture_url": "#5D4037"},
    {"name": "Light Gray", "texture_url": "#BDBDBD"},
    {"name": "Black", "texture_url": "#212121"},
    {"name": "White", "texture_url": "#FAFAFA"},
]
woods = [{"id": number, **wood} for number, wood in enumerate(woods, 1)]
# The id of a design is its number in the 3D model: design 1 is the mesh d_1
design_names = [
    "Column", "Oval", "Woven", "Bubbles", "Half Moon", "Medallion", "Capsule", "Ribbon",
    "Wave", "Five Panel", "Twin Arch", "Arch", "Diamond", "Ladder", "Six Panel", "Two Panel",
    "Inlay",
]
door_designs = [{"id": number, "name": f"D{number} {name}"} for number, name in enumerate(design_names, 1)]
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
