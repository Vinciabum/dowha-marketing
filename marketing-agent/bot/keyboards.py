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
