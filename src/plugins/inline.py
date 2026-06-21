from pyrogram import Client
from pyrogram.types import InlineKeyboardButton as Button
from pyrogram.types import InlineKeyboardMarkup as Markup
from pyrogram.types import (
    InlineQuery,
    InlineQueryResultArticle,
    InputTextMessageContent,
)

from src.database.queries import search_ayahs
from src.helpers.utils import normalize_text


@Client.on_inline_query()
async def answer_inlines(client: Client, inline_query: InlineQuery) -> None:
    query: str = normalize_text(inline_query.query.strip())

    if not query or len(query.split()) < 2:
        return

    search_results = await search_ayahs(query, limit=50)

    if not search_results:
        inline_query_results = [
            InlineQueryResultArticle(
                title="لم يتم إيجاد نتائج!",
                input_message_content=InputTextMessageContent(
                    f"- @{client.me.username}"
                ),
                description="حاول التأكد من الهمزات والتشكيل",
            )
        ]
    else:
        markup = Markup([[Button(f"- {client.me.first_name} -", user_id=client.me.id)]])

        inline_query_results = [
            InlineQueryResultArticle(
                title=f"[{aya.sura_name_ar} : {aya.aya_no}]",
                input_message_content=InputTextMessageContent(
                    f"({aya.aya_text[:-2]})\n\n"
                    f"[{aya.sura_name_ar} : {aya.aya_no}]\n\n"
                    f"- @{client.me.username}"
                ),
                reply_markup=markup,
                description=aya.aya_text[:-2],
            )
            for aya in search_results
        ]

    await inline_query.answer(results=inline_query_results, cache_time=10)
