"""take "Original Material" out of the color list"""
from alembic import op

revision = '0002'
down_revision = '0001'
branch_labels = None
depends_on = None


def upgrade():
    # Hidden, not deleted, because older requests may still use it.
    op.execute("UPDATE woods SET is_active = false WHERE texture_url = 'original'")


def downgrade():
    op.execute("UPDATE woods SET is_active = true WHERE texture_url = 'original'")
