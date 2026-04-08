from harness.guardrails import build_preview, validate_content


def test_build_preview_contains_topic():
    contents = {"tistory": "블로그 내용", "instagram": "인스타 캡션"}
    preview = build_preview("증명사진", ["tistory", "instagram"], contents)
    assert "증명사진" in preview
    assert "티스토리" in preview


def test_validate_content_passes_valid():
    assert validate_content("tistory", "A" * 800) is True


def test_validate_content_fails_short_tistory():
    assert validate_content("tistory", "짧은 내용") is False


def test_validate_content_passes_instagram():
    assert validate_content("instagram", "A" * 100) is True
