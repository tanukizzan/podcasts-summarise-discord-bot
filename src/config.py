import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv(Path(__file__).resolve().parent.parent / ".env")

# ── ディレクトリ ──
BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data"
AUDIO_DIR = DATA_DIR / "audio"
TRANSCRIPTS_DIR = DATA_DIR / "transcripts"
REPORTS_DIR = DATA_DIR / "reports"
LOGS_DIR = DATA_DIR / "logs"

for d in (AUDIO_DIR, TRANSCRIPTS_DIR, REPORTS_DIR, LOGS_DIR):
    d.mkdir(parents=True, exist_ok=True)

# ── RSS ──
RSS_URL = "https://www.nhk.or.jp/s-media/news/podcast/list/v1/all.xml"
MAX_EPISODES = 1

# ── Whisper ──
WHISPER_MODEL = "mlx-community/whisper-large-v3-turbo"

# ── Ollama ──
OLLAMA_MODEL = "qwen3:4b"
OLLAMA_TIMEOUT = None  # タイムアウト無効

# ── Discord ──
DISCORD_WEBHOOK_URL = os.getenv("DISCORD_WEBHOOK_URL", "")
