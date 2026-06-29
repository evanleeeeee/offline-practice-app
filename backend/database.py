from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, sessionmaker

from backend.config import ATTACHMENTS_DIR, BACKUPS_DIR, DATA_DIR, DATABASE_URL


class Base(DeclarativeBase):
    pass


engine = create_engine(
    DATABASE_URL,
    connect_args={"check_same_thread": False},
    echo=False,
)


@event.listens_for(engine, "connect")
def set_sqlite_pragma(dbapi_connection, _connection_record):
    cursor = dbapi_connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def _column_names(conn, table: str) -> set[str]:
    rows = conn.exec_driver_sql(f"PRAGMA table_info({table})").fetchall()
    return {row[1] for row in rows}


def run_migrations():
    """Lightweight SQLite migrations for brownfield installs."""
    with engine.begin() as conn:
        q_cols = _column_names(conn, "questions")
        if "content_format" not in q_cols:
            conn.exec_driver_sql(
                "ALTER TABLE questions ADD COLUMN content_format VARCHAR(16) NOT NULL DEFAULT 'plain'"
            )
        opt_cols = _column_names(conn, "question_options")
        if "is_correct" not in opt_cols:
            conn.exec_driver_sql(
                "ALTER TABLE question_options ADD COLUMN is_correct BOOLEAN NOT NULL DEFAULT 0"
            )


def init_db():
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    ATTACHMENTS_DIR.mkdir(parents=True, exist_ok=True)
    BACKUPS_DIR.mkdir(parents=True, exist_ok=True)
    from backend.models import (  # noqa: F401
        category,
        exam,
        practice,
        question,
        subject,
        system_settings,
        tag,
        wrong_book,
    )

    Base.metadata.create_all(bind=engine)
    run_migrations()


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
