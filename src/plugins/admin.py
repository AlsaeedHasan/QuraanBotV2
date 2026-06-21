import asyncio
import logging

from pyrogram import Client, filters
from pyrogram.errors import FloodWait
from pyrogram.types import CallbackQuery, Message
from sqlalchemy import delete, func, select, update

from src.config import settings
from src.database.connections import AsyncBotSession
from src.database.models import Chat, KhatmaSession, User
from src.helpers.filters import admin_filter
from src.helpers.markups import back_markup, main_admin_markup, user_manage_markup

logger = logging.getLogger(__name__)

# ==========================================
# 1. الانطلاق والرجوع للوحة (الـ Main Menu)
# ==========================================


@Client.on_message(
    filters.command(["admin", "dashboard"]) & admin_filter & filters.private
)
async def open_dashboard(client: Client, message: Message):
    await message.reply(
        "👑 **مرحباً بك يا عزيزي في لوحة تحكم الإدارة!**\n\n- اختر ما تريد التحكم به من الأزرار أدناه:",
        reply_markup=main_admin_markup(),
    )


@Client.on_callback_query(filters.regex(r"^admin_main$") & admin_filter)
async def cq_admin_main(client: Client, callback: CallbackQuery):
    await callback.message.edit_text(
        "👑 **مرحباً بك يا عزيزي في لوحة تحكم الإدارة!**\n\n- اختر ما تريد التحكم به من الأزرار أدناه:",
        reply_markup=main_admin_markup(),
    )


# ==========================================
# 2. إحصائيات البوت
# ==========================================


@Client.on_callback_query(filters.regex(r"^admin_stats$") & admin_filter)
async def cq_admin_stats(client: Client, callback: CallbackQuery):
    await callback.answer("⏳ جاري الحساب من قاعدة البيانات...", show_alert=False)

    async with AsyncBotSession() as session:
        users_count = await session.scalar(select(func.count(User.user_id)))
        chats_count = await session.scalar(select(func.count(Chat.chat_id)))
        khatmas_count = await session.scalar(select(func.count(KhatmaSession.id)))
        completed_khatmas = await session.scalar(
            select(func.count(KhatmaSession.id)).where(
                KhatmaSession.is_completed == True
            )
        )

    stats_text = (
        "📊 **إحصائيات الإمبراطورية الحية** 📊\n\n"
        f"👥 **إجمالي المستخدمين:** `{users_count}`\n"
        f"💬 **إجمالي المجموعات:** `{chats_count}`\n"
        f"📖 **الجلسات النشطة للختمة:** `{khatmas_count}`\n"
        f"🏆 **الختمات المكتملة:** `{completed_khatmas}`\n"
    )

    await callback.message.edit_text(stats_text, reply_markup=back_markup())


# ==========================================
# 3. نظام الإذاعة بالـ client.listen
# ==========================================


@Client.on_callback_query(filters.regex(r"^admin_cast_(copy|forward)$") & admin_filter)
async def cq_admin_broadcast(client: Client, callback: CallbackQuery):
    cast_type = callback.data.split("_")[2]
    method_name = "التوجيه Forward" if cast_type == "forward" else "النسخ Copy"

    await callback.message.edit_text(
        f"📢 **وضع الإذاعة بـ ({method_name})**\n\n"
        f"أرسل لي الآن الرسالة التي تريد إذاعتها (نص، صورة، فيديو، أي شيء)...\n"
        f"- للإلغاء، أرسل كلمة `الغاء`",
        reply_markup=back_markup(),
    )

    try:
        msg_to_broadcast = await client.listen(
            chat_id=callback.message.chat.id,
            filters=filters.user(settings.OWNER_ID),
            timeout=120,
        )
    except asyncio.TimeoutError:
        await callback.message.edit_text(
            "⏳ انتهى وقت الانتظار لإرسال الإذاعة (120 ثانية).",
            reply_markup=back_markup(),
        )
        return

    if msg_to_broadcast.text and msg_to_broadcast.text.strip() == "الغاء":
        await msg_to_broadcast.reply("🚫 تم إلغاء الإذاعة.", reply_markup=back_markup())
        return

    wait_msg = await msg_to_broadcast.reply(
        "🚀 جاري بدء الإذاعة... سيتم إعلامك بالنتائج عند الانتهاء."
    )

    async with AsyncBotSession() as session:
        result = await session.execute(select(User.user_id))
        users = result.scalars().all()

    success, failed = 0, 0
    for uid in users: 
        try:
            if cast_type == "forward":
                await msg_to_broadcast.forward(uid)
            else:
                await msg_to_broadcast.copy(uid)
            success += 1
            await asyncio.sleep(0.05)
        except FloodWait as e:
            logger.warning(f"⚠️ FloodWait hit during broadcast! Sleeping for {e.value} seconds.")
            await asyncio.sleep(e.value + 1)
            try:
                if cast_type == "forward":
                    await msg_to_broadcast.forward(uid)
                else:
                    await msg_to_broadcast.copy(uid)
                success += 1
                await asyncio.sleep(0.05)
            except Exception:
                failed += 1
        except Exception:
            failed += 1

    await wait_msg.edit_text(
        f"✅ **اكتملت الإذاعة بنجاح!**\n\n"
        f"🟢 **تم التوصيل إلى:** `{success}` مستخدم\n"
        f"🔴 **فشل التوصيل لـ (قاموا بالحظر):** `{failed}` مستخدم",
        reply_markup=back_markup(),
    )


