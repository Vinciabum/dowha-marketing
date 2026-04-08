from storage.database import Database


async def collect_stats(db: Database):
    """포스팅된 게시물의 성과 수집"""
    from platforms.instagram import InstagramPlatform
    posts = await db.get_recent_posts(limit=50)
    ig = InstagramPlatform()
    for post in posts:
        if post["status"] != "posted" or not post["url"]:
            continue
        try:
            if post["platform"] == "instagram":
                stats = await ig.get_stats(post["url"])
                views = stats.get("views", 0)
                likes = stats.get("likes", 0)
                await db.save_analytics(post_id=post["id"], views=views, likes=likes)
                # 3단계: 성과가 좋으면 해당 주제 예시 점수 올림
                if likes >= 10 or views >= 100:
                    await db.update_example_score(post["platform"], post["topic"], delta=1)
        except Exception:
            pass  # 통계 수집 실패는 조용히 넘김 (Feedback Sensor 원칙: 성공 침묵)
