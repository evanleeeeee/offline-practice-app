from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
DB_PATH = DATA_DIR / "quiz.db"
ATTACHMENTS_DIR = DATA_DIR / "attachments"
BACKUPS_DIR = DATA_DIR / "backups"
TEMPLATES_DIR = BASE_DIR / "templates"
STATIC_DIR = BASE_DIR / "backend" / "static"

HOST = "127.0.0.1"
PORT = 8765

WRONG_BOOK_REMOVE_THRESHOLD = 3

DATABASE_URL = f"sqlite:///{DB_PATH.as_posix()}"
