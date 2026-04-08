# 마케팅 에이전트 구현 계획

> **For agentic workers:** REQUIRED: Use superpowers:subagent-driven-development (if subagents available) or superpowers:executing-plans to implement this plan. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 사진관 비즈니스(증명사진 등 5주제)의 Tistory/Instagram/Threads 마케팅을 Telegram 챗봇으로 자동화하는 에이전트 구축

**Architecture:** 하네스 엔지니어링 기반 모듈형 Python 패키지. harness/ 레이어가 상태관리·가드레일·재시도·훅을 담당하며, content/와 platforms/는 Sub-Agent 패턴으로 격리 실행. Telegram 봇이 유일한 진입점.

**Tech Stack:** python-telegram-bot 20+(async), anthropic, google-generativeai, APScheduler, aiosqlite, httpx, python-dotenv

---

## 파일 구조 (전체)

```
marketing-agent/
├── AGENTS.md
├── main.py
├── config.py
├── .env.example
├── requirements.txt
├── harness/
│   ├── __init__.py
│   ├── state.py
│   ├── guardrails.py
│   ├── retry.py
│   └── hooks.py
├── bot/
│   ├── __init__.py
│   ├── telegram_bot.py
│   ├── handlers.py
│   ├── keyboards.py
│   └── notifications.py
├── content/
│   ├── __init__.py
│   ├── generator.py
│   ├── image_handler.py
│   └── templates/
│       ├── __init__.py
│       ├── base.py
│       ├── tistory.py
│       ├── instagram.py
│       └── threads.py
├── platforms/
│   ├── __init__.py
│   ├── base.py
│   ├── tistory.py
│   ├── instagram.py
│   └── threads.py
├── scheduler/
│   ├── __init__.py
│   └── scheduler.py
├── analytics/
│   ├── __init__.py
│   ├── tracker.py
│   └── reporter.py
├── storage/
│   ├── __init__.py
│   └── database.py
├── tests/
│   ├── test_database.py
│   ├── test_templates.py
│   ├── test_generator.py
│   ├── test_retry.py
│   ├── test_guardrails.py
│   ├── test_platforms.py
│   └── test_scheduler.py
└── samples/
    ├── 증명사진/
    ├── 프로필사진/
    ├── 가족사진/
    ├── 반려견증명사진/
    └── 취업사진/
```

---

## Chunk 1: 프로젝트 기반 세팅

### Task 1: 폴더 구조 및 패키지 초기화

**Files:**
- Create: `marketing-agent/` (루트 폴더 및 모든 하위 디렉토리)
- Create: 각 패키지의 `__init__.py`

- [ ] **Step 1: 폴더 및 __init__.py 생성**

```bash
cd "C:/Users/user/Desktop/dowha marketing"
mkdir -p marketing-agent/{harness,bot,content/templates,platforms,scheduler,analytics,storage,tests}
mkdir -p marketing-agent/samples/{증명사진,프로필사진,가족사진,반려견증명사진,취업사진}
touch marketing-agent/{harness,bot,content,content/templates,platforms,scheduler,analytics,storage,tests}/__init__.py
```

- [ ] **Step 2: 생성 확인**

```bash
find marketing-agent -name "__init__.py" | sort
```
Expected: 9개 __init__.py 출력

---

### Task 2: requirements.txt 및 .env.example

**Files:**
- Create: `marketing-agent/requirements.txt`
- Create: `marketing-agent/.env.example`

- [ ] **Step 1: requirements.txt 작성**

```
python-telegram-bot==20.7
anthropic==0.23.1
google-generativeai==0.5.4
APScheduler==3.10.4
aiosqlite==0.20.0
httpx==0.27.0
python-dotenv==1.0.1
pytest==8.1.1
pytest-asyncio==0.23.6
```

- [ ] **Step 2: .env.example 작성**

```
# Telegram
TELEGRAM_BOT_TOKEN=your_telegram_bot_token_here
TELEGRAM_ALLOWED_USER_ID=your_telegram_user_id_here

# AI
ANTHROPIC_API_KEY=your_anthropic_api_key_here
GOOGLE_AI_API_KEY=your_google_ai_api_key_here

# Tistory
TISTORY_ACCESS_TOKEN=your_tistory_access_token_here
TISTORY_BLOG_NAME=your_blog_name_here

# Instagram / Threads (Meta Graph API)
META_ACCESS_TOKEN=your_meta_access_token_here
INSTAGRAM_BUSINESS_ID=your_instagram_business_id_here
THREADS_USER_ID=your_threads_user_id_here

# DB
DB_PATH=marketing_agent.db
```

- [ ] **Step 3: 패키지 설치**

```bash
cd marketing-agent
pip install -r requirements.txt
```

Expected: Successfully installed 출력

---

### Task 3: config.py

**Files:**
- Create: `marketing-agent/config.py`

- [ ] **Step 1: config.py 작성**

```python
import os
from dotenv import load_dotenv

load_dotenv()

# Telegram
TELEGRAM_BOT_TOKEN = os.environ["TELEGRAM_BOT_TOKEN"]
TELEGRAM_ALLOWED_USER_ID = int(os.environ["TELEGRAM_ALLOWED_USER_ID"])

# AI
ANTHROPIC_API_KEY = os.environ["ANTHROPIC_API_KEY"]
GOOGLE_AI_API_KEY = os.environ["GOOGLE_AI_API_KEY"]

# Tistory
TISTORY_ACCESS_TOKEN = os.environ["TISTORY_ACCESS_TOKEN"]
TISTORY_BLOG_NAME = os.environ["TISTORY_BLOG_NAME"]

# Meta
META_ACCESS_TOKEN = os.environ["META_ACCESS_TOKEN"]
INSTAGRAM_BUSINESS_ID = os.environ["INSTAGRAM_BUSINESS_ID"]
THREADS_USER_ID = os.environ["THREADS_USER_ID"]

# DB
DB_PATH = os.getenv("DB_PATH", "marketing_agent.db")

# 비즈니스 상수
TOPICS = ["증명사진", "프로필사진", "가족사진", "반려견증명사진", "취업사진"]
PLATFORMS = ["tistory", "instagram", "threads"]
MAX_RETRY = 3
```

- [ ] **Step 2: .env 파일 생성 후 동작 확인**

```bash
cp .env.example .env
# .env 파일에 실제 값 입력 후:
python -c "import config; print('config OK:', config.TOPICS)"
```

Expected: `config OK: ['증명사진', '프로필사진', '가족사진', '반려견증명사진', '취업사진']`

---

### Task 4: storage/database.py

**Files:**
- Create: `marketing-agent/storage/database.py`
- Create: `marketing-agent/tests/test_database.py`

