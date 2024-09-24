from sqlalchemy import Column, Integer, String, ForeignKey, DateTime, ARRAY
from sqlalchemy.orm import relationship
from api_twr_cln.database.base import Base


class User(Base):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True)
    username = Column(String, nullable=False)
    api_key = Column(String)
    created_at = Column(DateTime)
    tweets = relationship("Tweet", back_populates="user")  # Связь с твитом
    # followers = relationship("Subscription",
    #                         foreign_keys='Subscription.followed_id',
    #                         backref="followed_user",
    #                         cascade='all, delete-orphan')
    # following = relationship("Subscription",
    #                          foreign_keys='Subscription.follower_id',
    #                          backref="follower_user",
    #                          cascade='all, delete-orphan')
    followers = relationship("Subscription",
                            foreign_keys='Subscription.followed_id',
                            back_populates="followed")  # Здесь нужно back_populates
    following = relationship("Subscription",
                             foreign_keys='Subscription.follower_id',
                             back_populates="follower")  # Также сюда
    likes = relationship('Like', back_populates='user')


class Subscription(Base):
    __tablename__ = 'subscriptions'

    id = Column(Integer, primary_key=True)
    follower_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'))
    followed_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'))
    follower = relationship("User", foreign_keys=[follower_id], back_populates="following")
    followed = relationship("User", foreign_keys=[followed_id], back_populates="followers")


class Like(Base):
    __tablename__ = 'likes'

    id = Column(Integer, primary_key=True)
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False)
    tweet_id = Column(Integer, ForeignKey('tweets.id'), nullable=False)
    user = relationship('User', back_populates="likes")
    tweet = relationship('Tweet', back_populates="likes")


class Tweet(Base):
    __tablename__ = 'tweets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(String)
    created_at = Column(DateTime)
    user = relationship("User", back_populates="tweets")
    images = relationship("Image", back_populates="tweet", cascade='all, delete-orphan')
    user_id = Column(Integer, ForeignKey('users.id'))  # Внешний ключ на пользователя
    likes = relationship('Like', back_populates='tweet', cascade='all, delete-orphan')


class Image(Base):
    __tablename__ = 'images'

    id = Column(Integer, primary_key=True)
    path = Column(String)  # Путь к картинке
    tweet_id = Column(Integer, ForeignKey('tweets.id', ondelete='CASCADE'))
    tweet = relationship("Tweet", back_populates="images")
