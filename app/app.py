import datetime
import asyncio
import sys
import os

# import logging
# logging.basicConfig()
# logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

from typing import List
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, File, UploadFile, Header
from loguru import logger

import models
import schemas
from database import engine, async_session, Base, AsyncSession, select, selectinload, delete
from handlers import TWEETS_DATA, users_data

app = FastAPI()
logger.remove()
logger.add(sys.stderr, level="DEBUG", format="<green>{level}</green>:     <magenta>"
                                             "[ {function} ]</magenta> <yellow>{message}</yellow>", colorize=True)
tweets_data = TWEETS_DATA
DROP_FIRST = False


async def get_db() -> AsyncSession:
    """"
    Функция для получения асинхронной сессии базы данных
    """
    logger.info("Get AsyncSession")
    async with async_session() as session:
        yield session


@asynccontextmanager
async def get_db_as():
    """
    Функция для получения асинхронной сессии базы данных с использованием асинхронного контекстного менеджера
    """
    logger.info("Get AsyncSession with contextmanager")
    async with async_session() as session:
        yield session


@app.on_event("startup")
async def startup():
    global DROP_FIRST
    await asyncio.sleep(1)
    if DROP_FIRST:
        async with engine.begin() as conn:
            logger.info("Drop all tables")
            await conn.run_sync(Base.metadata.drop_all)
            logger.info("Create all tables")
            await conn.run_sync(Base.metadata.create_all)
        async with get_db_as() as session:
            await create_user(session, users_data)


@app.on_event("shutdown")
async def startup():
    async with async_session() as session:
        async with session.begin():
            await session.close()
            logger.info("Session close")
    await engine.dispose()
    logger.info("Engine dispose")


@app.get("/")
def read_root():
    return {"Hello": "FastAPI"}


async def create_user(session: AsyncSession, users_data: List):
    # db_user = models.User(
    #     username="First user",
    #     api_key="test",
    #     created_at=datetime.datetime.now(),
    # )
    # session.add(db_user)
    # await session.commit()
    # await session.refresh(db_user)
    # logger.info("Create user ")
    users = []
    for user_data in users_data:
        db_user = models.User(
            username=user_data['username'],
            api_key=user_data['api_key'],
            created_at=datetime.datetime.now(),
        )
        users.append(db_user)
    session.add_all(users)
    await session.commit()
    for user in users:
        await session.refresh(user)
    logger.info("Create users..")


@app.get("/api/users/me")
async def start_page():
    # logger.debug(f"api_key: {api_key}")
    test_user = {
        "result": "true",
        "user": {
            "id": 1,
            "name": "First user",
            "followers": []
        }
    }
    return test_user


@app.post(
    "/api/tweets",
    summary="Создание нового твита",
    description="Создает новый твит с текстом и необязательными медиафайлами"
    "Требуется действующий Api ключ для авторизации",
    response_description="Результат создания нового твита с идентификатором нового твита"
)
async def create_tweet(
        tweet: schemas.TweetCreate,
        api_key: str = Header(default=None),
):
    # if api_key != "valid_api_key":
    #     raise HTTPException(status_code=403, detail="Invalid API key")
    # Сначала находим пользователя
    async with async_session() as session:
        async with session.begin():
            # Находим юзера по id
            result = await session.execute(select(models.User).filter(models.User.api_key == api_key))
            user = result.scalars().first()
            # Извлекаем изображения по id
            existing_images = await session.execute(
                select(models.Image).filter(models.Image.id.in_(tweet.tweet_media_ids))
            )
            existing_images = existing_images.scalars().all()
            for im in existing_images:
                logger.debug(f"image.path: {im.path}")
            new_tweet = models.Tweet(
                text=tweet.tweet_data,
                created_at=datetime.datetime.now(),
                user_id=user.id,
            )
            if existing_images:
                for image in existing_images:
                    new_tweet.images.append(image)
        session.add(new_tweet)
        await session.commit()  # Здесь ID будет автоматически присвоен
        tweet_id = new_tweet.id
        logger.debug(f"tweet.tweet_media_ids: {tweet.tweet_media_ids}")
        return {"result": True, "tweet_id": tweet_id}


