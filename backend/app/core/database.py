from sqlalchemy import create_engine, event
from sqlalchemy.orm import sessionmaker, DeclarativeBase

DB_PATH = "app/data/db.sqlite"

engine = create_engine(
    f"sqlite:///{DB_PATH}",
    connect_args={"check_same_thread": False},
)

# @event.listens_for(engine, "connect")
# def _sqlite_pragmas(dbapi_conn, _):
#     cur = dbapi_conn.cursor()
#     cur.execute("PRAGMA foreign_keys=ON")   # indispensable pour ON DELETE CASCADE
#     cur.execute("PRAGMA journal_mode=WAL")  # évite les "database is locked"
#     cur.close()

SessionLocal = sessionmaker(bind=engine, autoflush=False, expire_on_commit=False)

class Base(DeclarativeBase):
    pass

def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()