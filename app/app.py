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
    # logger.debug("CHECK LOGS")
    # return {"tweet_data": "tweet_request.tweet_data", "tweet_media_ids": "tweet_request.tweet_media_ids"}
    return test_user


@app.post("/api/tweets")
async def get_tweets(data: dict):
    tweet_data = data['tweet_data']
    tweet_media_ids = data['tweet_media_ids']
    print(data)
    return {'result': True, 'tweet_id': 1}


@app.get("/api/tweets")
async def tweets():
    return {'tweet_data': 'Hello'}
