from alembic import context
from app import models  # noqa: F401, tells Alembic which tables the app has
from app.database import Base, engine

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
