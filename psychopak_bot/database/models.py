"""
Модели базы данных для телеграм-бота Psychopak
"""
from datetime import datetime
from typing import Optional, List
from sqlalchemy import (
    Column, Integer, String, Text, DateTime, Boolean, 
    Float, ForeignKey, JSON, Index
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship, Mapped, mapped_column
from sqlalchemy.dialects.postgresql import UUID
import uuid

Base = declarative_base()


class User(Base):
    """Модель пользователя"""
    __tablename__ = "users"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    telegram_id: Mapped[int] = mapped_column(Integer, unique=True, nullable=False, index=True)
    username: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    first_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    last_name: Mapped[Optional[str]] = mapped_column(String(255), nullable=True)
    language_code: Mapped[Optional[str]] = mapped_column(String(10), nullable=True)
    is_bot: Mapped[bool] = mapped_column(Boolean, default=False)
    is_premium: Mapped[bool] = mapped_column(Boolean, default=False)
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    is_active: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Связи
    conversations: Mapped[List["Conversation"]] = relationship("Conversation", back_populates="user")
    preferences: Mapped[Optional["UserPreferences"]] = relationship("UserPreferences", back_populates="user", uselist=False)
    locations: Mapped[List["UserLocation"]] = relationship("UserLocation", back_populates="user")


class UserPreferences(Base):
    """Предпочтения пользователя"""
    __tablename__ = "user_preferences"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    
    # Настройки AI
    ai_tone: Mapped[str] = mapped_column(String(50), default="friendly")  # friendly, serious, humorous
    ai_style: Mapped[str] = mapped_column(String(50), default="balanced")  # balanced, detailed, concise
    max_response_length: Mapped[int] = mapped_column(Integer, default=1000)
    
    # Настройки уведомлений
    daily_notifications: Mapped[bool] = mapped_column(Boolean, default=True)
    notification_time: Mapped[Optional[str]] = mapped_column(String(5), nullable=True)  # HH:MM
    timezone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # Настройки конфиденциальности
    share_location: Mapped[bool] = mapped_column(Boolean, default=False)
    save_conversations: Mapped[bool] = mapped_column(Boolean, default=True)
    
    # Предпочтения контента
    preferred_topics: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    blocked_topics: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    updated_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Связи
    user: Mapped["User"] = relationship("User", back_populates="preferences")


class UserLocation(Base):
    """Геолокация пользователя"""
    __tablename__ = "user_locations"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    
    latitude: Mapped[float] = mapped_column(Float, nullable=False)
    longitude: Mapped[float] = mapped_column(Float, nullable=False)
    accuracy: Mapped[Optional[float]] = mapped_column(Float, nullable=True)
    
    # Информация о местоположении
    country: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    city: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    region: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    timezone: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    
    # Погодные условия на момент запроса
    weather_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Связи
    user: Mapped["User"] = relationship("User", back_populates="locations")
    
    # Индексы
    __table_args__ = (
        Index('idx_user_location_time', 'user_id', 'created_at'),
    )


class Conversation(Base):
    """Диалог с пользователем"""
    __tablename__ = "conversations"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    user_id: Mapped[int] = mapped_column(Integer, ForeignKey("users.id"), nullable=False)
    session_id: Mapped[str] = mapped_column(String(36), nullable=False, index=True)
    
    # Сообщение пользователя
    user_message: Mapped[str] = mapped_column(Text, nullable=False)
    message_type: Mapped[str] = mapped_column(String(50), default="text")  # text, location, photo, etc.
    
    # Ответ бота
    bot_response: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    response_type: Mapped[str] = mapped_column(String(50), default="text")
    
    # Метаданные
    processing_time: Mapped[Optional[float]] = mapped_column(Float, nullable=True)  # секунды
    tokens_used: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    ai_model: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    # Оценка качества ответа
    user_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # 1-5
    user_feedback: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Контекст
    context_data: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    location_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("user_locations.id"), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Связи
    user: Mapped["User"] = relationship("User", back_populates="conversations")
    location: Mapped[Optional["UserLocation"]] = relationship("UserLocation")
    
    # Индексы
    __table_args__ = (
        Index('idx_conversation_user_time', 'user_id', 'created_at'),
        Index('idx_conversation_session', 'session_id'),
    )


class AIResponse(Base):
    """Ответы ИИ для анализа и улучшения"""
    __tablename__ = "ai_responses"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    conversation_id: Mapped[int] = mapped_column(Integer, ForeignKey("conversations.id"), nullable=False)
    
    # Параметры запроса
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    temperature: Mapped[float] = mapped_column(Float, nullable=False)
    max_tokens: Mapped[int] = mapped_column(Integer, nullable=False)
    
    # Ответ ИИ
    response_text: Mapped[str] = mapped_column(Text, nullable=False)
    response_tokens: Mapped[int] = mapped_column(Integer, nullable=False)
    processing_time: Mapped[float] = mapped_column(Float, nullable=False)
    
    # Метаданные
    api_version: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    request_id: Mapped[Optional[str]] = mapped_column(String(100), nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Связи
    conversation: Mapped["Conversation"] = relationship("Conversation")


class GeneratedImage(Base):
    """Сгенерированные изображения"""
    __tablename__ = "generated_images"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    conversation_id: Mapped[int] = mapped_column(Integer, ForeignKey("conversations.id"), nullable=False)
    
    # Параметры генерации
    prompt: Mapped[str] = mapped_column(Text, nullable=False)
    model: Mapped[str] = mapped_column(String(100), nullable=False)
    size: Mapped[str] = mapped_column(String(20), nullable=False)
    quality: Mapped[str] = mapped_column(String(20), nullable=False)
    
    # Результат
    image_url: Mapped[str] = mapped_column(String(500), nullable=False)
    image_path: Mapped[Optional[str]] = mapped_column(String(500), nullable=True)
    file_id: Mapped[Optional[str]] = mapped_column(String(200), nullable=True)  # Telegram file_id
    
    # Метаданные
    generation_time: Mapped[float] = mapped_column(Float, nullable=False)
    file_size: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Связи
    conversation: Mapped["Conversation"] = relationship("Conversation")


class AdminLog(Base):
    """Логи администратора"""
    __tablename__ = "admin_logs"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    admin_id: Mapped[int] = mapped_column(Integer, nullable=False)
    
    action: Mapped[str] = mapped_column(String(100), nullable=False)
    description: Mapped[str] = mapped_column(Text, nullable=False)
    target_user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    
    # Дополнительные данные
    metadata: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    created_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Индексы
    __table_args__ = (
        Index('idx_admin_log_time', 'created_at'),
        Index('idx_admin_log_admin', 'admin_id'),
    )


class SystemMetrics(Base):
    """Системные метрики"""
    __tablename__ = "system_metrics"
    
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    
    metric_name: Mapped[str] = mapped_column(String(100), nullable=False)
    metric_value: Mapped[float] = mapped_column(Float, nullable=False)
    metric_unit: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    
    # Контекст метрики
    context: Mapped[Optional[dict]] = mapped_column(JSON, nullable=True)
    
    recorded_at: Mapped[datetime] = mapped_column(DateTime, default=datetime.utcnow)
    
    # Индексы
    __table_args__ = (
        Index('idx_metrics_name_time', 'metric_name', 'recorded_at'),
    )