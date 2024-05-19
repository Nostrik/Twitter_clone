from pydantic import Basemodel
from datetime import datetime


class BaseTweet(Basemodel):
    id: int
    text: str
    created_at: datetime
    image_id: int


class TweetIn(BaseTweet):
    ...