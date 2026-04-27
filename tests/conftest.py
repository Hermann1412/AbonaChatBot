"""Make the bot/ package importable from the tests/ folder."""
import sys
from pathlib import Path

BOT_DIR = Path(__file__).resolve().parent.parent / "bot"
sys.path.insert(0, str(BOT_DIR))
