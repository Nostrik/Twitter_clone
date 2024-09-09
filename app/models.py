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
    # following = relationship("Subscription",
    #                          foreign_keys='Subscription.follower_id',
    #                          backref="follower",
    #                          cascade='all, delete-orphan')
    # follower = relationship("Subscription",
    #                         foreign_keys='Subscription.followed_id',
    #                         backref="followed",
    #                         cascade='all, delete-orphan')


# class Subscription(Base):
#     __tablename__ = 'subscriptions'
#
#     id = Column(Integer, primary_key=True)
#     follower_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
#     followed_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False)
#     follower = relationship("User", foreign_keys=[follower_id], back_populates="following")
#     followed = relationship("User", foreign_keys=[followed_id], back_populates="follower")


class Tweet(Base):
    __tablename__ = 'tweets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(String)
    created_at = Column(DateTime)
    user = relationship("User", back_populates="tweets")
    # images = Column(ARRAY(Integer))
    images = relationship("Image", back_populates="tweet", cascade='all, delete-orphan')
    user_id = Column(Integer, ForeignKey('users.id'))  # Внешний ключ на пользователя


class Image(Base):
    __tablename__ = 'images'

    id = Column(Integer, primary_key=True)
    path = Column(String)  # Путь к картинке
    tweet_id = Column(Integer, ForeignKey('tweets.id', ondelete='CASCADE'))
    tweet = relationship("Tweet", back_populates="images")
