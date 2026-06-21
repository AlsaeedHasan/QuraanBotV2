import logging
from typing import Union

from pyrogram import Client, filters
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    InputMediaPhoto,
    Message,
)
from sqlalchemy import delete, select, update
from sqlalchemy.dialects.postgresql import insert

from src.database.connections import AsyncBotSession
from src.database.models import Chat, KhatmaSession, User
from src.helpers.strings import khatma_do3a
from src.helpers.utils import get_page_img, time_func

logger = logging.getLogger(__name__)


def khatma_page_markup(page: int, user_id: int) -> InlineKeyboardMarkup:
    markup = [
        [
            InlineKeyboardButton(
                "￩",
                f"khatma_page edit {(page + 1) if (page + 1) < 605 else 1} {user_id}",
            ),
            InlineKeyboardButton(
                "￫",
                f"khatma_page edit {(page - 1) if (page - 1) > 0 else 604} {user_id}",
            ),
        ],
        [InlineKeyboardButton("- غلق الصفحة -", f"del_khatma {user_id}")],
    ]
    if page >= 604:
        markup.insert(
            1, [InlineKeyboardButton("- 🤍 إنهاء الختمة 🤍 -", f"end_khatma {user_id}")]
        )
    return InlineKeyboardMarkup(markup)


@Client.on_callback_query(filters.regex(r"^(khatma)$"))
@Client.on_message(filters.command(["ختمه", "ختمة", "الختمه", "الختمة"], ""))
async def khatma(client: Client, update_obj: Union[CallbackQuery, Message]):
    user_id = update_obj.from_user.id
    msg = "مرحباً بك عزيزي في قسم الختمة! 📖"
    reply_markup = InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("- بدأ ختمة جديدة -", f"start_khatma {user_id}"),
                InlineKeyboardButton(
                    "- استئناف الختمة -", f"continue_khatma {user_id}"
                ),
            ],
        ]
    )

    if isinstance(update_obj, Message):
        await update_obj.reply(msg, reply_markup=reply_markup, quote=True)
    else:
        reply_markup.inline_keyboard.append(
            [InlineKeyboardButton("- الرئيسية -", "home")]
        )
        await update_obj.edit_message_text(msg, reply_markup=reply_markup)


@Client.on_callback_query(filters.regex(r"^(start_khatma)"))
async def start_khatma(client: Client, callback: CallbackQuery):
    user_id = callback.from_user.id
    data_user_id = callback.data.split()[1]

    if data_user_id != str(user_id):
        await callback.answer("الزرّ ليس لك! ⚠️", show_alert=True)
        return

    chat_id = callback.message.chat.id
    chat_type = str(callback.message.chat.type).split(".")[-1].lower()

    async with AsyncBotSession() as session:
        async with session.begin():
            user_stmt = (
                insert(User)
                .values(
                    user_id=user_id,
                    username=callback.from_user.username,
                    first_name=callback.from_user.first_name,
                )
                .on_conflict_do_update(
                    index_elements=["user_id"],
                    set_=dict(
                        username=callback.from_user.username,
                        first_name=callback.from_user.first_name,
                    ),
                )
            )
            await session.execute(user_stmt)

            chat_stmt = (
                insert(Chat)
                .values(chat_id=chat_id, chat_type=chat_type)
                .on_conflict_do_nothing()
            )
            await session.execute(chat_stmt)

            khatma_stmt = (
                insert(KhatmaSession)
                .values(
                    user_id=user_id,
                    chat_id=chat_id,
                    current_page=1,
                    is_completed=False,
                )
                .on_conflict_do_update(
                    constraint="khatma_sessions_user_id_chat_id_key",
                    set_=dict(current_page=1, is_completed=False),
                )
            )
            await session.execute(
                delete(KhatmaSession).where(
                    KhatmaSession.user_id == user_id, KhatmaSession.chat_id == chat_id
                )
            )
            new_session = KhatmaSession(
                user_id=user_id, chat_id=chat_id, current_page=1
            )
            session.add(new_session)

    started_at_str = time_func().strftime("%d-%m-%Y, %H:%M")
    await callback.message.delete()
    await callback.message.reply_photo(
        get_page_img(1),
        caption=(
            f"حسناً عزيزي {callback.from_user.mention()} لقد قمت ببدأ ختمة جديدة! ✨\n"
            f"بدأت في: \n`{started_at_str}`\n"
            f"وفقك الله لإتمامها ونيل الأجر.. 🤍"
        ),
        reply_markup=khatma_page_markup(1, user_id),
    )


