from storage.database import Database
from bot.notifications import send


async def send_weekly_report(db: Database):
    posts = await db.get_recent_posts(limit=50)
    total = len(posts)
    by_platform: dict = {}
    for p in posts:
        by_platform.setdefault(p["platform"], 0)
        by_platform[p["platform"]] += 1

    lines = ["<b>주간 포스팅 리포트</b>\n"]
    lines.append(f"총 포스팅: {total}건\n")
    for platform, count in by_platform.items():
        lines.append(f"  • {platform}: {count}건")
    await send("\n".join(lines))
