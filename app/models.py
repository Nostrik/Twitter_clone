from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, ARRAY
from sqlalchemy.orm import relationship
from database import Base


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=False)
    api_key = Column(String)
    created_at = Column(DateTime)
    tweets = relationship("Tweet", back_populates="user")  # Связь с твитом


class Tweet(Base):
    __tablename__ = 'tweets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(String)
    created_at = Column(DateTime)
    user = relationship("User", back_populates="tweets")
    images = Column(ARRAY(Integer))
    user_id = Column(Integer, ForeignKey('users.id'))  # Внешний ключ на пользователя
    # images = relationship("Image", back_populates="tweet", cascade='all, delete-orphan')  # Связь с изображениями


class Image(Base):
    __tablename__ = 'images'

    id = Column(Integer, primary_key=True)
    path = Column(String)  # Путь к картинке
    # tweet_id = Column(Integer, ForeignKey('tweets.id'))  # Внешний ключ на твит
    # tweet = relationship("Tweet", back_populates="images")  # Обратная связь с твитом
