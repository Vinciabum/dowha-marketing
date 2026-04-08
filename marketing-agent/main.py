import asyncio
from bot.telegram_bot import build_app
from storage.database import Database
from scheduler.scheduler import start_scheduler
from harness import state, hooks
from bot import notifications
import config


async def main():
    config.validate_required()
    db = Database(config.DB_PATH)
    await db.init()

    state.setup(db)

    # 훅 등록 (Feedback Sensors)
    @hooks.on(hooks.POST_SUCCESS)
    async def on_success(platform: str, url: str):
        await notifications.notify_success(platform, url)

    @hooks.on(hooks.POST_FAILED)
    async def on_failed(platform: str, reason: str):
        await notifications.notify_failed(platform, reason)

    scheduler = await start_scheduler(db)

    app = build_app()
    await app.initialize()
    await app.start()
    await app.updater.start_polling()

    print("마케팅 에이전트 실행 중... Ctrl+C로 종료")
    print(f"Telegram 명령어: /post, /stats, /cancel")

    try:
        await asyncio.Event().wait()
    finally:
        scheduler.shutdown()
        await app.updater.stop()
        await app.stop()
        await db.close()


if __name__ == "__main__":
    asyncio.run(main())
