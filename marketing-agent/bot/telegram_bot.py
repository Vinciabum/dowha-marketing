from telegram.ext import (
    Application, CommandHandler, CallbackQueryHandler,
    MessageHandler, ConversationHandler, filters
)
from bot.handlers import (
    start, select_topic, select_platform, select_image_source,
    receive_image, handle_approval, handle_schedule_time, cancel, stats,
    TOPIC, PLATFORM, IMAGE_SOURCE, AWAITING_UPLOAD, APPROVAL, SCHEDULE_TIME
)
import config


def build_app() -> Application:
    app = Application.builder().token(config.TELEGRAM_BOT_TOKEN).build()

    conv = ConversationHandler(
        entry_points=[CommandHandler("post", start)],
        states={
            TOPIC: [CallbackQueryHandler(select_topic, pattern="^topic:")],
            PLATFORM: [CallbackQueryHandler(select_platform, pattern="^platform:")],
            IMAGE_SOURCE: [CallbackQueryHandler(select_image_source, pattern="^image:")],
            AWAITING_UPLOAD: [MessageHandler(filters.PHOTO, receive_image)],
            APPROVAL: [CallbackQueryHandler(handle_approval, pattern="^approve:")],
            SCHEDULE_TIME: [MessageHandler(filters.TEXT & ~filters.COMMAND, handle_schedule_time)],
        },
        fallbacks=[CommandHandler("cancel", cancel)],
    )
    app.add_handler(conv)
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CommandHandler("stats", stats))
    return app