@app.post(
    "/api/medias",
    summary="Загрузка файлов из твита",
    description="Загрузка происходит через отправку формы"
)
async def media_upload(file: UploadFile = File(...), api_key: str = Header(default=None)):
    save_path = os.path.join("media", file.filename)
    with open(save_path, "wb") as image:
        content = await file.read()
        image.write(content)
    # TEST_DATA['image'] = save_path
    logger.debug(f"API_KEY: {api_key}")
    logger.debug(f"save_path: {save_path}")
    new_image = models.Image(
        path=save_path,
    )
    async with async_session() as session:
        async with session.begin():
            session.add(new_image)
    return {"result": True, "media_id": new_image.id}


@app.delete(
    "/api/tweets/{tweet_id}",
    summary="Удаление твита",
    description=(
        "Удаляет твит по указанному ID."
        "Проверяет, что текущий пользователь является владельцем твита"
        "Если твит не найден, возвращает ошибку 404."
        "Если текущий пользователь не является владельцем, возвращает ошибку 403"
    ),
)
async def delete_tweet(tweet_id: str,  api_key: str = Header(default=None)):
    logger.debug(f"tweet_id: {tweet_id}")
    logger.debug(f"api_key: {api_key}")
    tweet_id = int(tweet_id)
    # выбор твита по id
    async with async_session() as session:
        async with session.begin():
            stmt = select(models.Tweet).where(models.Tweet.id == tweet_id)
            result = await session.execute(stmt)
            tweet = result.scalars().one_or_none()
            if tweet:
                await session.execute(delete(models.Tweet).where(models.Tweet.id == tweet_id))
                logger.info(f"Tweet ids {tweet_id} has been delete")
    return {"result": True}


@app.post(
    "/api/tweets/{tweet_id}/likes",
    summary="Поставить лайк на твит",
    description=(
        "Позволяет пользователю поставить лайк на твит по указанному ID."
        "Если твит не найден, возвращает ошибку 404."
        "Если пользователь уже поставил лайк, возвращает сообщение об этом"
    ),
)
async def like_tweet(tweet_id: int, current_user: str):
    return {"result": True}


@app.delete(
    "/api/tweets/{tweet_id}/likes",
    summary="Убрать лайк с твита",
    description=(
        "Позволяет пользователю убрать лайк с твита по указанному ID."
        "Если твит не найден, возвращает ошибку 404."
        "Если пользователь на ставил лайк, возвращает сообщение об этом."
    ),
)
async def unlike_tweet(tweet_id: int, current_user: str):
    return {"result": True}


@app.post(
    "/api/users/{user_id}/follow",
    summary="Подписаться на пользователя",
    description=(
        "Позволяет пользователю подписаться на другого пользователя по указанному ID."
        "Если пользователь пытается подписаться на самого себя, возвращает ошибку 400."
        "Если подписка успешна, возвращает результат операции"
    ),
)
async def follow_user(user_id: str, current_user: str):
    return {"result": True}


@app.delete(
    "/api/users/{user_id}/follow",
    summary="Отписаться от пользователя",
    description=(
        "Позволяет пользователю отписаться от другого пользователя по указанному ID"
        "Если пользователь не подписан на целевого пользователя, возвращает сообщение об этом."
        "Если подписка успешна, возвращает результат операции"
    ),
)
async def unfollow_user(user_id: str, current_user: str):
    return {"result": True}


@app.get(
    "/api/tweets",
    summary="Получить ленту с твитами",
)
async def get_tweets(api_key: str = Header(default=None)):
    # logger.debug(f"api_key: {api_key}")
    global tweets_data
    ans = tweets_data
    async with async_session() as session:
        async with session.begin():
            query = (
                select(models.User)
                .options(selectinload(models.User.tweets).selectinload(models.Tweet.images))
            )
            result = await session.execute(query)
            all_users = result.scalars().all()
            for user in all_users:
                logger.debug(f"User id: {user.id}")
                logger.debug(f"User_name: {user.username}")
                for tweet in user.tweets:
                    logger.debug(f"Tweet id: {tweet.id}")
                    logger.debug(f"Tweet text: {tweet.text}")
                    for image in tweet.images:
                        logger.debug(f"Image path: {image.path}")
    tweets_data = {
        "result": "true",
        "tweets": []
    }
    for user in all_users:
        user.tweets.sort(key=lambda tweet: tweet.created_at, reverse=True)
        for tweet in user.tweets:
            tweet_entry = {
                "id": tweet.id,
                "content": tweet.text,
                "attachments": [image.path for image in tweet.images],
                "author": {
                    "id": user.id,
                    "name": user.username,
                },
                "likes": []
            }
            tweets_data["tweets"].append(tweet_entry)
    return tweets_data
