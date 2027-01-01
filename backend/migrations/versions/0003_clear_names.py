"""give the designs and colors names that say what you see"""
import sqlalchemy as sa
from alembic import op

revision = '0003'
down_revision = '0002'
branch_labels = None
depends_on = None

designs = [
    "Column", "Oval", "Woven", "Bubbles", "Half Moon", "Medallion", "Capsule", "Ribbon",
    "Wave", "Five Panel", "Twin Arch", "Arch", "Diamond", "Ladder", "Six Panel", "Two Panel",
]
# The old names of three photos did not match the wood that they show
colors = [
    ("/design/colors/Wood1.jpg", "Teak Wood", "Teak"),
    ("/design/colors/Wood2.jpg", "Light Oak", "Walnut"),
    ("/design/colors/Wood3.jpg", "Mahogany", "Oak"),
    ("/design/colors/Wood5.jpg", "Walnut", "Mahogany"),
    ("/design/colors/Wood049.jpg", "Realistic Oak Floor", "Gray Oak"),
]


def rename(table, key, value, old, new):
    # Only if the name is still the old one, so that a name given by InWinn is never lost
    op.execute(sa.text(f"UPDATE {table} SET name = :new WHERE {key} = :value AND name = :old").bindparams(new=new, value=value, old=old))


def upgrade():
    for number, name in enumerate(designs, 1):
        rename("door_designs", "id", number, f"Design {number}", f"D{number} {name}")
    for photo, old, new in colors:
        rename("woods", "texture_url", photo, old, new)


def downgrade():
    for number, name in enumerate(designs, 1):
        rename("door_designs", "id", number, f"D{number} {name}", f"Design {number}")
    for photo, old, new in colors:
        rename("woods", "texture_url", photo, new, old)
