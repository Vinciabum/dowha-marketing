import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
TELEGRAM_BOT_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
TELEGRAM_ALLOWED_USER_ID = int(os.getenv("TELEGRAM_ALLOWED_USER_ID", "0"))

# AI
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
GOOGLE_AI_API_KEY = os.getenv("GOOGLE_AI_API_KEY", "")

# Tistory
TISTORY_ACCESS_TOKEN = os.getenv("TISTORY_ACCESS_TOKEN", "")
TISTORY_BLOG_NAME = os.getenv("TISTORY_BLOG_NAME", "")

# Meta
META_ACCESS_TOKEN = os.getenv("META_ACCESS_TOKEN", "")
INSTAGRAM_BUSINESS_ID = os.getenv("INSTAGRAM_BUSINESS_ID", "")
THREADS_USER_ID = os.getenv("THREADS_USER_ID", "")


def validate_required():
    """실행 시 필수 환경변수 검증 (main.py에서 호출)"""
    required = {
        "TELEGRAM_BOT_TOKEN": TELEGRAM_BOT_TOKEN,
        "ANTHROPIC_API_KEY": ANTHROPIC_API_KEY,
        "GOOGLE_AI_API_KEY": GOOGLE_AI_API_KEY,
        "TISTORY_ACCESS_TOKEN": TISTORY_ACCESS_TOKEN,
        "META_ACCESS_TOKEN": META_ACCESS_TOKEN,
    }
    missing = [k for k, v in required.items() if not v]
    if missing:
        raise EnvironmentError(f"필수 환경변수 누락: {', '.join(missing)}")

# DB
DB_PATH = os.getenv("DB_PATH", "marketing_agent.db")

# 비즈니스 상수
TOPICS = ["증명사진", "프로필사진", "가족사진", "반려견증명사진", "취업사진"]
PLATFORMS = ["tistory", "instagram", "threads"]
MAX_RETRY = 3
