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
