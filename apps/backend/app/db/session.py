from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker

from ..core.config import settings

sqlite = settings.database_url.startswith("sqlite")
engine = create_engine(
    settings.database_url,
    connect_args={"check_same_thread": False} if sqlite else {},
    pool_pre_ping=True,
    hide_parameters=True,
)
if sqlite:

    @event.listens_for(engine, "connect")
    def sqlite_foreign_keys(connection, _):
        connection.execute("PRAGMA foreign_keys=ON")


SessionLocal = sessionmaker(bind=engine, autoflush=False)
