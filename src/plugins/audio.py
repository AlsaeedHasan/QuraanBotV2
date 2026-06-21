import logging
import os

from pyrogram import Client, filters
from pyrogram.types import CallbackQuery, InputMediaAudio

from src.database.queries import get_cached_audio, save_cached_audio
from src.helpers.markups import audio_default_markup, reciters_markup
from src.helpers.utils import RECITERS, download_audio_to_file, download_audio_to_memory, generate_random_string, get_ayah_audio_url

logger = logging.getLogger(__name__)


@Client.on_callback_query(filters.regex(r"^(audio_send)"))
async def send_initial_audio(client: Client, callback: CallbackQuery):
    ayah_id = int(callback.data.split()[1])
    default_reciter = "ar.alafasy"
    caption = f"🎧 تلاوة بصوت: **{RECITERS[default_reciter]}**\n\n- @{client.me.username}"
    reply_markup = audio_default_markup(ayah_id, default_reciter)

    await callback.answer("⏳ جاري جلب التلاوة لأول مرة...", show_alert=False)
    
    cached_file_id = await get_cached_audio(ayah_id, default_reciter)
    
    if cached_file_id:
        await callback.message.reply_audio(
            audio=cached_file_id,
            caption=caption,
            reply_markup=reply_markup,
            reply_to_message_id=callback.message.id,
        )
        return
    
    audio_url = await get_ayah_audio_url(ayah_id, default_reciter)
    audio_stream = await download_audio_to_memory(audio_url) if audio_url else None
    
    if not audio_stream:
        await callback.answer("⚠️ حدث خطأ أثناء تحميل التلاوة.", show_alert=True)
        return

    sent_message = await callback.message.reply_audio(
        audio=audio_stream,
        caption=caption,
        reply_markup=reply_markup,
        reply_to_message_id=callback.message.id,
    )

    if sent_message.audio:
        await save_cached_audio(ayah_id, default_reciter, sent_message.audio.file_id)


@Client.on_callback_query(filters.regex(r"^(audio_reciters)"))
async def show_reciters_list(client: Client, callback: CallbackQuery):
    data = callback.data.split()
    ayah_id = int(data[1])
    current_reciter = data[2]

    await callback.edit_message_reply_markup(
        reply_markup=reciters_markup(ayah_id, current_reciter)
    )


@Client.on_callback_query(filters.regex(r"^(audio_cancel)"))
async def cancel_reciters_list(client: Client, callback: CallbackQuery):
    data = callback.data.split()
    ayah_id = int(data[1])
    current_reciter = data[2]

    await callback.edit_message_reply_markup(
        reply_markup=audio_default_markup(ayah_id, current_reciter)
    )


@Client.on_callback_query(filters.regex(r"^(audio_edit)"))
async def edit_audio_reciter(client: Client, callback: CallbackQuery):
    data = callback.data.split()
    ayah_id = int(data[1])
    new_reciter = data[2]
    
    caption = f"🎧 تلاوة بصوت: **{RECITERS[new_reciter]}**\n\n- @{client.me.username}"
    reply_markup = audio_default_markup(ayah_id, new_reciter)

    await callback.answer("⏳ جاري التبديل...", show_alert=False)

    cached_file_id = await get_cached_audio(ayah_id, new_reciter)
    
    if cached_file_id:
        try:
            await callback.edit_message_media(
                media=InputMediaAudio(media=cached_file_id, caption=caption),
                reply_markup=reply_markup
            )
        except Exception as e:
            logger.error(f"Error editing audio from cache: {e}")
            await callback.answer("⚠️ حدث خطأ غير متوقع.", show_alert=True)
        return

    await callback.answer("⏳ جاري جلب التلاوة من السيرفر لأول مرة...", show_alert=False)
    
    audio_url = await get_ayah_audio_url(ayah_id, new_reciter)
    if not audio_url:
        await callback.answer("⚠️ حدث خطأ في جلب رابط التلاوة.", show_alert=True)
        return

    os.makedirs("assets/temp", exist_ok=True)
    temp_path = f"assets/temp/audio_{ayah_id}_{generate_random_string(6)}.mp3"

    success = await download_audio_to_file(audio_url, temp_path)
    if not success:
        await callback.answer("⚠️ حدث خطأ أثناء تحميل التلاوة الجديدة.", show_alert=True)
        return
        
    try:
        updated_message = await callback.edit_message_media(
            media=InputMediaAudio(media=temp_path, caption=caption),
            reply_markup=reply_markup
        )

        if hasattr(updated_message, "audio") and updated_message.audio:
            await save_cached_audio(ayah_id, new_reciter, updated_message.audio.file_id)
            
    except Exception as e:
        logger.error(f"Error editing audio: {e}")
        await callback.answer("⚠️ حدث خطأ غير متوقع أثناء تعديل الصوت.", show_alert=True)
    finally:
        if os.path.exists(temp_path):
            os.remove(temp_path)
