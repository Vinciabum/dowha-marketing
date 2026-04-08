from apscheduler.schedulers.asyncio import AsyncIOScheduler
from storage.database import Database


async def start_scheduler(db: Database) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler()

    async def check_scheduled():
        from harness import state, hooks
        from harness.retry import with_retry

        pending = await db.get_pending_scheduled()
        for post in pending:
            platform_cls = state._PLATFORM_MAP.get(post["platform"])
            if not platform_cls:
                continue
            poster = platform_cls()
            try:
                url = await with_retry(
                    poster.post,
                    content=post["content"],
                    image_path=post["image_path"]
                )
                await db.update_post_status(post["id"], "posted", url=url)
                await hooks.emit(hooks.POST_SUCCESS, platform=post["platform"], url=url)
            except Exception as e:
                await db.update_post_status(post["id"], "failed")
                await hooks.emit(hooks.POST_FAILED, platform=post["platform"], reason=str(e))

    async def collect_and_report():
        from analytics.tracker import collect_stats
        await collect_stats(db)

    async def weekly_report():
        from analytics.reporter import send_weekly_report
        await send_weekly_report(db)

    scheduler.add_job(check_scheduled, "interval", minutes=1)
    scheduler.add_job(collect_and_report, "interval", hours=1)
    scheduler.add_job(weekly_report, "cron", day_of_week="mon", hour=9)
    scheduler.start()
    return scheduler
