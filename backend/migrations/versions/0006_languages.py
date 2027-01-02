"""the language of an account, and Arabic and Persian names for designs and colors"""
import sqlalchemy as sa
from alembic import op

from app.catalog import COLORS, design_rows

revision = '0006'
down_revision = '0005'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('users', sa.Column('language', sa.String(2), nullable=True))
    for table in ('woods', 'door_designs'):
        for column in ('name_ar', 'name_fa'):
            op.add_column(table, sa.Column(column, sa.String(100), nullable=True))

    def translate(table, name, arabic, persian):
        # By name, so that a name given by InWinn never gets a translation that does not fit
        op.execute(sa.text(f"UPDATE {table} SET name_ar = :arabic, name_fa = :persian WHERE name = :name")
                   .bindparams(name=name, arabic=arabic, persian=persian))
    for name, others in COLORS.items():
        translate('woods', name, *others)
    for _, name, *others in design_rows():
        translate('door_designs', name, *others)


def downgrade():
    for table in ('door_designs', 'woods'):
        for column in ('name_fa', 'name_ar'):
            op.drop_column(table, column)
    op.drop_column('users', 'language')
