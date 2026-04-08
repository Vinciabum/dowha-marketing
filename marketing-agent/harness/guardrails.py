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
