from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "app.db"

DATABASE_URL = f"sqlite+aiosqlite:///{DB_PATH.as_posix()}"
print(DATABASE_URL)