from sqlalchemy import Column, Integer, String, ForeignKey, DateTime
from sqlalchemy.orm import relationship
from database import Base


class Tweet(Base):
    __tablename__ = 'tweets'

    id = Column(Integer, primary_key=True, autoincrement=True)
    text = Column(String)
    created_at = Column(DateTime)
    user_id = Column(Integer)
    image_id = Column(Integer, ForeignKey('images.id'))
    image = relationship('Image', back_populates="tweet", uselist=False)


class Image(Base):
    __tablename__ = 'images'

    id = Column(Integer, primary_key=True)
    created_at = Column(DateTime)
    path = Column(String)
    tweet =relationship("Tweet", back_populates="image")
