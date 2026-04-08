from storage.database import Database
from platforms.tistory import TistoryPlatform
from platforms.instagram import InstagramPlatform
from platforms.threads import ThreadsPlatform
from harness.retry import with_retry
from harness import hooks

_db: Database = None
_PLATFORM_MAP = {
    "tistory": TistoryPlatform,
    "instagram": InstagramPlatform,
    "threads": ThreadsPlatform,
}


def setup(db: Database):
    global _db
    _db = db


async def save_posting_jobs(
    topic: str,
    platforms: list[str],
    contents: dict[str, str],
    image_path: str | None,
    scheduled_at: str | None = None
):
    status = "scheduled" if scheduled_at else "pending"
    for platform in platforms:
        content = contents.get(platform, "")
        await _db.save_post(
            topic=topic,
            platform=platform,
            content=content,
            status=status,
            image_path=image_path,
            scheduled_at=scheduled_at,
        )
    if not scheduled_at:
        await execute_pending(topic, platforms, contents, image_path)


async def execute_pending(
    topic: str,
    platforms: list[str],
    contents: dict[str, str],
    image_path: str | None
):
    for platform in platforms:
        content = contents.get(platform, "")
        platform_cls = _PLATFORM_MAP.get(platform)
        if not platform_cls:
            continue
        poster = platform_cls()
        try:
            url = await with_retry(poster.post, content=content, image_path=image_path)
            await hooks.emit(hooks.POST_SUCCESS, platform=platform, url=url)
        except Exception as e:
            await hooks.emit(hooks.POST_FAILED, platform=platform, reason=str(e))