- [ ] **Step 1: 테스트 먼저 작성**

```python
# tests/test_database.py
import pytest
import asyncio
import os
from storage.database import Database

DB_TEST_PATH = "test_marketing.db"

@pytest.fixture
async def db():
    database = Database(DB_TEST_PATH)
    await database.init()
    yield database
    os.remove(DB_TEST_PATH)

@pytest.mark.asyncio
async def test_init_creates_tables(db):
    # posts 테이블 존재 확인
    async with db.conn.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name='posts'"
    ) as cursor:
        row = await cursor.fetchone()
    assert row is not None

@pytest.mark.asyncio
async def test_save_and_get_post(db):
    post_id = await db.save_post(
        topic="증명사진",
        platform="tistory",
        content="테스트 내용",
        status="pending"
    )
    post = await db.get_post(post_id)
    assert post["topic"] == "증명사진"
    assert post["platform"] == "tistory"
    assert post["status"] == "pending"

@pytest.mark.asyncio
async def test_update_post_status(db):
    post_id = await db.save_post("프로필사진", "instagram", "내용", "pending")
    await db.update_post_status(post_id, "posted", url="https://instagram.com/p/abc")
    post = await db.get_post(post_id)
    assert post["status"] == "posted"
    assert post["url"] == "https://instagram.com/p/abc"
```

- [ ] **Step 2: 테스트 실행 → 실패 확인**

```bash
pytest tests/test_database.py -v
```
Expected: FAIL (Database not defined)

- [ ] **Step 3: database.py 구현**

```python
# storage/database.py
import aiosqlite
from datetime import datetime

class Database:
    def __init__(self, db_path: str):
        self.db_path = db_path
        self.conn = None

    async def init(self):
        self.conn = await aiosqlite.connect(self.db_path)
        self.conn.row_factory = aiosqlite.Row
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS posts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                topic TEXT NOT NULL,
                platform TEXT NOT NULL,
                content TEXT,
                image_path TEXT,
                status TEXT DEFAULT 'pending',
                url TEXT,
                scheduled_at TEXT,
                posted_at TEXT,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await self.conn.execute("""
            CREATE TABLE IF NOT EXISTS analytics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                post_id INTEGER REFERENCES posts(id),
                views INTEGER DEFAULT 0,
                likes INTEGER DEFAULT 0,
                collected_at TEXT DEFAULT CURRENT_TIMESTAMP
            )
        """)
        await self.conn.commit()

    async def save_post(self, topic: str, platform: str, content: str,
                        status: str = "pending", image_path: str = None,
                        scheduled_at: str = None) -> int:
        cursor = await self.conn.execute(
            """INSERT INTO posts (topic, platform, content, image_path, status, scheduled_at)
               VALUES (?, ?, ?, ?, ?, ?)""",
            (topic, platform, content, image_path, status, scheduled_at)
        )
        await self.conn.commit()
        return cursor.lastrowid

    async def get_post(self, post_id: int) -> dict:
        async with self.conn.execute(
            "SELECT * FROM posts WHERE id = ?", (post_id,)
        ) as cursor:
            row = await cursor.fetchone()
            return dict(row) if row else None

    async def update_post_status(self, post_id: int, status: str,
                                  url: str = None):
        posted_at = datetime.now().isoformat() if status == "posted" else None
        await self.conn.execute(
            "UPDATE posts SET status=?, url=?, posted_at=? WHERE id=?",
            (status, url, posted_at, post_id)
        )
        await self.conn.commit()

    async def get_pending_scheduled(self) -> list:
        async with self.conn.execute(
            """SELECT * FROM posts WHERE status='scheduled'
               AND scheduled_at <= datetime('now')"""
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    async def save_analytics(self, post_id: int, views: int, likes: int):
        await self.conn.execute(
            "INSERT INTO analytics (post_id, views, likes) VALUES (?, ?, ?)",
            (post_id, views, likes)
        )
        await self.conn.commit()

    async def get_recent_posts(self, limit: int = 10) -> list:
        async with self.conn.execute(
            "SELECT * FROM posts ORDER BY created_at DESC LIMIT ?", (limit,)
        ) as cursor:
            rows = await cursor.fetchall()
            return [dict(r) for r in rows]

    async def close(self):
        if self.conn:
            await self.conn.close()
```

- [ ] **Step 4: 테스트 통과 확인**

```bash
pytest tests/test_database.py -v
```
Expected: 3 passed

- [ ] **Step 5: 커밋**

```bash
git init
git add .
git commit -m "feat: Phase 1 - 프로젝트 기반 세팅 (config, DB, requirements)"
```

---

### Task 5: AGENTS.md 작성

**Files:**
- Create: `marketing-agent/AGENTS.md`

- [ ] **Step 1: AGENTS.md 작성 (60줄 이하 유지)**

```markdown
# 마케팅 에이전트 행동 지침

## 포스팅 원칙
- 반드시 사용자 승인 후 포스팅 실행 (guardrails.py 통과 필수)
- 플랫폼별 톤 엄수: 티스토리=정보/SEO, 인스타=감성, 쓰레드=친근
- 이미지 없이 포스팅 금지

## 콘텐츠 생성
- 주제에 맞는 템플릿만 로드 (불필요한 컨텍스트 주입 금지)
- 티스토리: 800자 이상, SEO 키워드 3개 이상 포함
- 인스타: 150자 이하 캡션 + 해시태그 20개
- 쓰레드: 200자 이하, 질문형 마무리

## 실패 처리
- API 실패 시 retry.py 통해 최대 3회 재시도 (지수 백오프)
- 3회 모두 실패 시 Telegram 알림 후 중단, DB에 failed 상태 저장

## 금지 사항
- 승인 없는 자동 포스팅
- 컨텍스트에 모든 템플릿 동시 로드
- 실패 로그 없이 조용한 실패
```

---

## Chunk 2: Telegram 봇 기반

### Task 6: harness/hooks.py

**Files:**
- Create: `marketing-agent/harness/hooks.py`

- [ ] **Step 1: hooks.py 구현**

```python
# harness/hooks.py
from typing import Callable, Any
import asyncio

_hooks: dict[str, list[Callable]] = {}

def on(event: str):
    """이벤트 훅 등록 데코레이터"""
    def decorator(func: Callable):
        _hooks.setdefault(event, []).append(func)
        return func
    return decorator

async def emit(event: str, **kwargs):
    """이벤트 발생 — 등록된 훅 모두 실행"""
    for handler in _hooks.get(event, []):
        if asyncio.iscoroutinefunction(handler):
            await handler(**kwargs)
        else:
            handler(**kwargs)

# 표준 이벤트 이름 상수
POST_SUCCESS = "post_success"
POST_FAILED = "post_failed"
POST_SCHEDULED = "post_scheduled"
PREVIEW_READY = "preview_ready"
```

