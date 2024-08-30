from pydantic import BaseModel
from datetime import datetime
from typing import List, Optional


class BaseTweet(BaseModel):
    id: int
    text: str
    created_at: datetime
    image_id: int


class TweetIn(BaseTweet):
    ...


class TweetCreate(BaseModel):
    tweet_data: str
    tweet_media_ids: Optional[List[int]] = None


class UserCreate(BaseModel):
    username: str
    created_at: datetime = None
