import urllib

from pyrogram.types import InlineKeyboardButton, InlineKeyboardMarkup

from src.config import settings
from src.helpers.utils import RECITERS


def page_markup(page: int) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "￩", f"mushaf_page edit {(page + 1) if (page + 1) < 605 else 1}"
                ),
                InlineKeyboardButton(
                    "￫", f"mushaf_page edit {(page - 1) if (page - 1) > 0 else 604}"
                ),
            ],
            [InlineKeyboardButton("- إرسال الصفحة مكتوبة -", f"written_page {page}")],
            [InlineKeyboardButton("- ❌ -", "del_msg")],
        ]
    )


def aya_options_markup(ayah_id: int) -> InlineKeyboardMarkup:
    """الكيبورد الموحد لخيارات أي آية"""
    next_id = ayah_id + 1 if ayah_id < 6236 else 1
    pre_id = ayah_id - 1 if ayah_id > 1 else 6236

    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton("￩ التالي", f"aya_nav {next_id}"),
                InlineKeyboardButton("السابق ￫", f"aya_nav {pre_id}"),
            ],
            [InlineKeyboardButton("🎧 استماع للآية", f"audio_send {ayah_id}")],
            [InlineKeyboardButton("📖 التفسير الميسر", f"tafsir {ayah_id}")],
            [
                InlineKeyboardButton("🖼️ صورة للآية", f"aya_img {ayah_id}"),
                InlineKeyboardButton("📄 عرض في المصحف", f"mushaf_from_aya {ayah_id}"),
            ],
            [InlineKeyboardButton("ℹ️ معلومات الآية", f"aya_info {ayah_id}")],
        ]
    )


def audio_default_markup(ayah_id: int, current_reciter: str) -> InlineKeyboardMarkup:
    """الكيبورد الافتراضي اللي بيظهر مع الصوت"""
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "🎧 تغيير القارئ", f"audio_reciters {ayah_id} {current_reciter}"
                )
            ]
        ]
    )


def reciters_markup(ayah_id: int, current_reciter: str) -> InlineKeyboardMarkup:
    """الكيبورد اللي بيعرض كل المشايخ وزرار الإلغاء"""
    buttons = []
    row = []

    for reciter_id, name in RECITERS.items():
        prefix = "✅ " if reciter_id == current_reciter else ""
        row.append(
            InlineKeyboardButton(
                f"{prefix}{name}", f"audio_edit {ayah_id} {reciter_id}"
            )
        )

        if len(row) == 2:
            buttons.append(row)
            row = []
    if row:
        buttons.append(row)

    buttons.append(
        [InlineKeyboardButton("❌ إلغاء", f"audio_cancel {ayah_id} {current_reciter}")]
    )
    return InlineKeyboardMarkup(buttons)


def main_admin_markup():
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "📊 إحصائيات البوت الدقيقة", callback_data="admin_stats"
                )
            ],
            [
                InlineKeyboardButton(
                    "📢 إذاعة (بالتوجيه)", callback_data="admin_cast_forward"
                ),
                InlineKeyboardButton(
                    "📢 إذاعة (بالنسخ)", callback_data="admin_cast_copy"
                ),
            ],
            [
                InlineKeyboardButton(
                    "👥 إدارة مستخدم (بحث بالأيدي)", callback_data="admin_user_manage"
                )
            ],
            [
                InlineKeyboardButton(
                    f"🛠️ وضع الصيانة: {'مفعل 🔴' if settings.BOT_STATE['maintenance'] else 'معطل 🟢'}",
                    callback_data="admin_toggle_maint",
                )
            ],
            [InlineKeyboardButton("❌ إغلاق اللوحة", callback_data="close_msg")],
        ]
    )


def back_markup():
    return InlineKeyboardMarkup(
        [[InlineKeyboardButton("🔙 رجوع للوحة القيادة", callback_data="admin_main")]]
    )


