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
