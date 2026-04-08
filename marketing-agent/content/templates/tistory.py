_BASE = """당신은 사진관 마케팅 전문가입니다.
다음 주제로 티스토리 블로그 포스트를 작성하세요.

규칙:
- 800자 이상
- SEO 키워드 3개 이상 자연스럽게 포함
- HTML 태그 사용 가능 (h2, p, strong)
- 마지막에 방문 유도 CTA 포함
- 톤: 전문적이고 신뢰감 있게

주제 및 핵심 키워드: {keywords}

SEO 키워드를 제목과 본문에 포함하고, 검색자의 의도를 충족하는 유용한 정보를 제공하세요.
"""

PROMPTS = {
    "증명사진": _BASE.format(keywords="증명사진 잘 찍는 법, 증명사진 규격, 증명사진 촬영 팁"),
    "프로필사진": _BASE.format(keywords="프로필사진 잘 찍는 법, SNS 프로필사진, 링크드인 프로필사진"),
    "가족사진": _BASE.format(keywords="가족사진 촬영, 가족 기념사진, 가족사진 스튜디오"),
    "반려견증명사진": _BASE.format(keywords="반려동물 증명사진, 강아지 여권사진, 반려견 사진관"),
    "취업사진": _BASE.format(keywords="취업사진 잘 찍는 법, 이력서 사진, 취업 증명사진 규격"),
    "default": _BASE.format(keywords="{topic}"),
}
