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

    from storage.database import Database
    db = Database(config.DB_PATH)
    await db.init()
    contents = await generate_all(topic, platforms, db=db)
    await db.close()
    image_path = await get_image(topic, image_source, uploaded)
    ctx.user_data["contents"] = contents
    ctx.user_data["image_path"] = image_path

    preview = build_preview(topic, platforms, contents)
    chat_id = update.effective_chat.id
    bot = ctx.bot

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
        await _save_approved_examples(ctx)
        await _execute_posting(ctx)
        return ConversationHandler.END

    if action == "edit":
        await query.edit_message_caption(
            "수정할 내용을 입력해주세요 (예: '티스토리 제목 바꿔줘'):"
        )
        return APPROVAL

    return APPROVAL


async def handle_schedule_time(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    scheduled_at = update.message.text.strip()
    ctx.user_data["scheduled_at"] = scheduled_at
    await _execute_posting(ctx, scheduled_at=scheduled_at)
    await update.message.reply_text(f"예약 완료: {scheduled_at}")
    return ConversationHandler.END


async def _save_approved_examples(ctx: ContextTypes.DEFAULT_TYPE):
    """승인된 콘텐츠를 RAG 학습 DB에 저장"""
    from storage.database import Database
    topic = ctx.user_data["topic"]
    platforms = ctx.user_data["platforms"]
    contents = ctx.user_data["contents"]
    db = Database(config.DB_PATH)
    await db.init()
    for platform in platforms:
        content = contents.get(platform, "")
        if content:
            await db.save_approved_example(topic, platform, content)
    await db.close()


async def _execute_posting(ctx: ContextTypes.DEFAULT_TYPE, scheduled_at: str = None):
    from harness.state import save_posting_jobs
    topic = ctx.user_data["topic"]
    platforms = ctx.user_data["platforms"]
    contents = ctx.user_data["contents"]
    image_path = ctx.user_data.get("image_path")
    await save_posting_jobs(topic, platforms, contents, image_path, scheduled_at)


async def stats(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    from storage.database import Database
    db = Database(config.DB_PATH)
    await db.init()
    posts = await db.get_recent_posts(limit=20)
    await db.close()

    by_platform: dict = {}
    for p in posts:
        by_platform.setdefault(p["platform"], {"total": 0, "posted": 0})
        by_platform[p["platform"]]["total"] += 1
        if p["status"] == "posted":
            by_platform[p["platform"]]["posted"] += 1

    if not by_platform:
        await update.message.reply_text("아직 포스팅 기록이 없습니다.")
        return

    lines = ["<b>포스팅 현황 (최근 20건)</b>\n"]
    for platform, s in by_platform.items():
        lines.append(f"• {platform}: {s['posted']}/{s['total']}건 완료")
    await update.message.reply_text("\n".join(lines), parse_mode="HTML")


async def cancel(update: Update, ctx: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text("작업을 취소했습니다.")
    return ConversationHandler.END
