from pydantic import BaseModel
from datetime import datetime


class BaseTweet(BaseModel):
    id: int
    text: str
    created_at: datetime
    image_id: int


class TweetIn(BaseTweet):
    ...