@Client.on_callback_query(filters.regex(r"^(khatma_page)"))
async def khatma_page(client: Client, callback: CallbackQuery):
    user_id = callback.from_user.id
    data = callback.data.split()
    data_user_id = data[-1]

    if data_user_id != str(user_id):
        await callback.answer("الرّز ليس لك يا غالي! ⚠️", show_alert=True)
        return

    page = int(data[2])
    chat_id = callback.message.chat.id

    async with AsyncBotSession() as session:
        async with session.begin():
            stmt = (
                update(KhatmaSession)
                .where(
                    KhatmaSession.user_id == user_id, KhatmaSession.chat_id == chat_id
                )
                .values(current_page=page)
            )
            await session.execute(stmt)

    url = get_page_img(page)
    caption = f"وفقك الله لإكمال ختمتك.. 🤍\nالصفحة الحالية: {page}"

    if data[1] == "edit":
        try:
            await callback.edit_message_media(
                InputMediaPhoto(url, caption=caption),
                reply_markup=khatma_page_markup(page, user_id),
            )
        except Exception as e:
            logger.error(f"Error editing media: {e}")
    else:
        await callback.message.reply_photo(
            url,
            caption=caption,
            reply_markup=khatma_page_markup(page, user_id),
            reply_to_message_id=callback.message.id,
        )


@Client.on_callback_query(filters.regex(r"^(continue_khatma)"))
async def continue_khatma(client: Client, callback: CallbackQuery):
    user_id = callback.from_user.id
    data_user_id = callback.data.split()[1]

    if data_user_id != str(user_id):
        await callback.answer("الزرّ ليس لك! ⚠️", show_alert=True)
        return

    chat_id = callback.message.chat.id

    async with AsyncBotSession() as session:
        stmt = select(KhatmaSession.current_page).where(
            KhatmaSession.user_id == user_id, KhatmaSession.chat_id == chat_id
        )
        result = await session.execute(stmt)
        page = result.scalar_one_or_none()

    if page:
        await callback.message.delete()
        url = get_page_img(page)
        caption = f"مرحباً بعودتك! وفقك الله لإكمال ختمتك.. 🤍\nوصلت إلى الصفحة: {page}"
        await callback.message.reply_photo(
            url,
            caption=caption,
            reply_markup=khatma_page_markup(page, user_id),
        )
    else:
        await callback.answer(
            "لم تقم ببدأ ختمة من قبل في هذه المحادثة! 📖", show_alert=True
        )


@Client.on_callback_query(filters.regex(r"^(end_khatma)"))
async def end_khatma(client: Client, callback: CallbackQuery):
    user_id = callback.from_user.id
    data_user_id = callback.data.split()[1]

    if data_user_id != str(user_id):
        await callback.answer("الزرّ ليس لك! ⚠️", show_alert=True)
        return

    chat_id = callback.message.chat.id

    async with AsyncBotSession() as session:
        async with session.begin():
            stmt = delete(KhatmaSession).where(
                KhatmaSession.user_id == user_id, KhatmaSession.chat_id == chat_id
            )
            await session.execute(stmt)

    await callback.message.delete()

    await callback.message.reply(
        khatma_do3a[0].replace("mention", callback.from_user.mention())
    )
    await callback.message.reply(
        khatma_do3a[1],
        reply_markup=InlineKeyboardMarkup(
            [[InlineKeyboardButton("- بدأ ختمة جديدة -", f"start_khatma {user_id}")]]
        ),
    )


@Client.on_callback_query(filters.regex(r"^(del_khatma)"))
async def delete_khatma_msg(client: Client, callback: CallbackQuery):
    data = callback.data.split()
    user_id = callback.from_user.id
    if len(data) >= 2 and str(user_id) != data[1]:
        await callback.answer("الزر ليس لك! ⚠️")
        return
    await callback.answer("تم غلق صفحة الختمة")
    await callback.message.delete()
