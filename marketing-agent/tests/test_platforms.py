import pytest
from unittest.mock import AsyncMock, patch, MagicMock
from platforms.tistory import TistoryPlatform
from platforms.instagram import InstagramPlatform
from platforms.threads import ThreadsPlatform


@pytest.mark.asyncio
async def test_tistory_post_returns_url():
    platform = TistoryPlatform()
    mock_resp = MagicMock()
    mock_resp.json.return_value = {
        "tistory": {"item": {"url": "https://blog.example.com/1"}}
    }
    mock_resp.raise_for_status = MagicMock()

    with patch.object(platform.client, "post", AsyncMock(return_value=mock_resp)):
        url = await platform.post(content="내용\n본문", image_path=None)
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


@pytest.mark.asyncio
async def test_instagram_raises_without_image():
    platform = InstagramPlatform()
    with pytest.raises(ValueError, match="이미지"):
        await platform.post(content="캡션", image_path=None)
