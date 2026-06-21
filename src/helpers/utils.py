import asyncio
import logging
import random
import re
import string
import textwrap
import io
import httpx
from collections.abc import Callable
from datetime import datetime
from typing import Optional

import httpx
from PIL import Image, ImageDraw, ImageFont

from src.config import settings

logger = logging.getLogger(__name__)

RECITERS = {
    "ar.alafasy": "مشاري العفاسي",
    "ar.abdulbasitmurattal": "عبد الباسط عبد الصمد",
    "ar.husary": "محمود خليل الحصري",
    "ar.minshawi": "محمد صديق المنشاوي",
    "ar.mahermuaiqly": "ماهر المعيقلي",
    "ar.sudais": "عبد الرحمن السديس",
    "ar.shaatree": "أبو بكر الشاطري",
    "ar.aymanswaid": "أيمن سويد",
}


def get_page_img(page: int) -> str:
    """إرجاع رابط صورة الصفحة من مصحف جامعة الملك سعود"""
    if not 1 <= page <= 604:
        logger.error(f"❌ محاولة جلب صفحة خارج النطاق المسموح: {page}")
        raise ValueError("Page argument must be from 1 to 604.")
    return f"https://quran.ksu.edu.sa/png_big/{page}.png"


async def get_ar_muyassar_tafsir(
    sura: int, start_aya: int = 1, end_aya: int = 1
) -> dict:
    """جلب التفسير الميسر للآية بشكل Asynchronous باستخدام httpx"""
    if int(sura) < 1 or int(sura) > 114:
        raise ValueError("Sura argument must be from 1 to 114.")

    url = "https://quran.ksu.edu.sa/interface.php"
    params = {
        "ui": "mobile",
        "do": "tarjama",
        "tafsir": "ar_muyassar",
        "b_sura": sura,
        "b_aya": start_aya,
        "e_sura": int(sura),
        "e_aya": end_aya + 1,
    }
    headers = {
        "Accept": "application/json, text/javascript, */*; q=0.01",
        "X-Requested-With": "XMLHttpRequest",
    }

    try:
        async with httpx.AsyncClient(verify=False) as client:
            response = await client.get(
                url, params=params, headers=headers, timeout=10.0
            )

            if response.status_code != 200:
                logger.warning(
                    f"⚠️ فشل جلب التفسير. Status code: {response.status_code}"
                )
                return {"ok": False, "status_code": response.status_code}

            return {"ok": True, **response.json()}

    except Exception as e:
        logger.error(f"💥 خطأ أثناء الاتصال بـ API التفسير: {str(e)}", exc_info=True)
        return {"ok": False, "error": str(e)}

async def download_audio_to_memory(url: str) -> io.BytesIO | None:
    """تحميل الملف الصوتي في الذاكرة المؤقتة (RAM) - للحالة الافتراضية السريعة"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=15.0)
            if response.status_code == 200:
                audio_stream = io.BytesIO(response.content)
                audio_stream.name = "ayah.mp3"
                return audio_stream
            else:
                logger.warning(f"⚠️ فشل تحميل الصوت للذاكرة، كود: {response.status_code}")
                return None
    except Exception as e:
        logger.error(f"💥 خطأ أثناء تحميل الصوت للذاكرة: {str(e)}")
        return None

async def download_audio_to_file(url: str, filepath: str) -> bool:
    """تحميل الملف الصوتي وحفظه كملف مؤقت - للهروب من Bug الـ Edit Media"""
    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=15.0)
            if response.status_code == 200:
                with open(filepath, "wb") as f:
                    f.write(response.content)
                return True
            else:
                logger.warning(f"⚠️ فشل تحميل الصوت للملف، كود: {response.status_code}")
                return False
    except Exception as e:
        logger.error(f"💥 خطأ أثناء تحميل الصوت للملف: {str(e)}")
        return False

def _sync_write_in_png(
    text: str,
    img_path: str,
    width: int = 1200,
    height: int = 800,
    font_size: int = 48,
    font_path: str = "assets/AmiriQuran-Regular.ttf",
    text_color=(255, 255, 255),
    textwrap_width: int = 95,
    background_color: tuple = (0, 0, 0),
    direction: str = "rtl",
) -> str:
    """الوظيفة الداخلية التزامنية لمعالجة الصورة بـ Pillow"""
    
    image = Image.new("RGB", (width, height), background_color)
    
    wrapped_text = textwrap.fill(text, width=textwrap_width)
    font = ImageFont.truetype(font_path, font_size)
    draw = ImageDraw.Draw(image)

    text_bbox = draw.multiline_textbbox(
        (0, 0), wrapped_text, font=font, direction=direction, align="right"
    )
    text_width = text_bbox[2] - text_bbox[0]
    text_height = text_bbox[3] - text_bbox[1]

    text_position = ((width - text_width) // 2, (height - text_height - 10) // 2)

    draw.multiline_text(
        text_position, 
        wrapped_text, 
        fill=text_color, 
        font=font, 
        direction=direction, 
        align="right"
    )
    
    image.save(img_path)
    return img_path


async def write_in_png(text: str, img_path: str, **kwargs) -> str:
    """كتابة الآية على الصورة بأسلوب Async كامل بدون عمل Block للـ Event Loop"""
    logger.info(f"🎨 جاري توليد صورة للآية في المسار: {img_path}")
    return await asyncio.to_thread(_sync_write_in_png, text, img_path, **kwargs)


async def get_ayah_audio_url(ayah_id: int, reciter: str = "ar.alafasy") -> str | None:
    """
    جلب رابط التلاوة باستخدام رقم الآية المطلق.
    """
    url = f"https://api.alquran.cloud/v1/ayah/{ayah_id}/{reciter}"
    logger.info(f"🔊 جاري جلب الملف الصوتي للآية {ayah_id} للقارئ {reciter}")

    try:
        async with httpx.AsyncClient() as client:
            response = await client.get(url, timeout=7.0)
            if response.status_code == 200:
                data = response.json()
                return data["data"]["audio"]
            else:
                logger.warning(f"⚠️ فشل جلب الصوت، كود الحالة: {response.status_code}")
                return None
    except Exception as e:
        logger.error(f"💥 خطأ أثناء جلب الملف الصوتي: {str(e)}")
        return None


TASHKEEL_REGEX = re.compile(r"[\u064B-\u0652\u0640\u0670]")


def normalize_text(text: str) -> str:
    """
    تنظيف النص العربي من التشكيل والتطويل لتوحيد عمليات البحث
    """

    if not text:
        return ""

    clean_text = TASHKEEL_REGEX.sub("", text)

    clean_text = re.sub(r"[أإآا]", "ا", clean_text)
    clean_text = re.sub(r"ة", "ه", clean_text)
    clean_text = re.sub(r"ى", "ي", clean_text)

    return clean_text.strip()


def generate_random_string(length: int) -> str:
    """توليد نصوص عشوائية لتسمية ملفات الميديا المؤقتة"""
    letters = string.ascii_letters
    return "".join(random.choice(letters) for _ in range(length))


time_func: Callable[[], datetime] = lambda: datetime.now(settings.BOT_TIMEZONE)
