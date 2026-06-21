from datetime import datetime
from typing import Optional

from sqlalchemy import BigInteger, Boolean, DateTime, ForeignKey, Integer, String, Text, UniqueConstraint
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column, relationship

from src.helpers.utils import time_func


class Base(DeclarativeBase):
    pass


# ==============================================================================
# 1. موديلز بيانات القرآن الكريم
# ==============================================================================


class Ayah(Base):
    __tablename__ = "ayahs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    jozz: Mapped[int] = mapped_column(Integer, nullable=False)
    page: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    sura_no: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    sura_name_en: Mapped[str] = mapped_column(String(100), nullable=False)
    sura_name_ar: Mapped[str] = mapped_column(String(100), nullable=False)
    line_start: Mapped[int] = mapped_column(Integer, nullable=False)
    line_end: Mapped[int] = mapped_column(Integer, nullable=False)
    aya_no: Mapped[int] = mapped_column(Integer, nullable=False)
    aya_text: Mapped[str] = mapped_column(Text, nullable=False)
    aya_text_emlaey: Mapped[str] = mapped_column(Text, nullable=False, index=True)


class QuranPage(Base):
    __tablename__ = "quran_pages"

    page_number: Mapped[int] = mapped_column(Integer, primary_key=True)
    original_text: Mapped[str] = mapped_column(Text, nullable=False)
    normalized_text: Mapped[str] = mapped_column(Text, nullable=False)


# ==============================================================================
# 2. موديلز بيانات البوت والمستخدمين
# ==============================================================================


class User(Base):
    __tablename__ = "users"

    user_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False
    )
    username: Mapped[Optional[str]] = mapped_column(String(150), nullable=True)
    first_name: Mapped[str] = mapped_column(String(150), nullable=False)
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=time_func)
    is_banned: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    khatmas: Mapped[list["KhatmaSession"]] = relationship(
        "KhatmaSession", back_populates="user", cascade="all, delete-orphan"
    )


class Chat(Base):
    __tablename__ = "chats"

    chat_id: Mapped[int] = mapped_column(
        BigInteger, primary_key=True, autoincrement=False
    )
    chat_type: Mapped[str] = mapped_column(
        String(50), nullable=False
    )  # private, group, supergroup
    joined_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=time_func)


class KhatmaSession(Base):
    __tablename__ = "khatma_sessions"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    user_id: Mapped[int] = mapped_column(
        BigInteger,
        ForeignKey("users.user_id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    chat_id: Mapped[int] = mapped_column(
        BigInteger, nullable=False, index=True
    )
    current_page: Mapped[int] = mapped_column(Integer, default=1, nullable=False)
    is_completed: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    started_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=time_func)
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), default=time_func, onupdate=time_func
    )

    user: Mapped["User"] = relationship("User", back_populates="khatmas")



class CachedAudio(Base):
    __tablename__ = "cached_audio"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    ayah_id: Mapped[int] = mapped_column(Integer, nullable=False, index=True)
    reciter: Mapped[str] = mapped_column(String(50), nullable=False)
    file_id: Mapped[str] = mapped_column(String(255), nullable=False)

    __table_args__ = (
        UniqueConstraint('ayah_id', 'reciter', name='uix_ayah_reciter'),
    )