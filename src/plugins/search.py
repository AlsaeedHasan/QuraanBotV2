import asyncio
import logging
import uuid

from pyrogram import Client, filters
from pyrogram.errors import FloodWait
from pyrogram.types import CallbackQuery
from pyrogram.types import InlineKeyboardButton as Button
from pyrogram.types import InlineKeyboardMarkup as Markup
from pyrogram.types import Message

from src.database.queries import count_search_results, search_ayahs
from src.helpers.utils import normalize_text

logger = logging.getLogger(__name__)

SEARCH_CACHE = {}


async def send_results(
    client: Client,
    message: Message,
    search_id: str,
    results: list,
    start: int = 0,
    has_more: bool = False,
) -> None:
    """إرسال نتائج البحث مع معالجة الـ FloodWait والتأخيرات"""

    msg = None
    for result in results:
        caption = (
            f"﴿ {result.aya_text[:-2]} ﴾\n\n"
            f"[{result.sura_name_ar} - {result.aya_no}]\n\n"
            f"- @{client.me.username}"
        )

        aya_markup = Markup(
            [[Button("- خيارات الآية -", f"aya_options {result.id}")]]
        )

        try:
            msg = await message.reply(
                caption, reply_markup=aya_markup, reply_to_message_id=message.id
            )
        except FloodWait as e:
            logger.warning(f"⚠️ FloodWait: ننتظر {e.value} ثانية...")
            await asyncio.sleep(e.value + 1)
            msg = await message.reply(
                caption, reply_markup=aya_markup, reply_to_message_id=message.id
            )

    if has_more and msg:
        next_start = start + 10
        aya_markup.inline_keyboard.append(
            [Button(f"- عرض المزيد -", f"more {next_start} {search_id}")]
        )
        await msg.edit_reply_markup(reply_markup=aya_markup)


@Client.on_message(~filters.command("start") & filters.private)
async def search_in_hafs_data(client: Client, message: Message) -> None:
    keyword = normalize_text(message.text.strip())
    wait: Message = await message.reply(
        "- جارٍ البحث.. 🔍", reply_to_message_id=message.id
    )

    results = await search_ayahs(keyword, limit=10, offset=0)
    total_count = await count_search_results(keyword)

    if not results:
        await wait.edit_text(
            f"- لم أستطع إيجاد نتائج لـ:\n**{keyword}**\n\n"
            "- تأكد من الأحرف أو الهمزات!"
        )
        return

    await wait.delete()

    search_id = uuid.uuid4().hex[:8]
    SEARCH_CACHE[search_id] = keyword

    has_more = total_count > 10

    await send_results(
        client=client,
        message=message,
        search_id=search_id,
        results=results,
        start=0,
        has_more=has_more,
    )


@Client.on_callback_query(filters.regex(r"^(more)"))
async def more_results(client: Client, callback: CallbackQuery) -> None:
    aya_button = callback.message.reply_markup.inline_keyboard[0]
    await callback.message.edit_reply_markup(reply_markup=Markup([aya_button]))

    data = callback.data.split()[1:]
    offset = int(data[0])
    search_id = data[1]

    keyword = SEARCH_CACHE.get(search_id)
    if not keyword:
        await callback.answer("انتهت جلسة البحث دي، جرب تبحث من تاني!", show_alert=True)
        return

    results = await search_ayahs(keyword, limit=10, offset=offset)
    total_count = await count_search_results(keyword)

    has_more = total_count > (offset + 10)

    await send_results(
        client=client,
        message=callback.message,
        search_id=search_id,
        results=results,
        start=offset,
        has_more=has_more,
    )
