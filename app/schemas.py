from pydantic import BaseModel
from datetime import datetime
from typing import List


class BaseTweet(BaseModel):
    id: int
    text: str
    created_at: datetime
    image_id: int


class TweetIn(BaseModel):
    tweet_data: str
    tweet_media_ids: List
