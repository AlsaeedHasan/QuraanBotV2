from typing import Union

from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, Message, InlineKeyboardButton, InlineKeyboardMarkup
from sqlalchemy import select

from src.config import settings
from src.database.connections import AsyncBotSession
from src.database.models import User
from src.helpers.markups import get_share_markup, get_start_markup


@Client.on_message(filters.command("start") & filters.private)
@Client.on_callback_query(filters.regex(r"^(home)$"))
async def start(client: Client, message: Union[Message, CallbackQuery]):
    user_id = message.from_user.id
    username = message.from_user.username
    first_name = message.from_user.first_name
    bot = await client.get_me()

    is_new_user = False

    async with AsyncBotSession() as session:
        async with session.begin():
            stmt = select(User).where(User.user_id == user_id)
            res = await session.execute(stmt)
            user = res.scalar_one_or_none()

            if not user:
                is_new_user = True
                new_user = User(
                    user_id=user_id, username=username, first_name=first_name
                )
                session.add(new_user)

    if is_new_user:
        await client.send_message(
            settings.OWNER_ID,
            f"- دخل شخص جديد إلى البوت 🤍.\n\n"
            f"- الأيدي : `{user_id}`\n"
            f"- اليوزر : @{username if username else 'لا يوجد'}\n"
            f"- الاسم : {first_name}\n\n"
            f"- احمد ربك فقد زاد أجرك 🤍",
        )

    caption = (
        f"- مرحباً بك عزيزي [{first_name}](tg://user?id={user_id}) في بوت القرآن الكريم.\n\n"
        "- يمكنك البحث عن آيات القرآن الكريم عن طريق أي كلمة ترسلها.\n\n"
        "- يمكنك أيضاً تصفح القرآن الكريم مكتوباً أو مصوراً أو الاستماع إليه.\n\n"
        "- لا تنسَ مشاركة البوت مع أصدقائك ليعم الثواب."
    )

    markup = get_start_markup(bot.username)

    if isinstance(message, Message):
        await message.reply(
            caption, reply_markup=markup, reply_to_message_id=message.id
        )
    else:
        await message.message.edit_text(caption, reply_markup=markup)


@Client.on_callback_query(filters.regex(r"^(about)$"))
async def about_bot(client: Client, callback: CallbackQuery):
    about_text = (
        "🤍 **عن بوت القرآن الكريم** 🤍\n\n"
        "تم بناء وتطوير هذا البوت ليكون صدقة جارية، ويهدف لتسهيل تصفح القرآن الكريم، "
        "والبحث في آياته بدقة عالية، والاستماع لتلاوات بمختلف الأصوات.\n\n"
        "🛠️ **هندسة وتطوير:** تم بناء البوت بأحدث التقنيات لضمان السرعة الفائقة والاستقرار.\n\n"
        "نسألكم الدعاء بظهر الغيب."
    )
    
    markup = InlineKeyboardMarkup([
        [InlineKeyboardButton("🔙 رجوع", callback_data="home")]
    ])
    
    await callback.message.edit_text(about_text, reply_markup=markup)

@Client.on_callback_query(filters.regex(r"^(share_menu)$"))
async def share_menu(client: Client, callback: CallbackQuery):
    bot = await client.get_me()
    markup = get_share_markup(bot.username)
    await callback.message.edit_reply_markup(reply_markup=markup)
