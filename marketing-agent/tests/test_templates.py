from content.templates.base import get_prompt


def test_get_prompt_returns_string():
    prompt = get_prompt("tistory", "증명사진")
    assert isinstance(prompt, str)
    assert len(prompt) > 50


def test_all_topics_covered():
    topics = ["증명사진", "프로필사진", "가족사진", "반려견증명사진", "취업사진"]
    for topic in topics:
        for platform in ["tistory", "instagram", "threads"]:
            prompt = get_prompt(platform, topic)
            assert len(prompt) > 50


def test_tistory_prompt_mentions_seo():
    prompt = get_prompt("tistory", "증명사진")
    assert any(w in prompt for w in ["SEO", "키워드", "검색", "블로그"])


def test_instagram_prompt_mentions_hashtag():
    prompt = get_prompt("instagram", "증명사진")
    assert any(w in prompt for w in ["해시태그", "#", "캡션"])
