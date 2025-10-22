"""
ORM модели для базы данных
"""

from sqlalchemy import Column, Integer, BigInteger, String, Text, Boolean, DateTime, Time, ForeignKey
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.sql import func
from sqlalchemy.orm import relationship

Base = declarative_base()


class User(Base):
    """
    Модель пользователя бота
    """
    __tablename__ = 'users'
    
    user_id = Column(BigInteger, primary_key=True, index=True, comment='Telegram User ID')
    username = Column(String(255), nullable=True, comment='Telegram username')
    first_name = Column(String(255), nullable=False, comment='Имя пользователя')
    last_name = Column(String(255), nullable=True, comment='Фамилия пользователя')
    location = Column(String(255), nullable=True, comment='Город/регион пользователя')
    created_at = Column(DateTime, default=func.now(), comment='Дата регистрации')
    last_activity = Column(DateTime, default=func.now(), onupdate=func.now(), comment='Последняя активность')
    is_blocked = Column(Boolean, default=False, comment='Заблокирован ли пользователь')
    
    # Relationships
    conversations = relationship("Conversation", back_populates="user", cascade="all, delete-orphan")
    preferences = relationship("Preference", back_populates="user", uselist=False, cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<User {self.user_id}: {self.first_name}>"


class Conversation(Base):
    """
    Модель истории разговоров
    """
    __tablename__ = 'conversations'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False, index=True)
    message = Column(Text, nullable=False, comment='Сообщение пользователя')
    response = Column(Text, nullable=False, comment='Ответ бота')
    topic = Column(String(100), nullable=True, comment='Тема разговора')
    created_at = Column(DateTime, default=func.now(), index=True, comment='Дата и время')
    
    # Relationships
    user = relationship("User", back_populates="conversations")
    
    def __repr__(self):
        return f"<Conversation {self.id}: User {self.user_id}>"


class Preference(Base):
    """
    Модель пользовательских настроек
    """
    __tablename__ = 'preferences'
    
    user_id = Column(BigInteger, ForeignKey('users.user_id', ondelete='CASCADE'), primary_key=True)
    tone = Column(String(50), default='friendly', comment='Тон ответов: serious/friendly/humorous')
    notifications_enabled = Column(Boolean, default=False, comment='Включены ли уведомления')
    notification_time = Column(Time, nullable=True, comment='Время ежедневного уведомления')
    language = Column(String(10), default='ru', comment='Язык интерфейса')
    
    # Relationships
    user = relationship("User", back_populates="preferences")
    
    def __repr__(self):
        return f"<Preference for User {self.user_id}: tone={self.tone}>"


class AdminContent(Base):
    """
    Модель контента от администраторов
    """
    __tablename__ = 'admin_content'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    content_type = Column(String(50), nullable=False, comment='Тип: news/advice/article')
    title = Column(String(255), nullable=False, comment='Заголовок')
    content = Column(Text, nullable=False, comment='Содержание')
    created_by = Column(BigInteger, nullable=False, comment='ID админа-создателя')
    created_at = Column(DateTime, default=func.now(), comment='Дата создания')
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now(), comment='Дата обновления')
    published = Column(Boolean, default=False, comment='Опубликовано ли')
    scheduled_at = Column(DateTime, nullable=True, comment='Запланированная дата публикации')
    
    def __repr__(self):
        return f"<AdminContent {self.id}: {self.title}>"


class UserStats(Base):
    """
    Модель статистики пользователя
    """
    __tablename__ = 'user_stats'
    
    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(BigInteger, ForeignKey('users.user_id', ondelete='CASCADE'), nullable=False, index=True)
    total_messages = Column(Integer, default=0, comment='Всего сообщений')
    total_sessions = Column(Integer, default=0, comment='Всего сессий')
    avg_response_time = Column(Integer, nullable=True, comment='Среднее время ответа (секунды)')
    last_test_score = Column(Integer, nullable=True, comment='Последний результат теста')
    created_at = Column(DateTime, default=func.now())
    updated_at = Column(DateTime, default=func.now(), onupdate=func.now())
    
    def __repr__(self):
        return f"<UserStats for User {self.user_id}>"
