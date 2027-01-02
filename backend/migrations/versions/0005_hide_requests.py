"""a request that the customer deletes is only hidden from the customer"""
import sqlalchemy as sa
from alembic import op

revision = '0005'
down_revision = '0004'
branch_labels = None
depends_on = None


def upgrade():
    op.add_column('projects', sa.Column('hidden_by_customer', sa.Boolean(), server_default=sa.false(), nullable=False))


def downgrade():
    op.drop_column('projects', 'hidden_by_customer')
