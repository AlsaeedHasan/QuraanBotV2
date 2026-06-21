import logging

from pyrogram import Client, filters
from pyrogram.types import (
    CallbackQuery,
    InputMediaPhoto,
)
from sqlalchemy import select

from src.database.connections import AsyncQuranSession
from src.database.models import Ayah, QuranPage
from src.helpers.utils import get_page_img

logger = logging.getLogger(__name__)

from src.helpers.markups import page_markup, suras_keyboard1, suras_keyboard2


@Client.on_callback_query(filters.regex(r"^(suras)"))
async def get_suras_page(client: Client, callback: CallbackQuery) -> None:
    data = callback.data.split()
    if data[1] == "1":
        text = "- اختر السورة التي تريد تصفحها من الفهرس الموحد التالي:"
        await callback.message.edit_text(text, reply_markup=suras_keyboard1)
    else:
        await callback.message.edit_reply_markup(reply_markup=suras_keyboard2)


@Client.on_callback_query(filters.regex(r"^(mushaf_page)"))
async def display_mushaf_page(client: Client, callback: CallbackQuery) -> None:
    data = callback.data.split()
    action = data[1]
    page = int(data[2])

    url = get_page_img(page)

    async with AsyncQuranSession() as session:
        stmt = select(Ayah.sura_name_ar, Ayah.jozz).where(Ayah.page == page).limit(1)
        res = await session.execute(stmt)
        ayah_info = res.fetchone()

    sura_name = ayah_info[0] if ayah_info else "غير معروف"
    jozz_no = ayah_info[1] if ayah_info else 1

    caption = f"📖 سورة {sura_name} | الجزء {jozz_no}\n📄 الصفحة: {page}"

    if action == "edit":
        try:
            await callback.edit_message_media(
                InputMediaPhoto(url, caption=caption), reply_markup=page_markup(page)
            )
        except Exception as e:
            pass
    else:
        await callback.message.reply_photo(
            url, caption=caption, reply_markup=page_markup(page)
        )


@Client.on_callback_query(filters.regex(r"^(written_page)"))
async def send_written_page(client: Client, callback: CallbackQuery) -> None:
    page_num = int(callback.data.split()[1])
    await callback.answer("⏳ جاري جلب نص الصفحة...")
        
    async with AsyncQuranSession() as session:
        aya_stmt = select(Ayah.sura_name_ar, Ayah.jozz).where(Ayah.page == page_num).limit(1)
        page_stmt = select(QuranPage.original_text).where(QuranPage.page_number == page_num)
        page_res = await session.execute(page_stmt)
        page_text = page_res.scalar_one_or_none()
        aya_res = await session.execute(aya_stmt)
        ayah_info = aya_res.fetchone()

    if not page_text:
        await callback.answer("⚠️ عذراً، لم نجد نصاً لهذه الصفحة.", show_alert=True)
        return
    
    sura_name = ayah_info[0] if ayah_info else "غير معروف"
    jozz_no = ayah_info[1] if ayah_info else 1

    caption = f"📖 سورة {sura_name} | الجزء {jozz_no}\n📄 الصفحة: {page_num}"

    await callback.message.reply(
        caption + f"\n\n{page_text}\n\n- @{client.me.username}",
        quote=True,
    )


@Client.on_callback_query(filters.regex(r"^(del_msg)"))
async def delete_msg(client: Client, callback: CallbackQuery) -> None:
    await callback.answer("تم الحذف")
    await callback.message.delete()