---

### Task 7: bot/keyboards.py

**Files:**
- Create: `marketing-agent/bot/keyboards.py`

- [ ] **Step 1: keyboards.py 구현**

```python
# bot/keyboards.py
from telegram import InlineKeyboardButton, InlineKeyboardMarkup
from config import TOPICS, PLATFORMS

def topic_keyboard() -> InlineKeyboardMarkup:
    buttons = [[InlineKeyboardButton(t, callback_data=f"topic:{t}")] for t in TOPICS]
    return InlineKeyboardMarkup(buttons)

def platform_keyboard(selected: list[str] = None) -> InlineKeyboardMarkup:
    selected = selected or []
    buttons = []
    for p in PLATFORMS:
        label = f"✅ {p}" if p in selected else p
        buttons.append([InlineKeyboardButton(label, callback_data=f"platform:{p}")])
    buttons.append([
        InlineKeyboardButton("전체 선택", callback_data="platform:all"),
        InlineKeyboardButton("다음 →", callback_data="platform:done"),
    ])
    return InlineKeyboardMarkup(buttons)

def image_source_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton("AI 생성 (Gemini)", callback_data="image:ai")],
        [InlineKeyboardButton("샘플 이미지 사용", callback_data="image:sample")],
        [InlineKeyboardButton("사진 직접 전송", callback_data="image:upload")],
    ]
    return InlineKeyboardMarkup(buttons)

def approval_keyboard() -> InlineKeyboardMarkup:
    buttons = [
        [InlineKeyboardButton("✅ 승인하고 포스팅", callback_data="approve:post")],
        [InlineKeyboardButton("🕐 예약 포스팅", callback_data="approve:schedule")],
        [InlineKeyboardButton("✏️ 수정하기", callback_data="approve:edit")],
        [InlineKeyboardButton("❌ 취소", callback_data="approve:cancel")],
    ]
    return InlineKeyboardMarkup(buttons)
```

---

### Task 8: bot/notifications.py

**Files:**
- Create: `marketing-agent/bot/notifications.py`

- [ ] **Step 1: notifications.py 구현**

```python
# bot/notifications.py
from telegram import Bot

_bot: Bot = None
_chat_id: int = None

def setup(bot: Bot, chat_id: int):
    global _bot, _chat_id
    _bot = bot
    _chat_id = chat_id

async def send(text: str, parse_mode: str = "HTML"):
    if _bot and _chat_id:
        await _bot.send_message(chat_id=_chat_id, text=text, parse_mode=parse_mode)

async def notify_success(platform: str, url: str):
    await send(f"✅ <b>{platform}</b> 포스팅 완료\n{url}")

async def notify_failed(platform: str, reason: str):
    await send(f"❌ <b>{platform}</b> 포스팅 실패\n사유: {reason}")

async def notify_scheduled(platform: str, scheduled_at: str):
    await send(f"🕐 <b>{platform}</b> 예약 완료\n예정 시간: {scheduled_at}")
```

---

### Task 9: bot/handlers.py + bot/telegram_bot.py + main.py

**Files:**
- Create: `marketing-agent/bot/handlers.py`
- Create: `marketing-agent/bot/telegram_bot.py`
- Create: `marketing-agent/main.py`

- [ ] **Step 1: handlers.py 구현 (대화 상태 관리)**

```python
# bot/handlers.py
from telegram import Update
from telegram.ext import ContextTypes, ConversationHandler
from bot.keyboards import (
    topic_keyboard, platform_keyboard,
    image_source_keyboard, approval_keyboard
)
from bot import notifications
import config

# 대화 상태
TOPIC, PLATFORM, IMAGE_SOURCE, AWAITING_UPLOAD, APPROVAL, SCHEDULE_TIME = range(6)

async def start(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    user_id = update.effective_user.id
    if user_id != config.TELEGRAM_ALLOWED_USER_ID:
        await update.message.reply_text("접근 권한이 없습니다.")
        return ConversationHandler.END
    notifications.setup(ctx.bot, update.effective_chat.id)
    await update.message.reply_text(
        "마케팅 에이전트입니다.\n주제를 선택하세요:",
        reply_markup=topic_keyboard()
    )
    return TOPIC

async def select_topic(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    topic = query.data.replace("topic:", "")
    ctx.user_data["topic"] = topic
    ctx.user_data["platforms"] = []
    await query.edit_message_text(
        f"주제: <b>{topic}</b>\n\n플랫폼을 선택하세요 (복수 선택 가능):",
        parse_mode="HTML",
        reply_markup=platform_keyboard()
    )
    return PLATFORM

async def select_platform(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    data = query.data.replace("platform:", "")

    if data == "all":
        ctx.user_data["platforms"] = list(config.PLATFORMS)
    elif data == "done":
        if not ctx.user_data.get("platforms"):
            await query.answer("최소 1개 플랫폼을 선택하세요.", show_alert=True)
            return PLATFORM
        await query.edit_message_text(
            "이미지 소스를 선택하세요:",
            reply_markup=image_source_keyboard()
        )
        return IMAGE_SOURCE
    else:
        platforms = ctx.user_data.get("platforms", [])
        if data in platforms:
            platforms.remove(data)
        else:
            platforms.append(data)
        ctx.user_data["platforms"] = platforms

    await query.edit_message_reply_markup(
        reply_markup=platform_keyboard(ctx.user_data.get("platforms", []))
    )
    return PLATFORM

async def select_image_source(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    source = query.data.replace("image:", "")
    ctx.user_data["image_source"] = source

    if source == "upload":
        await query.edit_message_text("사진을 전송해주세요.")
        return AWAITING_UPLOAD

    await query.edit_message_text("콘텐츠를 생성 중입니다... ⏳")
    await _generate_and_preview(update, ctx)
    return APPROVAL

async def receive_image(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    if update.message.photo:
        photo = update.message.photo[-1]
        file = await photo.get_file()
        path = f"/tmp/tg_upload_{photo.file_id}.jpg"
        await file.download_to_drive(path)
        ctx.user_data["uploaded_image"] = path
        await update.message.reply_text("사진을 받았습니다. 콘텐츠를 생성 중입니다... ⏳")
        await _generate_and_preview(update, ctx)
        return APPROVAL
    await update.message.reply_text("사진 파일을 전송해주세요.")
    return AWAITING_UPLOAD

async def _generate_and_preview(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    from content.generator import generate_all
    from content.image_handler import get_image
    from harness.guardrails import build_preview

    topic = ctx.user_data["topic"]
    platforms = ctx.user_data["platforms"]
    image_source = ctx.user_data.get("image_source", "sample")
    uploaded = ctx.user_data.get("uploaded_image")

    contents = await generate_all(topic, platforms)
    image_path = await get_image(topic, image_source, uploaded)
    ctx.user_data["contents"] = contents
    ctx.user_data["image_path"] = image_path

    preview = build_preview(topic, platforms, contents)
    chat_id = update.effective_chat.id
    bot = update.get_bot() if hasattr(update, 'get_bot') else ctx.bot

    if image_path:
        with open(image_path, "rb") as img:
            await bot.send_photo(
                chat_id=chat_id,
                photo=img,
                caption=preview,
                parse_mode="HTML",
                reply_markup=approval_keyboard()
            )
    else:
        await bot.send_message(
            chat_id=chat_id,
            text=preview,
            parse_mode="HTML",
            reply_markup=approval_keyboard()
        )

async def handle_approval(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    action = query.data.replace("approve:", "")

    if action == "cancel":
        await query.edit_message_caption("취소되었습니다.")
        return ConversationHandler.END

    if action == "schedule":
        await query.edit_message_caption(
            "예약 시간을 입력하세요 (예: 2026-04-09 10:00):"
        )
        return SCHEDULE_TIME

    if action == "post":
        await query.edit_message_caption("포스팅 중입니다... ⏳")
        await _execute_posting(ctx)
        return ConversationHandler.END

    if action == "edit":
        await query.edit_message_caption(
            "수정할 내용을 입력해주세요 (예: '티스토리 제목 바꿔줘'):"
        )
        return APPROVAL

async def handle_schedule_time(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    scheduled_at = update.message.text.strip()
    ctx.user_data["scheduled_at"] = scheduled_at
    await _execute_posting(ctx, scheduled_at=scheduled_at)
    await update.message.reply_text(f"예약 완료: {scheduled_at}")
    return ConversationHandler.END

async def _execute_posting(ctx: ContextTypes.DEFAULT_TYPE, scheduled_at: str = None):
    from harness.state import save_posting_jobs
    topic = ctx.user_data["topic"]
    platforms = ctx.user_data["platforms"]
    contents = ctx.user_data["contents"]
    image_path = ctx.user_data.get("image_path")
    await save_posting_jobs(topic, platforms, contents, image_path, scheduled_at)

async def cancel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("작업을 취소했습니다.")
    return ConversationHandler.END
```

