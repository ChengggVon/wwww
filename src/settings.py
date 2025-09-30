import configparser
import sys

config = configparser.ConfigParser()
with open("config.ini", encoding="utf-8") as f:
    config.read_file(f)

# Channel 設定
CHANNEL_ACCESS_TOKEN = config.get("Line", "CHANNEL_ACCESS_TOKEN", fallback=None)
CHANNEL_SECRET = config.get("Line", "CHANNEL_SECRET", fallback=None)
if CHANNEL_SECRET is None:
    print('Specify LINE_CHANNEL_SECRET as environment variable.')
    sys.exit(1)
if CHANNEL_ACCESS_TOKEN is None:
    print('Specify LINE_CHANNEL_ACCESS_TOKEN as environment variable.')
    sys.exit(1)

# 可接收通報的群組 ID 清單（從 config.ini 中讀取，以逗號分隔）
ALLOWED_GROUP_IDS = set(
    gid.strip() for gid in config.get("LineBot", "ALLOWED_GROUP_IDS", fallback="").split(",") if gid.strip()
)

# Ngrok 靜態網址前綴
NGROK_BASE_URL = config.get("LineBot", "NGROK_BASE_URL", fallback="")

GEMINI_API_KEY = config.get("Gemini", "API_KEY", fallback=None)
if GEMINI_API_KEY is None:
    print('Specify GEMINI_API_KEY as environment variable.')
    sys.exit(1)