def user_manage_markup(target_id: int, is_banned: bool):
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "✅ فك الحظر" if is_banned else "🚫 حظر المستخدم",
                    callback_data=f"admin_ban_{target_id}_{int(not is_banned)}",
                ),
                InlineKeyboardButton(
                    "🗑️ حذف ختماته", callback_data=f"admin_delkhatma_{target_id}"
                ),
            ],
            [InlineKeyboardButton("🔙 رجوع", callback_data="admin_main")],
        ]
    )


def get_start_markup(bot_username: str) -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "- 🔍 البحث في محادثة أخرى -",
                    switch_inline_query="الله لا إله إلا هو",
                )
            ],
            [
                InlineKeyboardButton("- 📜 تصفح القرآن -", "suras 1"),
                InlineKeyboardButton("- 📖 ختمة -", "khatma"),
            ],
            [InlineKeyboardButton("- 📢 مشاركة البوت -", f"share_menu")],
            [InlineKeyboardButton("- ❔ حول البوت -", "about")],
            [
                InlineKeyboardButton(
                    "- ⚜️ اشترك هنا لدعمنا ⚜️ -", url="https://t.me/BENfiles"
                )
            ],
            [
                InlineKeyboardButton(
                    "- 💬 التواصل مع الدعم -", user_id=settings.OWNER_ID
                )
            ],
        ]
    )


def get_share_markup(bot_username: str) -> InlineKeyboardMarkup:
    bot_link = f"https://t.me/{bot_username}"
    share_text = urllib.parse.quote(
        "تصفح القرآن الكريم، ابحث عن الآيات، واستمع لأعذب التلاوات مع هذا البوت الرائع! 🤍"
    )
    encoded_link = urllib.parse.quote(bot_link)

    return InlineKeyboardMarkup(
        [
            [
                InlineKeyboardButton(
                    "تيليجرام ✈️",
                    url=f"https://t.me/share/url?url={encoded_link}&text={share_text}",
                ),
                InlineKeyboardButton(
                    "واتساب 💬",
                    url=f"https://api.whatsapp.com/send?text={share_text}%20{encoded_link}",
                ),
            ],
            [
                InlineKeyboardButton(
                    "فيسبوك 📘",
                    url=f"https://www.facebook.com/sharer/sharer.php?u={encoded_link}",
                ),
                InlineKeyboardButton(
                    "إكس (تويتر) 🐦",
                    url=f"https://twitter.com/intent/tweet?url={encoded_link}&text={share_text}",
                ),
            ],
            [InlineKeyboardButton("- 🔙 رجوع -", "home")],
        ]
    )


