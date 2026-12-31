from logging.config import fileConfig

from alembic import context

from db import Base, engine
from models import foods, users  # noqa: F401  (registers the tables)

fileConfig(context.config.config_file_name, disable_existing_loggers=False)

with engine.connect() as connection:
    context.configure(connection=connection, target_metadata=Base.metadata)
    with context.begin_transaction():
        context.run_migrations()
