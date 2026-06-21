from pyrogram import Client
from pyrogram.types import (
    CallbackQuery,
    InlineKeyboardButton,
    InlineKeyboardMarkup,
    Message,
)

from src.config import settings
from src.helpers.filters import admin_filter, banned_filter, maintenance_filter


@Client.on_message(~admin_filter & maintenance_filter, group=-1)
@Client.on_callback_query(~admin_filter & maintenance_filter, group=-1)
async def maintenance_message(client: Client, message: Message | CallbackQuery):
    message_text = (
        "- البوت حالياً في وضع الصيانة، يرجى المحاولة لاحقاً.\n\n"
        "- يمكنك متابعة آخر الأخبار عن طريق قناة البوت الرسمية."
    )
    markup = InlineKeyboardMarkup(
        [[InlineKeyboardButton("قناة البوت الرسمية", url="https://t.me/benfiles")]]
    )
    if isinstance(message, Message):
        await message.reply(message_text, reply_markup=markup, quote=True)
    else:
        await message.message.edit_text(message_text, reply_markup=markup)
    message.stop_propagation()


@Client.on_message(~admin_filter & banned_filter, group=-1)
@Client.on_callback_query(~admin_filter & banned_filter, group=-1)
async def banned_message(client: Client, message: Message | CallbackQuery):
    message_text = (
        "- عذراً، لقد تم حظرك من استخدام البوت.\n\n"
        "- إذا كنت تعتقد أن هذا خطأ، يرجى التواصل مع المطور."
    )
    markup = InlineKeyboardMarkup(
        [[InlineKeyboardButton("تواصل مع المطور", user_id=settings.OWNER_ID)]]
    )
    if isinstance(message, Message):
        await message.reply(message_text, reply_markup=markup, quote=True)
    else:
        await message.edit_message_text(message_text, reply_markup=markup)
    message.stop_propagation()
