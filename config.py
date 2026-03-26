import os
import sys
from pathlib import Path
from dotenv import load_dotenv

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
else:
    BASE_DIR = Path(__file__).resolve().parent

load_dotenv(BASE_DIR / ".env")

APP_NAME = "Smart Notes V2"
APP_ORG = "DungPham"

DB_FILE = "notes.db"
DB_PATH = BASE_DIR / DB_FILE

GEMINI_API_KEY = os.getenv("key")

DEFAULT_NOTE_WIDTH = 320
DEFAULT_NOTE_HEIGHT = 260

WINDOW_MIN_WIDTH = 420
WINDOW_MIN_HEIGHT = 520

AUTO_SAVE_DELAY_MS = 1200