- [ ] **Step 2: telegram_bot.py 구현**

```python
# bot/telegram_bot.py
from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ConversationHandler, filters
)
from bot.handlers import (
    start, select_topic, select_platform, select_image_source,
    receive_image, handle_approval, handle_schedule_time, cancel,
    TOPIC, PLATFORM, IMAGE_SOURCE, AWAITING_UPLOAD, APPROVAL, SCHEDULE_TIME
)
import config

def build_app() -> Application:
    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("post", start)],
        states={
            TOPIC: [CallbackQueryHandler(select_topic, pattern="^topic:")],
            PLATFORM: [CallbackQueryHandler(select_platform, pattern="^platform:")],
            IMAGE_SOURCE: [CallbackQueryHandler(select_image_source, pattern="^image:")],
            AWAITING_UPLOAD: [MessageHandler(filters.PHOTO, receive_image)],
            APPROVAL: [CallbackQueryHandler(handle_approval, pattern="^approve:")],
            SCHEDULE_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_schedule_time)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv)
    app.add_handler(CommandHandler("start", start))
    return app
```

- [ ] **Step 3: main.py 구현**

```python
# main.py
import asyncio
from bot.telegram_bot import build_app
from storage.database import Database
from scheduler.scheduler import start_scheduler
import config

async def main():
    db = Database(config.DB_PATH)
    await db.init()

    scheduler = await start_scheduler(db)

    app = build_app()
    await app.initialize()
    await app.start()
    await app.updater.start_polling()

    print("마케팅 에이전트 실행 중... Ctrl+C로 종료")
    try:
        await asyncio.Event().wait()
    finally:
        scheduler.shutdown()
        await app.updater.stop()
        await app.stop()
        await db.close()

if __name__ == "__main__":
    asyncio.run(main())
```

- [ ] **Step 4: 봇 기동 확인**

```bash
python main.py
```
Expected: "마케팅 에이전트 실행 중..." 출력, Telegram에서 /post 입력 시 주제 선택 메뉴 표시

---

## Chunk 3: 콘텐츠 생성 엔진

### Task 10: content/templates/

**Files:**
- Create: `marketing-agent/content/templates/base.py`
- Create: `marketing-agent/content/templates/tistory.py`
- Create: `marketing-agent/content/templates/instagram.py`
- Create: `marketing-agent/content/templates/threads.py`
- Create: `marketing-agent/tests/test_templates.py`

- [ ] **Step 1: 테스트 먼저 작성**

```python
# tests/test_templates.py
from content.templates.base import get_prompt
from content.templates import tistory, instagram, threads

def test_get_prompt_returns_string():
    prompt = get_prompt("tistory", "증명사진")
    assert isinstance(prompt, str)
    assert len(prompt) > 50

def test_all_topics_covered():
    topics = ["증명사진", "프로필사진", "가족사진", "반려견증명사진", "취업사진"]
    for topic in topics:
        for platform in ["tistory", "instagram", "threads"]:
            prompt = get_prompt(platform, topic)
            assert topic in prompt or len(prompt) > 50

def test_tistory_prompt_mentions_seo():
    prompt = get_prompt("tistory", "증명사진")
    assert any(w in prompt for w in ["SEO", "키워드", "검색", "블로그"])

def test_instagram_prompt_mentions_hashtag():
    prompt = get_prompt("instagram", "증명사진")
    assert any(w in prompt for w in ["해시태그", "#", "캡션"])
```

- [ ] **Step 2: 테스트 실행 → 실패 확인**

```bash
pytest tests/test_templates.py -v
```

- [ ] **Step 3: base.py 구현**

```python
# content/templates/base.py
from content.templates import tistory, instagram, threads

_REGISTRY = {
    "tistory": tistory.PROMPTS,
    "instagram": instagram.PROMPTS,
    "threads": threads.PROMPTS,
}

def get_prompt(platform: str, topic: str) -> str:
    prompts = _REGISTRY.get(platform, {})
    return prompts.get(topic, prompts.get("default", ""))
```

- [ ] **Step 4: tistory.py 구현**