# ==========================================
# 4. إدارة المستخدمين (حظر، فك حظر، تصفير)
# ==========================================


@Client.on_callback_query(filters.regex(r"^admin_user_manage$") & admin_filter)
async def cq_admin_user_manage(client: Client, callback: CallbackQuery):
    await callback.message.edit_text(
        "👥 **إدارة المستخدمين**\n\nأرسل لي الآن `ID` المستخدم الذي تريد التحكم به:\n- للإلغاء، أرسل `الغاء`",
        reply_markup=back_markup(),
    )

    try:
        target_msg = await client.listen(
            chat_id=callback.message.chat.id,
            filters=filters.user(settings.OWNER_ID),
            timeout=60,
        )
    except asyncio.TimeoutError:
        await callback.message.edit_text(
            "⏳ انتهى وقت الانتظار.", reply_markup=back_markup()
        )
        return

    if target_msg.text and target_msg.text.strip() == "الغاء":
        await target_msg.reply("🚫 تم إلغاء البحث.", reply_markup=back_markup())
        return

    if not target_msg.text.isdigit():
        await target_msg.reply(
            "⚠️ الأيدي يجب أن يكون أرقام فقط!", reply_markup=back_markup()
        )
        return

    target_id = int(target_msg.text)

    async with AsyncBotSession() as session:
        user = await session.get(User, target_id)
        if not user:
            await target_msg.reply(
                "⚠️ هذا المستخدم غير مسجل في قاعدة البيانات الخاصه بالبوت.",
                reply_markup=back_markup(),
            )
            return

        info_text = (
            f"👤 **بيانات المستخدم:**\n\n"
            f"🔹 **الاسم:** {user.first_name}\n"
            f"🔹 **اليوزرنيم:** @{user.username if user.username else 'لا يوجد'}\n"
            f"🔹 **تاريخ الانضمام:** `{user.joined_at.strftime('%Y-%m-%d')}`\n"
            f"🔹 **حالة الحظر:** {'محظور 🔴' if getattr(user, 'is_banned', False) else 'سليم 🟢'}"
        )

        await target_msg.reply(
            info_text,
            reply_markup=user_manage_markup(
                target_id, getattr(user, "is_banned", False)
            ),
        )


@Client.on_callback_query(filters.regex(r"^admin_ban_(\d+)_(\d)$") & admin_filter)
async def cq_admin_ban_user(client: Client, callback: CallbackQuery):
    data = callback.data.split("_")
    target_id = int(data[2])
    new_status = bool(int(data[3]))

    async with AsyncBotSession() as session:
        async with session.begin():
            stmt = (
                update(User)
                .where(User.user_id == target_id)
                .values(is_banned=new_status)
            )
            await session.execute(stmt)

    await callback.answer(
        f"تم {'حظر' if new_status else 'فك حظر'} المستخدم بنجاح!", show_alert=True
    )
    await callback.message.edit_reply_markup(
        reply_markup=user_manage_markup(target_id, new_status)
    )


@Client.on_callback_query(filters.regex(r"^admin_delkhatma_(\d+)$") & admin_filter)
async def cq_admin_del_khatma(client: Client, callback: CallbackQuery):
    target_id = int(callback.data.split("_")[2])

    async with AsyncBotSession() as session:
        async with session.begin():
            stmt = delete(KhatmaSession).where(KhatmaSession.user_id == target_id)
            res = await session.execute(stmt)

    await callback.answer(
        f"تم مسح جميع جلسات الختمة ({res.rowcount} جلسة) لهذا المستخدم بنجاح!",
        show_alert=True,
    )


# ==========================================
# 5. وضع الصيانة
# ==========================================


@Client.on_callback_query(filters.regex(r"^admin_toggle_maint$") & admin_filter)
async def cq_admin_toggle_maint(client: Client, callback: CallbackQuery):
    settings.BOT_STATE["maintenance"] = not settings.BOT_STATE["maintenance"]
    status = "مفعل 🔴" if settings.BOT_STATE["maintenance"] else "معطل 🟢"

    await callback.answer(f"تم تغيير وضع الصيانة ليصبح: {status}", show_alert=True)
    await callback.message.edit_reply_markup(reply_markup=main_admin_markup())
