import asyncio

from pyrogram import Client, idle

from src.config import logger, settings
from src.database.connections import bot_engine
import src.database.models as models
from src.database.models import User, Chat, KhatmaSession, CachedAudio

app = Client(
    name="QuraanBot",
    api_id=settings.API_ID,
    api_hash=settings.API_HASH,
    bot_token=settings.BOT_TOKEN,
    plugins=dict(root="src/plugins"),
)


async def init_bot_database():
    async with bot_engine.begin() as conn:
        await conn.run_sync(
            lambda sync_conn: models.Base.metadata.create_all(
                sync_conn,
                tables=[
                    models.Base.metadata.tables["users"],
                    models.Base.metadata.tables["chats"],
                    models.Base.metadata.tables["khatma_sessions"],
                    models.Base.metadata.tables["cached_audio"],
                ],
            )
        )


async def main() -> None:
    logger.info("⏳ جاري تهيئة قاعدة بيانات البوت وإنشاء الجداول الحيوية...")
    await init_bot_database()
    logger.info("✅ تم التأكد من جاهزية قاعدة البيانات.")

    logger.info("🚀 جاري تشغيل بوت القرآن الكريم...")
    await app.start()

    logger.info(f"✨ البوت شغال بنجاح الآن! اضغط Ctrl+C للإيقاف.")
    await app.send_message(
        chat_id=settings.OWNER_ID,
        text="✅ بوت القرآن الكريم شغال الآن! جاهز لخدمة المستخدمين.",
    )
    await idle()

    logger.info("🛑 جاري إيقاف الخدمات وإغلاق البوت بأمان...")
    await app.stop()


if __name__ == "__main__":
    loop = asyncio.get_event_loop()
    loop.run_until_complete(main())