```python
# content/templates/tistory.py
_BASE = """당신은 사진관 마케팅 전문가입니다.
다음 주제로 티스토리 블로그 포스트를 작성하세요.

규칙:
- 800자 이상
- SEO 키워드 3개 이상 자연스럽게 포함
- HTML 태그 사용 가능 (h2, p, strong)
- 마지막에 방문 유도 CTA 포함
- 톤: 전문적이고 신뢰감 있게

주제: {topic}

SEO 키워드를 제목과 본문에 포함하고, 검색자의 의도를 충족하는 유용한 정보를 제공하세요.
"""

PROMPTS = {
    "증명사진": _BASE.format(topic="증명사진 잘 찍는 법, 증명사진 규격, 증명사진 촬영 팁"),
    "프로필사진": _BASE.format(topic="프로필사진 잘 찍는 법, SNS 프로필사진, 링크드인 프로필사진"),
    "가족사진": _BASE.format(topic="가족사진 촬영, 가족 기념사진, 가족사진 스튜디오"),
    "반려견증명사진": _BASE.format(topic="반려동물 증명사진, 강아지 여권사진, 반려견 사진관"),
    "취업사진": _BASE.format(topic="취업사진 잘 찍는 법, 이력서 사진, 취업 증명사진 규격"),
    "default": _BASE.format(topic="{topic}"),
}
```

- [ ] **Step 5: instagram.py 구현**

```python
# content/templates/instagram.py
_BASE = """당신은 감성적인 인스타그램 마케터입니다.
다음 주제로 인스타그램 캡션을 작성하세요.

규칙:
- 캡션 150자 이내
- 감성적이고 따뜻한 톤
- 이모지 2~3개 포함
- 해시태그 20개 (줄바꿈 후 별도로)
- 해시태그는 한국어+영어 혼합

주제: {topic}
"""

PROMPTS = {
    "증명사진": _BASE.format(topic="증명사진"),
    "프로필사진": _BASE.format(topic="프로필사진"),
    "가족사진": _BASE.format(topic="가족사진"),
    "반려견증명사진": _BASE.format(topic="반려견 증명사진"),
    "취업사진": _BASE.format(topic="취업사진"),
    "default": _BASE.format(topic="{topic}"),
}
```

- [ ] **Step 6: threads.py 구현**

```python
# content/templates/threads.py
_BASE = """당신은 친근한 쓰레드 콘텐츠 작성자입니다.
다음 주제로 Threads 포스트를 작성하세요.

규칙:
- 200자 이내
- 대화하듯 친근한 톤
- 마지막 문장은 독자에게 질문형으로 마무리
- 이모지 1~2개

주제: {topic}
"""

PROMPTS = {
    "증명사진": _BASE.format(topic="증명사진"),
    "프로필사진": _BASE.format(topic="프로필사진"),
    "가족사진": _BASE.format(topic="가족사진"),
    "반려견증명사진": _BASE.format(topic="반려견 증명사진"),
    "취업사진": _BASE.format(topic="취업사진"),
    "default": _BASE.format(topic="{topic}"),
}
```

- [ ] **Step 7: 테스트 통과 확인**

```bash
pytest tests/test_templates.py -v
```
Expected: 4 passed

---

### Task 11: content/generator.py

**Files:**
- Create: `marketing-agent/content/generator.py`
- Create: `marketing-agent/tests/test_generator.py`

- [ ] **Step 1: 테스트 작성 (모킹 사용)**

```python
# tests/test_generator.py
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from content.generator import generate_content, generate_all

@pytest.mark.asyncio
async def test_generate_content_returns_string():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="생성된 콘텐츠 내용입니다.")]

    with patch("content.generator.client") as mock_client:
        mock_client.messages.create = AsyncMock(return_value=mock_response)
        result = await generate_content("tistory", "증명사진")

    assert isinstance(result, str)
    assert len(result) > 0

@pytest.mark.asyncio
async def test_generate_all_returns_dict():
    mock_response = MagicMock()
    mock_response.content = [MagicMock(text="콘텐츠")]

    with patch("content.generator.client") as mock_client:
        mock_client.messages.create = AsyncMock(return_value=mock_response)
        result = await generate_all("증명사진", ["tistory", "instagram"])

    assert "tistory" in result
    assert "instagram" in result
```

- [ ] **Step 2: generator.py 구현**

```python
# content/generator.py
import anthropic
import asyncio
from content.templates.base import get_prompt
import config

client = anthropic.AsyncAnthropic(api_key=config.ANTHROPIC_API_KEY)

async def generate_content(platform: str, topic: str) -> str:
    """단일 플랫폼 콘텐츠 생성 — Sub-Agent 패턴: 격리된 단일 호출"""
    prompt = get_prompt(platform, topic)
    response = await client.messages.create(
        model="claude-sonnet-4-6",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )
    return response.content[0].text

async def generate_all(topic: str, platforms: list[str]) -> dict[str, str]:
    """모든 플랫폼 병렬 생성"""
    tasks = {p: generate_content(p, topic) for p in platforms}
    results = await asyncio.gather(*tasks.values(), return_exceptions=True)
    return {
        platform: result if not isinstance(result, Exception) else ""
        for platform, result in zip(tasks.keys(), results)
    }
```

- [ ] **Step 3: 테스트 통과 확인**

```bash
pytest tests/test_generator.py -v
```

---

### Task 12: content/image_handler.py

**Files:**
- Create: `marketing-agent/content/image_handler.py`

- [ ] **Step 1: image_handler.py 구현**

```python
# content/image_handler.py
import os
import random
import httpx
import google.generativeai as genai
import config

genai.configure(api_key=config.GOOGLE_AI_API_KEY)

SAMPLE_DIR = "samples"

async def get_image(topic: str, source: str, uploaded_path: str = None) -> str | None:
    if source == "upload" and uploaded_path:
        return uploaded_path
    if source == "ai":
        return await _generate_gemini_image(topic)
    return _pick_sample(topic)

async def _generate_gemini_image(topic: str) -> str | None:
    try:
        model = genai.ImageGenerationModel("imagen-3.0-generate-002")
        prompt = f"Professional photography studio photo for {topic}, Korean style, clean background, high quality"
        response = model.generate_images(prompt=prompt, number_of_images=1)
        if response.images:
            path = f"/tmp/gemini_{topic}.png"
            response.images[0].save(path)
            return path
    except Exception as e:
        print(f"Gemini 이미지 생성 실패: {e}")
    return _pick_sample(topic)  # 실패 시 샘플로 폴백

def _pick_sample(topic: str) -> str | None:
    topic_dir = os.path.join(SAMPLE_DIR, topic)
    if not os.path.exists(topic_dir):
        return None
    images = [
        os.path.join(topic_dir, f)
        for f in os.listdir(topic_dir)
        if f.lower().endswith((".jpg", ".jpeg", ".png"))
    ]
    return random.choice(images) if images else None
```