suras_keyboard1: InlineKeyboardMarkup = InlineKeyboardMarkup(
    [
        [
            InlineKeyboardButton("الفَاتِحة (Al-Fātiḥah)", "mushaf_page send 1"),
            InlineKeyboardButton("البَقَرَة (Al-Baqarah)", "mushaf_page send 2"),
            InlineKeyboardButton("آل عِمران (Āl-‘Imrān)", "mushaf_page send 50"),
        ],
        [
            InlineKeyboardButton("النِّسَاء (An-Nisā’)", "mushaf_page send 77"),
            InlineKeyboardButton("المَائدة (Al-Mā’idah)", "mushaf_page send 106"),
            InlineKeyboardButton("الأنعَام (Al-An‘ām)", "mushaf_page send 128"),
        ],
        [
            InlineKeyboardButton("الأعرَاف (Al-A‘rāf)", "mushaf_page send 151"),
            InlineKeyboardButton("الأنفَال (Al-Anfāl)", "mushaf_page send 177"),
            InlineKeyboardButton("التوبَة (At-Taubah)", "mushaf_page send 187"),
        ],
        [
            InlineKeyboardButton("يُونس (Yūnus)", "mushaf_page send 208"),
            InlineKeyboardButton("هُود (Hūd)", "mushaf_page send 221"),
            InlineKeyboardButton("يُوسُف (Yūsuf)", "mushaf_page send 235"),
        ],
        [
            InlineKeyboardButton("الرَّعد (Ar-Ra‘d)", "mushaf_page send 249"),
            InlineKeyboardButton("إبراهِيم (Ibrāhīm)", "mushaf_page send 255"),
            InlineKeyboardButton("الحِجر (Al-Ḥijr)", "mushaf_page send 262"),
        ],
        [
            InlineKeyboardButton("النَّحل (An-Naḥl)", "mushaf_page send 267"),
            InlineKeyboardButton("الإسرَاء (Al-Isrā’)", "mushaf_page send 282"),
            InlineKeyboardButton("الكَهف (Al-Kahf)", "mushaf_page send 293"),
        ],
        [
            InlineKeyboardButton("مَريَم (Maryam)", "mushaf_page send 305"),
            InlineKeyboardButton("طه (Ṭā-Hā)", "mushaf_page send 312"),
            InlineKeyboardButton("الأنبيَاء (Al-Anbiyā’)", "mushaf_page send 322"),
        ],
        [
            InlineKeyboardButton("الحج (Al-Ḥajj)", "mushaf_page send 332"),
            InlineKeyboardButton("المؤمنُون (Al-Mu’minūn)", "mushaf_page send 342"),
            InlineKeyboardButton("النور (An-Nūr)", "mushaf_page send 350"),
        ],
        [
            InlineKeyboardButton("الفُرقَان (Al-Furqān)", "mushaf_page send 359"),
            InlineKeyboardButton("الشعراء (Ash-Shu‘arā’)", "mushaf_page send 367"),
            InlineKeyboardButton("النَّمل (An-Naml)", "mushaf_page send 377"),
        ],
        [
            InlineKeyboardButton("القَصَص (Al-Qaṣaṣ)", "mushaf_page send 385"),
            InlineKeyboardButton("العَنكبُوت (Al-‘Ankabūt)", "mushaf_page send 396"),
            InlineKeyboardButton("الرُّوم (Ar-Rūm)", "mushaf_page send 404"),
        ],
        [
            InlineKeyboardButton("لُقمَان (Luqmān)", "mushaf_page send 411"),
            InlineKeyboardButton("السَّجدة (As-Sajdah)", "mushaf_page send 415"),
            InlineKeyboardButton("الأحزَاب (Al-Aḥzāb)", "mushaf_page send 418"),
        ],
        [
            InlineKeyboardButton("سَبإ (Saba’)", "mushaf_page send 428"),
            InlineKeyboardButton("فَاطِر (Fāṭir)", "mushaf_page send 434"),
            InlineKeyboardButton("يسٓ (Yā-Sīn)", "mushaf_page send 440"),
        ],
        [
            InlineKeyboardButton("الصَّافَات (Aṣ-Ṣāffāt)", "mushaf_page send 446"),
            InlineKeyboardButton("صٓ (Ṣād)", "mushaf_page send 453"),
            InlineKeyboardButton("الزُّمَر (Az-Zumar)", "mushaf_page send 458"),
        ],
        [
            InlineKeyboardButton("غَافِر (Ghāfir)", "mushaf_page send 467"),
            InlineKeyboardButton("فُصِّلَت (Fuṣṣilat)", "mushaf_page send 477"),
            InlineKeyboardButton("الشُّوري (Ash-Shūra)", "mushaf_page send 483"),
        ],
        [
            InlineKeyboardButton("الزُّخرُف (Az-Zukhruf)", "mushaf_page send 489"),
            InlineKeyboardButton("الدُّخان (Ad-Dukhān)", "mushaf_page send 496"),
            InlineKeyboardButton("الجاثِية (Al-Jāthiyah)", "mushaf_page send 499"),
        ],
        [
            InlineKeyboardButton("الأحقَاف (Al-Aḥqāf)", "mushaf_page send 502"),
            InlineKeyboardButton("مُحمد (Muḥammad)", "mushaf_page send 507"),
            InlineKeyboardButton("الفَتح (Al-Fatḥ)", "mushaf_page send 511"),
        ],
        [
            InlineKeyboardButton("الحُجُرَات (Al-Ḥujurāt)", "mushaf_page send 515"),
            InlineKeyboardButton("قٓ (Qāf)", "mushaf_page send 518"),
            InlineKeyboardButton("الذَّاريَات (Adh-Dhāriyāt)", "mushaf_page send 520"),
        ],
        [
            InlineKeyboardButton("الطُّور (Aṭ-Ṭūr)", "mushaf_page send 523"),
            InlineKeyboardButton("النَّجم (An-Najm)", "mushaf_page send 526"),
            InlineKeyboardButton("القَمَر (Al-Qamar)", "mushaf_page send 528"),
        ],
        [
            InlineKeyboardButton("الرَّحمٰن (Ar-Raḥmān)", "mushaf_page send 531"),
            InlineKeyboardButton("الوَاقِعة (Al-Wāqi‘ah)", "mushaf_page send 534"),
            InlineKeyboardButton("الحدِيد (Al-Ḥadīd)", "mushaf_page send 537"),
        ],
        [InlineKeyboardButton("- ↓ -", "suras 2")],
        [InlineKeyboardButton("- الرئيسيه -", "home")],
    ]
)

