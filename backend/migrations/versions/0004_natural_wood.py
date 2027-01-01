"""twelve natural wood colors instead of the six old photos, and door design 17"""
import sqlalchemy as sa
from alembic import op

revision = '0004'
down_revision = '0003'
branch_labels = None
depends_on = None

old_photos = [f"/design/colors/Wood{number}.jpg" for number in ("1", "2", "3", "4", "5", "049")]
colors = [
    "White Oak", "Natural Oak", "Honey Oak", "Gray Oak", "Smoked Oak", "Ash",
    "Beech", "Cherry", "Teak", "Mahogany", "Walnut", "Wenge",
]


def run(command, **values):
    op.execute(sa.text(command).bindparams(**values))


def show(photo, yes):
    run("UPDATE woods SET is_active = :yes WHERE texture_url = :photo", photo=photo, yes=yes)


def address(name):
    return f"/design/colors/{name.lower().replace(' ', '-')}.jpg"


def upgrade():
    # The old colors are only hidden, because requests that were already sent use them.
    for photo in old_photos:
        show(photo, False)
    # The first version of the app gave its colors their ids without moving this counter
    run("SELECT setval('woods_id_seq', (SELECT max(id) FROM woods))")
    # An empty table stays empty: scripts/populate_design_data.py fills it with the new list.
    for name in colors:
        run("""INSERT INTO woods (name, texture_url, is_active) SELECT CAST(:name AS varchar), CAST(:photo AS varchar), true
               WHERE EXISTS (SELECT 1 FROM woods) AND NOT EXISTS (SELECT 1 FROM woods WHERE texture_url = :photo)""",
            name=name, photo=address(name))
        show(address(name), True)
    # The number of a design is its number in the 3D file, so this one must be 17
    run("""INSERT INTO door_designs (id, name, is_active) SELECT 17, 'D17 Inlay', true
           WHERE EXISTS (SELECT 1 FROM door_designs) ON CONFLICT (id) DO UPDATE SET is_active = true""")
    run("SELECT setval('door_designs_id_seq', greatest(17, (SELECT max(id) FROM door_designs))) WHERE EXISTS (SELECT 1 FROM door_designs)")


def downgrade():
    for name in colors:
        show(address(name), False)
    for photo in old_photos:
        show(photo, True)
    run("UPDATE door_designs SET is_active = false WHERE id = 17")
