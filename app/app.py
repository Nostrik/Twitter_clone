import datetime
import json
import sys
import time
import os
from typing import Union
from fastapi import FastAPI, Request, Header, HTTPException, File, UploadFile
from loguru import logger
from pprint import pprint

import models
import schemas
from database import engine, session

app = FastAPI()
logger.add(sys.stdout, colorize=True)

TEST_DATA = {}
TWEETS_DATA = {
    "result": "true",
    "tweets": [
        {
            "id": 1,
            "content": "second text",
            "attachments": [
                "media/myworkdocker.jpg"
            ],
            "author": {
                "id": 1,
                "name": "second user"
            },
            "likes": []
        },
{
            "id": 2,
            "content": "first text",
            "attachments": [
            ],
            "author": {
                "id": 2,
                "name": "first user"
            },
            "likes": []
        }
    ]
}


@app.on_event("startup")
async def startup():
    time.sleep(1)
    async with engine.begin() as conn:
        await conn.run_sync(models.Base.metadata.drop_all)
        await conn.run_sync(models.Base.metadata.create_all)


@app.on_event("shutdown")
async def startup():
    await session.close()
    await engine.dispose()


@app.get("/")
def read_root():
    return {"Hello": "World"}


@app.get("/api/users/me")
async def start_page():
    test_user = {
        "result": "true",
        "user": {
            "id": 1,
            "name": "Max",
            "followers": []
        }
    }
    return test_user


# @app.post("/api/tweets")
# async def get_tweets(data: dict):
#     global TEST_DATA
#     # tweet_data = data['tweet_data']
#     # tweet_media_ids = data['tweet_media_ids']
#     # TEST_DATA['tweet_data'] = tweet_data
#     # TEST_DATA['tweet_media_ids'] = tweet_media_ids
#     new_tweet = models.Tweet(
#         text=data['tweet_data'],
#         created_at=datetime.datetime.now(),
#     )
#     await session.add(new_tweet)
#     await session.commit()
#     return {'result': True, 'tweet_id': 1}


@app.post("/api/tweets")
async def add_tweet(tweet: schemas.TweetIn):
    logger.debug(tweet)
    new_tweet = models.Tweet(**tweet.dict())
    async with session.begin():
        session.add(new_tweet)
    return {'result': True, 'tweet_id': 1}


@app.get("/api/tweets")
async def tweets():
    global TWEETS_DATA
    ans = TWEETS_DATA
    return ans


@app.post("/api/medias")
async def media_upload(file: UploadFile = File(...)):
    global TEST_DATA
    # save_path = os.path.join("media", file.filename)
    save_path = file.filename
    with open(save_path, "wb") as image:
        content = await file.read()
        image.write(content)
    TEST_DATA['image'] = save_path
    return {"filename": file.filename, "save_path": save_path}
