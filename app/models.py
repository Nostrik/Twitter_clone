from sqlalchemy import Column, Integer, String, ForeignKey
from sqlalchemy.orm import relationship
from database import Base


class Tweet(Base):
    __tablename__ = 'tweets'

    id = Column(Integer, primary_key=True)
    text = Column(String)
    image_id = Column(Integer, ForeignKey('images.id'))
    image = relationship('Image', back_populates="tweet", uselist=False)


class Image(Base):
    __tablename__ = 'images'

    id = Column(Integer, primary_key=True)
    path = Column(String)
    tweet =relationship("Tweet", back_populates="image")
