import logging
import os

from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InlineKeyboardButton, InlineKeyboardMarkup

from src.database.queries import get_ayah_by_id
from src.helpers.markups import aya_options_markup, page_markup
from src.helpers.utils import (
    generate_random_string,
    get_ar_muyassar_tafsir,
    get_page_img,
    write_in_png,
)

logger = logging.getLogger(__name__)


@Client.on_callback_query(filters.regex(r"^(aya_nav|aya_options)"))
async def navigate_ayahs(client: Client, callback: CallbackQuery):
    ayah_id = int(callback.data.split()[1])
    ayah = await get_ayah_by_id(ayah_id)

    if not ayah:
        await callback.answer("⚠️ الآية غير موجودة!", show_alert=True)
        return

    caption = (
        f"﴿ {ayah.aya_text[:-2]} ﴾\n\n"
        f"[{ayah.sura_name_ar} - {ayah.aya_no}]\n\n"
        f"- @{client.me.username}"
    )

    await callback.edit_message_text(
        text=caption, reply_markup=aya_options_markup(ayah_id)
    )


@Client.on_callback_query(filters.regex(r"^(tafsir)"))
async def send_tafsir(client: Client, callback: CallbackQuery):
    ayah_id = int(callback.data.split()[1])
    ayah = await get_ayah_by_id(ayah_id)

    await callback.answer("⏳ جاري جلب التفسير...", show_alert=False)

    tafsir_data = await get_ar_muyassar_tafsir(ayah.sura_no, ayah.aya_no, ayah.aya_no)

    if tafsir_data.get("ok") and tafsir_data.get("tafsir", {}).get(f"{ayah.sura_no}_{ayah.aya_no}", None):
        tafsir_text = tafsir_data["tafsir"][f"{ayah.sura_no}_{ayah.aya_no}"]["text"]
        text = f"📖 **التفسير الميسر**\n\n{tafsir_text}\n\n[{ayah.sura_name_ar} : {ayah.aya_no}]"

        close_markup = InlineKeyboardMarkup(
            [[InlineKeyboardButton("- ❌ إغلاق التفسير -", callback_data="close_msg")]]
        )

        await callback.message.reply(text, reply_markup=close_markup, quote=True)
    else:
        await callback.answer("⚠️ حدث خطأ أثناء جلب التفسير من المصدر.", show_alert=True)


@Client.on_callback_query(filters.regex(r"^(close_msg)$"))
async def close_message(client: Client, callback: CallbackQuery):
    await callback.message.delete()
    await callback.answer("تم الإغلاق", show_alert=False)


@Client.on_callback_query(filters.regex(r"^(aya_img)"))
async def send_ayah_image(client: Client, callback: CallbackQuery):
    ayah_id = int(callback.data.split()[1])
    ayah = await get_ayah_by_id(ayah_id)

    await callback.answer("🎨 جاري تصميم الصورة، لحظات...", show_alert=False)

    os.makedirs("assets/temp", exist_ok=True)

    temp_path = f"assets/temp/aya_{ayah_id}_{generate_random_string(6)}.png"
    text_to_draw = f"﴿ {ayah.aya_text[:-2]} ﴾\n[{ayah.sura_name_ar} - {ayah.aya_no}]"

    try:
        img_path = await write_in_png(text=text_to_draw, img_path=temp_path)

        await callback.message.reply_photo(
            photo=img_path, caption=f"- @{client.me.username}", quote=True
        )
    except Exception as e:
        logger.error(f"Error generating image: {e}")
        await callback.answer("⚠️ حدث خطأ أثناء تصميم الصورة.", show_alert=True)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)


@Client.on_callback_query(filters.regex(r"^(aya_info)"))
async def send_ayah_info(client: Client, callback: CallbackQuery):
    ayah_id = int(callback.data.split()[1])
    ayah = await get_ayah_by_id(ayah_id)

    info_text = (
        f"ℹ️ **معلومات تفصيلية:**\n\n"
        f"🔹 **السورة:** {ayah.sura_name_ar} ({ayah.sura_name_en})\n"
        f"🔹 **رقم السورة:** {ayah.sura_no}\n"
        f"🔹 **رقم الآية:** {ayah.aya_no}\n"
        f"🔹 **الجزء:** {ayah.jozz}\n"
        f"🔹 **الصفحة:** {ayah.page}\n"
        f"🔹 **الترتيب المطلق:** {ayah.id} من 6236\n"
    )

    await callback.message.reply(info_text, quote=True)


@Client.on_callback_query(filters.regex(r"^(mushaf_from_aya)"))
async def send_mushaf_from_ayah(client: Client, callback: CallbackQuery):
    ayah_id = int(callback.data.split()[1])
    ayah = await get_ayah_by_id(ayah_id)
    page = ayah.page

    url = get_page_img(page)
    caption = f"📖 سورة {ayah.sura_name_ar} | الجزء {ayah.jozz}\n📄 الصفحة: {page}"

    await callback.message.reply_photo(
        photo=url, caption=caption, reply_markup=page_markup(page), quote=True
    )
    await callback.answer("تم الانتقال لصفحة المصحف", show_alert=False)
