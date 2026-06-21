from pyrogram import filters
from pyrogram.types import CallbackQuery, Message
from sqlalchemy import select

from src.config import settings
from src.database.connections import AsyncBotSession
from src.database.models import User


def is_admin(_, __, message: Message | CallbackQuery):
    user = message.from_user
    return bool(user and user.id == settings.OWNER_ID)


admin_filter = filters.create(is_admin)


def is_maintenance(_, __, message: Message | CallbackQuery):
    return settings.BOT_STATE["maintenance"]


maintenance_filter = filters.create(is_maintenance)


async def is_banned(_, __, message: Message | CallbackQuery):
    user = message.from_user
    async with AsyncBotSession() as session:
        async with session.begin():
            stmt = select(User.is_banned).where(User.user_id == user.id)
            res = await session.execute(stmt)
            user_status = res.scalar_one_or_none()

    return bool(user_status)


banned_filter = filters.create(is_banned)
