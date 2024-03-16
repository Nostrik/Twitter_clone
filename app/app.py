from typing import Union
from fastapi import FastAPI, Request, Header, HTTPException

app = FastAPI()
app2 = 0


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/items/{item_id}")
def read_item(item_id: int, q: Union[str, None] = None):
    return {"item_id": item_id, "q": q}


@app.get("/api/users/me")
async def start_page(api_key: str=None):
    print(api_key)
    return {"tweet_data": "tweet_request.tweet_data", "tweet_media_ids": "tweet_request.tweet_media_ids"}
