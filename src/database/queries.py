from sqlalchemy import func, select

from src.database.connections import AsyncBotSession, AsyncQuranSession
from src.database.models import Ayah
from src.database.models import CachedAudio
from sqlalchemy.dialects.postgresql import insert


async def search_ayahs(keyword: str, limit: int = 10, offset: int = 0) -> list:
    """البحث في آيات القرآن الكريم بشكل غير تزامني داخل SQLite"""
    async with AsyncQuranSession() as session:
        stmt = (
            select(Ayah)
            .where(Ayah.aya_text_emlaey.like(f"%{keyword}%"))
            .limit(limit)
            .offset(offset)
        )
        result = await session.execute(stmt)
        return list(result.scalars().all())


async def get_ayah_by_id(ayah_id: int) -> Ayah | None:
    """جلب بيانات الآية بالكامل باستخدام المعرف الخاص بها"""
    async with AsyncQuranSession() as session:
        return await session.get(Ayah, ayah_id)


async def count_search_results(keyword: str) -> int:
    """جلب إجمالي عدد النتائج لمعرفة هل هناك 'المزيد' أم لا"""
    async with AsyncQuranSession() as session:
        stmt = (
            select(func.count())
            .select_from(Ayah)
            .where(Ayah.aya_text_emlaey.like(f"%{keyword}%"))
        )
        result = await session.execute(stmt)
        return result.scalar()

async def get_cached_audio(ayah_id: int, reciter: str) -> str | None:
    """البحث عن الـ File ID في قاعدة البيانات"""
    async with AsyncBotSession() as session:
        stmt = select(CachedAudio.file_id).where(
            CachedAudio.ayah_id == ayah_id,
            CachedAudio.reciter == reciter
        )
        res = await session.execute(stmt)
        return res.scalar_one_or_none()

async def save_cached_audio(ayah_id: int, reciter: str, file_id: str):
    """حفظ الـ File ID الجديد باستخدام Upsert لمنع أي تضارب"""
    async with AsyncBotSession() as session:
        async with session.begin():
            stmt = insert(CachedAudio).values(
                ayah_id=ayah_id,
                reciter=reciter,
                file_id=file_id
            ).on_conflict_do_nothing(index_elements=['ayah_id', 'reciter'])
            await session.execute(stmt)