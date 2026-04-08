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