---

### Task 13: harness/guardrails.py

**Files:**
- Create: `marketing-agent/harness/guardrails.py`
- Create: `marketing-agent/tests/test_guardrails.py`

- [ ] **Step 1: 테스트 작성**

```python
# tests/test_guardrails.py
from harness.guardrails import build_preview, validate_content

def test_build_preview_contains_topic():
    contents = {"tistory": "블로그 내용", "instagram": "인스타 캡션"}
    preview = build_preview("증명사진", ["tistory", "instagram"], contents)
    assert "증명사진" in preview
    assert "tistory" in preview.lower() or "티스토리" in preview

def test_validate_content_passes_valid():
    assert validate_content("tistory", "A" * 800) is True

def test_validate_content_fails_short_tistory():
    assert validate_content("tistory", "짧은 내용") is False

def test_validate_content_passes_instagram():
    assert validate_content("instagram", "A" * 100) is True
```

- [ ] **Step 2: guardrails.py 구현**

```python
# harness/guardrails.py

MIN_LENGTH = {"tistory": 800, "instagram": 10, "threads": 10}

PLATFORM_LABELS = {
    "tistory": "📝 티스토리",
    "instagram": "📸 인스타그램",
    "threads": "🧵 쓰레드",
}

def validate_content(platform: str, content: str) -> bool:
    return len(content) >= MIN_LENGTH.get(platform, 10)

def build_preview(topic: str, platforms: list[str], contents: dict[str, str]) -> str:
    lines = [f"<b>주제: {topic}</b>\n미리보기를 확인하세요:\n"]
    for platform in platforms:
        label = PLATFORM_LABELS.get(platform, platform)
        content = contents.get(platform, "(생성 실패)")
        preview_text = content[:300] + "..." if len(content) > 300 else content
        lines.append(f"{label}\n{preview_text}\n")
    return "\n".join(lines)
```

- [ ] **Step 3: 테스트 통과 확인**

```bash
pytest tests/test_guardrails.py -v
```

- [ ] **Step 4: 커밋**

```bash
git add .
git commit -m "feat: Phase 2-3 - Telegram 봇, 콘텐츠 생성 엔진"
```

---

## Chunk 4: 플랫폼 포스팅 연동

### Task 14: harness/retry.py

**Files:**
- Create: `marketing-agent/harness/retry.py`
- Create: `marketing-agent/tests/test_retry.py`

- [ ] **Step 1: 테스트 작성**

```python
# tests/test_retry.py
import pytest
from unittest.mock import AsyncMock, call
from harness.retry import with_retry

@pytest.mark.asyncio
async def test_succeeds_on_first_try():
    func = AsyncMock(return_value="ok")
    result = await with_retry(func, max_attempts=3)
    assert result == "ok"
    assert func.call_count == 1

@pytest.mark.asyncio
async def test_retries_on_failure_then_succeeds():
    func = AsyncMock(side_effect=[Exception("err"), Exception("err"), "ok"])
    result = await with_retry(func, max_attempts=3, base_delay=0)
    assert result == "ok"
    assert func.call_count == 3

@pytest.mark.asyncio
async def test_raises_after_max_attempts():
    func = AsyncMock(side_effect=Exception("always fails"))
    with pytest.raises(Exception, match="always fails"):
        await with_retry(func, max_attempts=3, base_delay=0)
    assert func.call_count == 3
```

- [ ] **Step 2: retry.py 구현**

```python
# harness/retry.py
import asyncio
from typing import Callable
import config

async def with_retry(
    func: Callable,
    max_attempts: int = None,
    base_delay: float = 1.0,
    *args,
    **kwargs
):
    max_attempts = max_attempts or config.MAX_RETRY
    last_exc = None
    for attempt in range(max_attempts):
        try:
            return await func(*args, **kwargs)
        except Exception as e:
            last_exc = e
            if attempt < max_attempts - 1:
                await asyncio.sleep(base_delay * (2 ** attempt))
    raise last_exc
```

- [ ] **Step 3: 테스트 통과 확인**

```bash
pytest tests/test_retry.py -v
```

---

### Task 15: platforms/base.py + 각 플랫폼

**Files:**
- Create: `marketing-agent/platforms/base.py`
- Create: `marketing-agent/platforms/tistory.py`
- Create: `marketing-agent/platforms/instagram.py`
- Create: `marketing-agent/platforms/threads.py`
- Create: `marketing-agent/tests/test_platforms.py`

- [ ] **Step 1: 테스트 작성**

```python
# tests/test_platforms.py
import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from platforms.tistory import TistoryPlatform
from platforms.instagram import InstagramPlatform
from platforms.threads import ThreadsPlatform

@pytest.mark.asyncio
async def test_tistory_post_returns_url():
    platform = TistoryPlatform()
    mock_resp = MagicMock()
    mock_resp.json.return_value = {"tistory": {"item": {"url": "https://blog.example.com/1"}}}
    mock_resp.raise_for_status = MagicMock()

    with patch.object(platform.client, "post", AsyncMock(return_value=mock_resp)):
        url = await platform.post(content="내용", image_path=None)
    assert url.startswith("https://")

@pytest.mark.asyncio
async def test_instagram_post_returns_url():
    platform = InstagramPlatform()
    with patch.object(platform, "_create_media", AsyncMock(return_value="media_id")):
        with patch.object(platform, "_publish_media", AsyncMock(return_value="post_id")):
            url = await platform.post(content="캡션", image_path="/tmp/test.jpg")
    assert "instagram.com" in url

@pytest.mark.asyncio
async def test_threads_post_returns_url():
    platform = ThreadsPlatform()
    with patch.object(platform, "_create_container", AsyncMock(return_value="container_id")):
        with patch.object(platform, "_publish_container", AsyncMock(return_value="post_id")):
            url = await platform.post(content="내용", image_path=None)
    assert "threads.net" in url
```

- [ ] **Step 2: base.py 구현**

```python
# platforms/base.py
from abc import ABC, abstractmethod

class BasePlatform(ABC):
    @abstractmethod
    async def post(self, content: str, image_path: str | None) -> str:
        """포스팅 후 URL 반환"""
        ...

    @abstractmethod
    async def get_stats(self, post_url: str) -> dict:
        """조회수, 좋아요 반환"""
        ...
```

- [ ] **Step 3: tistory.py 구현**

