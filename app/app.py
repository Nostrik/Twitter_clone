import json
import sys
import time
from typing import Union
from fastapi import FastAPI, Request, Header, HTTPException
from loguru import logger
from pprint import pprint

import models
from database import engine, session

app = FastAPI()
logger.add(sys.stdout, colorize=True)

TEST_DATA = {}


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
async def start_page(api_key: str=None):
    test_user = {
        "result": "true",
        "user": {
            "id": 1,
            "name": "Max",
            "followers": []
        }
    }
    return test_user


@app.post("/api/tweets")
async def get_tweets(data: dict):
    global TEST_DATA
    tweet_data = data['tweet_data']
    tweet_media_ids = data['tweet_media_ids']
    TEST_DATA['tweet_data'] = tweet_data
    TEST_DATA['tweet_media_ids'] = tweet_media_ids
    return {'result': True, 'tweet_id': 1}


@app.get("/api/tweets")
async def tweets():
    global TEST_DATA
    a = ''
    if not TEST_DATA['tweet_data']:
        a = 'none'
    ans = {
        "result": "true",
        "tweets": [
            {
                "id": 6,
                "content": a,
                "attachment": [
                    ""
                ]
            }
        ]
    }
    return ans


@app.post("/api/medias")
async def media_upload(data: dict):
    pprint(data)