suras_keyboard2: InlineKeyboardMarkup = InlineKeyboardMarkup(
    [
        [InlineKeyboardButton("↑", "suras 1")],
        [
            InlineKeyboardButton("المُجَادلة (Al-Mujādilah)", "mushaf_page send 542"),
            InlineKeyboardButton("الحَشر (Al-Ḥashr)", "mushaf_page send 545"),
            InlineKeyboardButton("المُمتَحنَة (Al-Mumtaḥanah)", "mushaf_page send 549"),
        ],
        [
            InlineKeyboardButton("الصَّف (Aṣ-Ṣaff)", "mushaf_page send 551"),
            InlineKeyboardButton("الجُمعَة (Al-Jumu‘ah)", "mushaf_page send 553"),
            InlineKeyboardButton("المُنَافِقُونَ (Al-Munāfiqūn)", "mushaf_page send 554"),
        ],
        [
            InlineKeyboardButton("التغَابُن (At-Taghābun)", "mushaf_page send 556"),
            InlineKeyboardButton("الطَّلَاق (Aṭ-Ṭalāq)", "mushaf_page send 558"),
            InlineKeyboardButton("التَّحرِيم (At-Taḥrīm)", "mushaf_page send 560"),
        ],
        [
            InlineKeyboardButton("المُلك (Al-Mulk)", "mushaf_page send 562"),
            InlineKeyboardButton("القَلَم (Al-Qalam)", "mushaf_page send 564"),
            InlineKeyboardButton("الحَاقة (Al-Ḥāqqah)", "mushaf_page send 566"),
        ],
        [
            InlineKeyboardButton("المَعَارج (Al-Ma‘ārij)", "mushaf_page send 568"),
            InlineKeyboardButton("نُوح (Nūḥ)", "mushaf_page send 570"),
            InlineKeyboardButton("الجِن (Al-Jinn)", "mushaf_page send 572"),
        ],
        [
            InlineKeyboardButton("المُزمل (Al-Muzzammil)", "mushaf_page send 574"),
            InlineKeyboardButton("المُدثر (Al-Muddaththir)", "mushaf_page send 575"),
            InlineKeyboardButton("القِيَامة (Al-Qiyāmah)", "mushaf_page send 577"),
        ],
        [
            InlineKeyboardButton("الإنسَان (Al-Insān)", "mushaf_page send 578"),
            InlineKeyboardButton("المُرسَلات (Al-Mursalāt)", "mushaf_page send 580"),
            InlineKeyboardButton("النَّبَإ (An-Naba’)", "mushaf_page send 582"),
        ],
        [
            InlineKeyboardButton("النَّازعَات (An-Nāzi‘āt)", "mushaf_page send 583"),
            InlineKeyboardButton("عَبَسَ (‘Abasa)", "mushaf_page send 585"),
            InlineKeyboardButton("التَّكوير (At-Takwīr)", "mushaf_page send 586"),
        ],
        [
            InlineKeyboardButton("الانفِطَار (Al-Infiṭār)", "mushaf_page send 587"),
            InlineKeyboardButton("المُطَففين (Al-Muṭaffifīn)", "mushaf_page send 587"),
            InlineKeyboardButton("الانشِقَاق (Al-Inshiqāq)", "mushaf_page send 589"),
        ],
        [
            InlineKeyboardButton("البُرُوج (Al-Burūj)", "mushaf_page send 590"),
            InlineKeyboardButton("الطَّارق (Aṭ-Ṭāriq)", "mushaf_page send 591"),
            InlineKeyboardButton("الأعلى (Al-A‘lā)", "mushaf_page send 591"),
        ],
        [
            InlineKeyboardButton("الغَاشِية (Al-Ghāshiyah)", "mushaf_page send 592"),
            InlineKeyboardButton("الفَجر (Al-Fajr)", "mushaf_page send 593"),
            InlineKeyboardButton("البَلَد (Al-Balad)", "mushaf_page send 594"),
        ],
        [
            InlineKeyboardButton("الشَّمس (Ash-Shams)", "mushaf_page send 595"),
            InlineKeyboardButton("اللَّيل (Al-Lail)", "mushaf_page send 595"),
            InlineKeyboardButton("الضُّحى (Aḍ-Ḍuḥā)", "mushaf_page send 596"),
        ],
        [
            InlineKeyboardButton("الشَّرح (Ash-Sharḥ)", "mushaf_page send 596"),
            InlineKeyboardButton("التِّين (At-Tīn)", "mushaf_page send 597"),
            InlineKeyboardButton("العَلَق (Al-‘Alaq)", "mushaf_page send 597"),
        ],
        [
            InlineKeyboardButton("القَدر (Al-Qadr)", "mushaf_page send 598"),
            InlineKeyboardButton("البَينَة (Al-Bayyinah)", "mushaf_page send 598"),
            InlineKeyboardButton("الزَّلزَلة (Az-Zalzalah)", "mushaf_page send 599"),
        ],
        [
            InlineKeyboardButton("العَاديَات (Al-‘Ādiyāt)", "mushaf_page send 599"),
            InlineKeyboardButton("القَارعَة (Al-Qāri‘ah)", "mushaf_page send 600"),
            InlineKeyboardButton("التَّكاثُر (At-Takāthur)", "mushaf_page send 600"),
        ],
        [
            InlineKeyboardButton("العَصر (Al-‘Aṣr)", "mushaf_page send 601"),
            InlineKeyboardButton("الهُمَزة (Al-Humazah)", "mushaf_page send 601"),
            InlineKeyboardButton("الفِيل (Al-Fīl)", "mushaf_page send 601"),
        ],
        [
            InlineKeyboardButton("قُرَيش (Quraish)", "mushaf_page send 602"),
            InlineKeyboardButton("المَاعُون (Al-Mā‘ūn)", "mushaf_page send 602"),
            InlineKeyboardButton("الكَوثر (Al-Kauthar)", "mushaf_page send 602"),
        ],
        [
            InlineKeyboardButton("الكافِرون (Al-Kāfirūn)", "mushaf_page send 603"),
            InlineKeyboardButton("النَّصر (An-Naṣr)", "mushaf_page send 603"),
            InlineKeyboardButton("المَسَد (Al-Masad)", "mushaf_page send 603"),
        ],
        [
            InlineKeyboardButton("الإخلَاص (Al-Ikhlāṣ)", "mushaf_page send 604"),
            InlineKeyboardButton("الفَلَق (Al-Falaq)", "mushaf_page send 604"),
            InlineKeyboardButton("النَّاس (An-Nās)", "mushaf_page send 604"),
        ],
    ]
)