```python
# platforms/tistory.py
import httpx
from platforms.base import BasePlatform
import config

class TistoryPlatform(BasePlatform):
    BASE_URL = "https://www.tistory.com/apis"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=30)
        self.token = config.TISTORY_ACCESS_TOKEN
        self.blog = config.TISTORY_BLOG_NAME

    async def post(self, content: str, image_path: str | None) -> str:
        # 이미지 첨부 시 먼저 업로드
        image_url = None
        if image_path:
            image_url = await self._upload_image(image_path)

        body = content
        if image_url:
            body = f'<img src="{image_url}"/>\n\n{content}'

        resp = await self.client.post(
            f"{self.BASE_URL}/post/write",
            params={
                "access_token": self.token,
                "output": "json",
                "blogName": self.blog,
                "title": content.split("\n")[0][:50],
                "content": body,
                "visibility": 3,  # 공개
            }
        )
        resp.raise_for_status()
        data = resp.json()
        return data["tistory"]["item"]["url"]

    async def _upload_image(self, image_path: str) -> str:
        with open(image_path, "rb") as f:
            resp = await self.client.post(
                f"{self.BASE_URL}/post/attach",
                params={"access_token": self.token, "blogName": self.blog, "output": "json"},
                files={"uploadedfile": f}
            )
        resp.raise_for_status()
        return resp.json()["tistory"]["url"]

    async def get_stats(self, post_url: str) -> dict:
        return {"views": 0, "likes": 0}  # Tistory API 통계 미지원
```

- [ ] **Step 4: instagram.py 구현**

```python
# platforms/instagram.py
import httpx
from platforms.base import BasePlatform
import config

class InstagramPlatform(BasePlatform):
    GRAPH_URL = "https://graph.facebook.com/v19.0"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=60)
        self.token = config.META_ACCESS_TOKEN
        self.ig_id = config.INSTAGRAM_BUSINESS_ID

    async def post(self, content: str, image_path: str | None) -> str:
        # Instagram은 이미지 필수 — 없으면 기본 이미지 URL 사용
        if not image_path:
            raise ValueError("Instagram 포스팅에는 이미지가 필요합니다.")

        # 이미지를 imgbb 등에 업로드하거나 URL이 필요
        # 여기서는 로컬 파일을 multipart로 전송하는 방식 사용
        media_id = await self._create_media(content, image_path)
        post_id = await self._publish_media(media_id)
        return f"https://www.instagram.com/p/{post_id}/"

    async def _create_media(self, caption: str, image_path: str) -> str:
        with open(image_path, "rb") as f:
            resp = await self.client.post(
                f"{self.GRAPH_URL}/{self.ig_id}/media",
                data={"caption": caption, "access_token": self.token},
                files={"image": f}
            )
        resp.raise_for_status()
        return resp.json()["id"]

    async def _publish_media(self, media_id: str) -> str:
        resp = await self.client.post(
            f"{self.GRAPH_URL}/{self.ig_id}/media_publish",
            data={"creation_id": media_id, "access_token": self.token}
        )
        resp.raise_for_status()
        return resp.json()["id"]

    async def get_stats(self, post_url: str) -> dict:
        post_id = post_url.rstrip("/").split("/")[-1]
        resp = await self.client.get(
            f"{self.GRAPH_URL}/{post_id}/insights",
            params={
                "metric": "impressions,likes_count",
                "access_token": self.token
            }
        )
        if resp.status_code != 200:
            return {"views": 0, "likes": 0}
        data = resp.json().get("data", [])
        stats = {item["name"]: item["values"][0]["value"] for item in data}
        return {"views": stats.get("impressions", 0), "likes": stats.get("likes_count", 0)}
```

- [ ] **Step 5: threads.py 구현**

```python
# platforms/threads.py
import httpx
from platforms.base import BasePlatform
import config

class ThreadsPlatform(BasePlatform):
    GRAPH_URL = "https://graph.threads.net/v1.0"

    def __init__(self):
        self.client = httpx.AsyncClient(timeout=60)
        self.token = config.META_ACCESS_TOKEN
        self.user_id = config.THREADS_USER_ID

    async def post(self, content: str, image_path: str | None) -> str:
        container_id = await self._create_container(content, image_path)
        post_id = await self._publish_container(container_id)
        return f"https://www.threads.net/@post/{post_id}"

    async def _create_container(self, text: str, image_path: str | None) -> str:
        data = {"text": text, "access_token": self.token}
        files = None
        if image_path:
            data["media_type"] = "IMAGE"
            with open(image_path, "rb") as f:
                files = {"image": f}
                resp = await self.client.post(
                    f"{self.GRAPH_URL}/{self.user_id}/threads",
                    data=data, files=files
                )
        else:
            resp = await self.client.post(
                f"{self.GRAPH_URL}/{self.user_id}/threads", data=data
            )
        resp.raise_for_status()
        return resp.json()["id"]

    async def _publish_container(self, container_id: str) -> str:
        resp = await self.client.post(
            f"{self.GRAPH_URL}/{self.user_id}/threads_publish",
            data={"creation_id": container_id, "access_token": self.token}
        )
        resp.raise_for_status()
        return resp.json()["id"]

    async def get_stats(self, post_url: str) -> dict:
        return {"views": 0, "likes": 0}
```

- [ ] **Step 6: 테스트 통과 확인**

```bash
pytest tests/test_platforms.py -v
```

---

### Task 16: harness/state.py

**Files:**
- Create: `marketing-agent/harness/state.py`

- [ ] **Step 1: state.py 구현**

```python
# harness/state.py
from storage.database import Database
from platforms.tistory import TistoryPlatform
from platforms.instagram import InstagramPlatform
from platforms.threads import ThreadsPlatform
from harness.retry import with_retry
from harness import hooks
import config

_db: Database = None
_PLATFORM_MAP = {
    "tistory": TistoryPlatform,
    "instagram": InstagramPlatform,
    "threads": ThreadsPlatform,
}

def setup(db: Database):
    global _db
    _db = db

async def save_posting_jobs(
    topic: str,
    platforms: list[str],
    contents: dict[str, str],
    image_path: str | None,
    scheduled_at: str | None = None
):
    status = "scheduled" if scheduled_at else "pending"
    for platform in platforms:
        content = contents.get(platform, "")
        await _db.save_post(
            topic=topic,
            platform=platform,
            content=content,
            status=status,
            image_path=image_path,
            scheduled_at=scheduled_at,
        )
    if not scheduled_at:
        await execute_pending(topic, platforms, contents, image_path)

async def execute_pending(
    topic: str,
    platforms: list[str],
    contents: dict[str, str],
    image_path: str | None
):
    for platform in platforms:
        content = contents.get(platform, "")
        platform_cls = _PLATFORM_MAP.get(platform)
        if not platform_cls:
            continue
        poster = platform_cls()
        try:
            url = await with_retry(poster.post, content=content, image_path=image_path)
            await hooks.emit(hooks.POST_SUCCESS, platform=platform, url=url)
        except Exception as e:
            await hooks.emit(hooks.POST_FAILED, platform=platform, reason=str(e))
```

