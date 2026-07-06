"""Terry configuration and resource paths."""
from __future__ import annotations

import sys
from pathlib import Path

APP_VERSION = "0.2.0"


def get_base_dir() -> Path:
    if getattr(sys, "frozen", False) and hasattr(sys, "_MEIPASS"):
        return Path(sys._MEIPASS)
    return Path(__file__).resolve().parent


BASE_DIR = get_base_dir()
ASSET_DIR = BASE_DIR / "assets"
SKINS_DIR = BASE_DIR / "skins"
DATA_DIR = BASE_DIR / "data"
DEFAULT_SKIN_DIR = SKINS_DIR / "default"
ANIM_DIR = DEFAULT_SKIN_DIR / "animation"
BUBBLE_PATH = DEFAULT_SKIN_DIR / "speech_bubble.png"
APP_ICON_PATH = ASSET_DIR / "app.ico"
LANG_DIR = ASSET_DIR / "lang"
FONT_DIR = ASSET_DIR / "font"
SYSTEM_PROMPT_PATH = BASE_DIR / "system_prompt.txt"
CHAT_HISTORY_PATH = DATA_DIR / "chat_history.json"

# Local LLM (Ollama)
# Terry 0.2 baseline: Gemma 4 12B.
OLLAMA_BASE_URL = "http://localhost:11434"
OLLAMA_MODEL = "gemma4:12b"
OLLAMA_TIMEOUT_SEC = 600
OLLAMA_KEEP_ALIVE = "10m"
OLLAMA_OPTIONS = {
    "temperature": 0.8,
    "top_p": 0.95,
}

# Keep prompts compact on CPU/RAM constrained systems.
RECENT_CHAT_MESSAGES = 20
MAX_SAVED_CHAT_MESSAGES = 200

# Desktop character
SCALE_CHAR = 0.35
SCALE_BUBBLE = 0.16
NORMAL_RANDOM_INTERVAL = 10.0
FACE_HOLD_SEC = 6.0
SLEEP_DURATION_SEC = 30.0
WANDER_INTERVAL_MS_RANGE = (3_000, 7_000)
EAT_SHAKE_DURATION = 0.8
EAT_SHAKE_STRENGTH = 3
ANIM_SPEED_MS = {
    "walk": 240,
    "sleep": 560,
    "speak": 360,
    "eat": 320,
}