- [ ] **Step 2: main.py에 state 초기화 추가**

`main.py`의 `main()` 함수 내 `db.init()` 직후에 추가:

```python
from harness import state, hooks
from bot import notifications

state.setup(db)

# 훅 등록
@hooks.on(hooks.POST_SUCCESS)
async def on_success(platform: str, url: str):
    await notifications.notify_success(platform, url)

@hooks.on(hooks.POST_FAILED)
async def on_failed(platform: str, reason: str):
    await notifications.notify_failed(platform, reason)
```

- [ ] **Step 3: 커밋**

```bash
git add .
git commit -m "feat: Phase 4 - 플랫폼 포스팅 연동 (Tistory, Instagram, Threads)"
```

---

## Chunk 5: 예약 포스팅 + 분석

### Task 17: scheduler/scheduler.py

**Files:**
- Create: `marketing-agent/scheduler/scheduler.py`
- Create: `marketing-agent/tests/test_scheduler.py`

- [ ] **Step 1: 테스트 작성**

```python
# tests/test_scheduler.py
import pytest
from unittest.mock import AsyncMock, MagicMock, patch
from scheduler.scheduler import start_scheduler

@pytest.mark.asyncio
async def test_scheduler_starts():
    mock_db = MagicMock()
    mock_db.get_pending_scheduled = AsyncMock(return_value=[])
    scheduler = await start_scheduler(mock_db)
    assert scheduler.running
    scheduler.shutdown()
```

- [ ] **Step 2: scheduler.py 구현**

```python
# scheduler/scheduler.py
from apscheduler.schedulers.asyncio import AsyncIOScheduler
from storage.database import Database
from harness import state

async def start_scheduler(db: Database) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()

    async def check_scheduled():
        pending = await db.get_pending_scheduled()
        for post in pending:
            platform_cls = state._PLATFORM_MAP.get(post["platform"])
            if not platform_cls:
                continue
            poster = platform_cls()
            try:
                from harness.retry import with_retry
                from harness import hooks
                url = await with_retry(
                    poster.post,
                    content=post["content"],
                    image_path=post["image_path"]
                )
                await db.update_post_status(post["id"], "posted", url=url)
                await hooks.emit(hooks.POST_SUCCESS, platform=post["platform"], url=url)
            except Exception as e:
                await db.update_post_status(post["id"], "failed")
                await hooks.emit(hooks.POST_FAILED, platform=post["platform"], reason=str(e))

    scheduler.add_job(check_scheduled, "interval", minutes=1)
    scheduler.start()
    return scheduler
```

- [ ] **Step 3: 테스트 통과 확인**

```bash
pytest tests/test_scheduler.py -v
```

---

### Task 18: analytics/tracker.py + analytics/reporter.py

**Files:**
- Create: `marketing-agent/analytics/tracker.py`
- Create: `marketing-agent/analytics/reporter.py`

- [ ] **Step 1: tracker.py 구현**

```python
# analytics/tracker.py
from storage.database import Database
from platforms.instagram import InstagramPlatform

async def collect_stats(db: Database):
    """포스팅된 게시물의 성과 수집"""
    posts = await db.get_recent_posts(limit=50)
    ig = InstagramPlatform()
    for post in posts:
        if post["status"] != "posted" or not post["url"]:
            continue
        try:
            if post["platform"] == "instagram":
                stats = await ig.get_stats(post["url"])
                await db.save_analytics(
                    post_id=post["id"],
                    views=stats.get("views", 0),
                    likes=stats.get("likes", 0)
                )
        except Exception:
            pass  # 통계 수집 실패는 조용히 넘김
```

- [ ] **Step 2: reporter.py 구현**

```python
# analytics/reporter.py
from storage.database import Database
from bot.notifications import send

async def send_weekly_report(db: Database):
    posts = await db.get_recent_posts(limit=50)
    total = len(posts)
    by_platform = {}
    for p in posts:
        by_platform.setdefault(p["platform"], 0)
        by_platform[p["platform"]] += 1

    lines = ["<b>주간 포스팅 리포트</b>\n"]
    lines.append(f"총 포스팅: {total}건\n")
    for platform, count in by_platform.items():
        lines.append(f"  • {platform}: {count}건")
    await send("\n".join(lines))
```

- [ ] **Step 3: 스케줄러에 주간 리포트 추가**

`scheduler/scheduler.py`의 `start_scheduler`에 추가:

```python
from analytics.tracker import collect_stats
from analytics.reporter import send_weekly_report

# 매시간 통계 수집
scheduler.add_job(
    lambda: collect_stats(db), "interval", hours=1
)
# 매주 월요일 오전 9시 리포트
scheduler.add_job(
    lambda: send_weekly_report(db),
    "cron", day_of_week="mon", hour=9
)
```

- [ ] **Step 4: /stats 명령어 추가 (handlers.py)**

```python
# bot/handlers.py 에 추가
async def stats(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    from storage.database import Database
    import config
    db = Database(config.DB_PATH)
    await db.init()
    posts = await db.get_recent_posts(limit=20)
    await db.close()

    by_platform = {}
    for p in posts:
        by_platform.setdefault(p["platform"], {"total": 0, "posted": 0})
        by_platform[p["platform"]]["total"] += 1
        if p["status"] == "posted":
            by_platform[p["platform"]]["posted"] += 1

    lines = ["<b>포스팅 현황 (최근 20건)</b>\n"]
    for platform, s in by_platform.items():
        lines.append(f"• {platform}: {s['posted']}/{s['total']}건 완료")
    await update.message.reply_text("\n".join(lines), parse_mode="HTML")
```

`telegram_bot.py`에 핸들러 등록:

```python
from bot.handlers import stats
app.add_handler(CommandHandler("stats", stats))
```

- [ ] **Step 5: 전체 테스트 실행**

```bash
pytest tests/ -v
```
Expected: 모든 테스트 통과

- [ ] **Step 6: 최종 커밋**

```bash
git add .
git commit -m "feat: Phase 5-6 완료 - 스케줄러, 분석, 주간 리포트"
```

---

## 실행 방법 (최종)

```bash
# 1. .env 파일 설정
cp .env.example .env
# .env 파일에 실제 API 키 입력

# 2. 패키지 설치
pip install -r requirements.txt

# 3. 실행
python main.py
```

## Telegram 명령어 목록

| 명령어 | 기능 |
|--------|------|
| `/post` | 포스팅 시작 (주제→플랫폼→이미지→승인) |
| `/stats` | 포스팅 현황 조회 |
| `/cancel` | 진행 중 작업 취소 |
