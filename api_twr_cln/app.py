import datetime
import asyncio
import sys
import os

from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from fastapi import Request

# import logging
# logging.basicConfig()
# logging.getLogger('sqlalchemy.engine').setLevel(logging.INFO)

from typing import List
from contextlib import asynccontextmanager
from fastapi import FastAPI, Depends, HTTPException, File, UploadFile, Header
from loguru import logger

sys.path.insert(0, '..')

from api_twr_cln.schemas import TweetCreate
from api_twr_cln.models import User, Tweet, Subscription, Image, Like
from api_twr_cln.database.base import engine, async_session, Base, AsyncSession, select, selectinload, joinedload
from api_twr_cln.handlers import (TWEETS_DATA, users_data, get_user_by_api_key, get_tweet_by_id, create_like,
                                  delete_tweet_by_id, get_tweet_by_id_with_likes, delete_like_for_tweet,
                                  delete_like_for_tweet_by_user_id, get_tweet_by_id_with_likes_and_users,
                                  get_user_by_id, get_subscription_by_follower_id_and_followed_id,
                                  get_all_tweets_with_user_images_likes_ordered_by_created_at_desc)

logger.remove()
logger.add(sys.stderr, level="DEBUG", format="<green>{level}</green>:     <magenta>"
                                             "[ {function} ]</magenta> <yellow>{message}</yellow>", colorize=True)
tweets_data = TWEETS_DATA
DROP_FIRST = False
# logger.info(sys.path)


async def get_db() -> AsyncSession:
    """"
    Функция для получения асинхронной сессии базы данных
    """
    logger.info("Get Original AsyncSession")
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


@asynccontextmanager
async def lifespan(app: FastAPI):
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
    yield
    async with async_session() as session:
        async with session.begin():
            await session.close()
            logger.info("Session close")
    await engine.dispose()
    logger.info("Engine dispose")


app = FastAPI(lifespan=lifespan, title="Twitter clone", description="twitter clone app")


@app.get("/")
def read_root():
    return {"Hello": "FastAPI"}


async def create_user(session: AsyncSession, users_data: List):
    users = []
    for user_data in users_data:
        db_user = User(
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
async def start_page(
        api_key: str = Header(default=None),
        _session: AsyncSession = Depends(get_db),
):
    logger.debug(f"api_key: {api_key}")
    # async with async_session() as session:
    #     async with session.begin():
    result = await _session.execute(
        select(User)
        .filter(User.api_key == api_key)
        .options(joinedload(User.followers).joinedload(Subscription.follower)))
    user = result.scalars().first()
    if user:
        followers_list = [{"id": follower.follower.id, "username": follower.follower.username}
                          for follower in user.followers]
        answer = {
            "result": True,
            "user": {
                "id": user.id,
                "name": user.username,
                "folowers": followers_list,
            }
        }
        return answer
    logger.error("Invalid API_KEY for Users")
    # return {"result": False, "error_type": "Authentication", "error_message": "api_key not found"}


@app.exception_handler(RequestValidationError)
async def validation_exception_handler(request: Request, exc: RequestValidationError):
    logger.error(f"Validation error: {exc}")
    logger.debug(f"Validation error: {exc.errors()}")
    return JSONResponse(
        status_code=400,
        content={"detail": exc.errors()},
    )


@app.get("/api/users/{id}")
async def get_profile_by_id(id: int):
    async with async_session() as session:
        async with session.begin():
            result = await session.execute(
                select(User)
                .filter(User.id == id)
                .options(
                    selectinload(User.followers).selectinload(Subscription.follower),
                    selectinload(User.following).selectinload(Subscription.followed)
                )
            )
            user = result.scalars().first()
    followers_list = []
    following_list = []
    if user:
        followers_list = [{"id": follower.follower.id, "username": follower.follower.username}
                          for follower in user.followers]
        following_list = [{"id": following.followed.id, "username": following.followed.username}
                          for following in user.following]
    answer = {
        "result": True,
        "user": {
            "id": user.id,
            "name": user.username,
            "followers": followers_list,
            "following": following_list,
        }
    }
    return answer


@app.post(
    "/api/tweets",
    summary="Создание нового твита",
    description="Создает новый твит с текстом и необязательными медиафайлами"
    "Требуется действующий Api ключ для авторизации",
    response_description="Результат создания нового твита с идентификатором нового твита"
)
async def create_tweet(
        tweet: TweetCreate,
        api_key: str = Header(default=None),
        _session: AsyncSession = Depends(get_db)
):
    # if api_key != "valid_api_key":
    #     raise HTTPException(status_code=403, detail="Invalid API key")
    # Сначала находим пользователя
    logger.debug(f"api_key: {api_key}")
    logger.debug(f"tweet.tweet_data: {tweet.tweet_data}")
    logger.debug(f"tweet.tweet_media_ids: {tweet.tweet_media_ids}")
    # async with async_session() as session:
    #     async with session.begin():
        # Находим юзера по id
    result = await _session.execute(select(User).filter(User.api_key == api_key))
    user = result.scalars().first()
    logger.debug(f"user: {user}")
    # Извлекаем изображения по id
    existing_images = await _session.execute(
        select(Image).filter(Image.id.in_(tweet.tweet_media_ids))
    )
    existing_images = existing_images.scalars().all()
    logger.debug(f"existing_images: {existing_images}")
    for im in existing_images:
        logger.debug(f"image.path: {im.path}")
    new_tweet = Tweet(
        text=tweet.tweet_data,
        created_at=datetime.datetime.now(),
        user_id=user.id,
    )
    if existing_images:
        for image in existing_images:
            new_tweet.images.append(image)
    _session.add(new_tweet)
    await _session.commit()  # Здесь ID будет автоматически присвоен
    tweet_id = new_tweet.id
    logger.debug(f"tweet.tweet_media_ids: {tweet.tweet_media_ids}")
    return {"result": True, "tweet_id": tweet_id}


@app.post(
    "/api/medias",
    summary="Загрузка файлов из твита",
    description="Загрузка происходит через отправку формы"
)
async def media_upload(
        file: UploadFile = File(...), api_key: str = Header(default=None), _session: AsyncSession = Depends(get_db)
):
    save_path = os.path.join("media", file.filename)
    logger.debug(f"file.filename: {file.filename}")
    logger.debug(f"save_path: {save_path}")
    logger.debug(f"api_key: {api_key}")
    with open(save_path, "wb") as image:
        content = await file.read()
        image.write(content)
    logger.debug(f"API_KEY: {api_key}")
    logger.debug(f"save_path: {save_path}")
    new_image = Image(
        path=save_path,
    )
    # async with async_session() as session:
    #     async with session.begin():
    _session.add(new_image)
    return {"result": True, "media_id": new_image.id}


# @app.middleware("http")
# async def log_requests(request: Request, call_next):
#     logger.info(f"{request.method} {request.url}")
#     response = await call_next(request)
#     logger.info(f"{response.status_code}")
#     logger.debug(f"response.headers: {response.headers}")
#     return response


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
async def delete_tweet(tweet_id: str,  api_key: str = Header(default=None), _session: AsyncSession = Depends(get_db)):
    logger.debug(f"tweet_id: {tweet_id}")
    logger.debug(f"api_key: {api_key}")
    tweet = await get_tweet_by_id_with_likes(tweet_id, session=_session)
    logger.debug("BreakPoint")
    if tweet:
        if tweet.likes:
            logger.debug(f'LIKES FOUND')
            async with async_session() as session:
                async with session.begin():
                    for like in tweet.likes:
                        await delete_like_for_tweet(like)
        await delete_tweet_by_id(tweet_id, session=_session)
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
async def like_tweet(tweet_id: str,  api_key: str = Header(default=None), _session: AsyncSession = Depends(get_db)):
    logger.debug(f"tweet_id: {tweet_id}, api_key: {api_key}")
    user = await get_user_by_api_key(api_key, session=_session)
    logger.debug(f"user: {user}")
    tweet_with_likes_and_user = await get_tweet_by_id_with_likes_and_users(tweet_id, session=_session)
    logger.debug(f"tweet_with_likes_and_user: {tweet_with_likes_and_user}")
    if tweet_with_likes_and_user.user.id == user.id:
        return {"result": False}
    if tweet_with_likes_and_user.likes:
        for like in tweet_with_likes_and_user.likes:
            if like.user.api_key == api_key:
                await delete_like_for_tweet_by_user_id(tweet_id, user.id, session=_session)
                return {"result": True}
    await create_like(user, tweet_with_likes_and_user)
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
async def unlike_tweet(tweet_id: str,  api_key: str = Header(default=None), _session: AsyncSession = Depends(get_db)):
    user = await get_user_by_api_key(api_key, session=_session)
    tweet = await get_tweet_by_id(tweet_id, session=_session)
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
async def follow_user(user_id: str, api_key: str = Header(default=None), _session: AsyncSession = Depends(get_db)):
    logger.debug(f"user_id: {user_id}")
    logger.debug(f"api_key: {api_key}")
    # user_id = int(user_id)
    # async with async_session() as session:
    #     async with session.begin():
    #         query_user = await session.execute(select(User).filter(User.api_key == api_key))
    #         current_user = query_user.scalars().first()
    #         query_follow_user = await session.execute(select(User).filter(User.id == user_id))
    #         user_follow = query_follow_user.scalars().first()
    #         new_subs = Subscription(
    #             follower_id=current_user.id,
    #             followed_id=user_follow.id,
    #         )
    #         session.add(new_subs)

    # user_id = str(user_id)
    current_user = await get_user_by_api_key(api_key, session=_session)
    user_follow = await get_user_by_id(user_id, session=_session)
    new_subs = Subscription(
        follower_id=current_user.id,
        followed_id=user_follow.id,
    )
    _session.add(new_subs)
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
async def unfollow_user(user_id: str, api_key: str = Header(default=None), _session: AsyncSession = Depends(get_db)):
    logger.debug(f"user_id: {user_id}")
    logger.debug(f"api_key: {api_key}")
    # user_id = int(user_id)
    # async with async_session() as session:
    #     async with session.begin():
    #         query_user = await session.execute(select(User).filter(User.api_key == api_key))
    #         current_user = query_user.scalars().first()
    #         query_follow_user = await session.execute(select(User).filter(User.id == user_id))
    #         user_follow = query_follow_user.scalars().first()
    #
    #         subscription = await session.execute(
    #             select(Subscription).filter_by(follower_id=current_user.id, followed_id=user_follow.id)
    #         )
    #         subscription_instance = subscription.scalars().first()
    #
    #         if subscription_instance:
    #             logger.debug(f"catch subscription")
    #             await session.delete(subscription_instance)
    #             logger.info(f"subscription delete")
    #         else:
    #             logger.info(f"subscription NOT FOUND")
    #
    # user_id = str(user_id)
    current_user = await get_user_by_api_key(api_key, session=_session)
    user_follow = await get_user_by_id(user_id, session=_session)
    subscription = await get_subscription_by_follower_id_and_followed_id(
        current_user.id, user_follow.id, session=_session
    )

    return {"result": True}


@app.get(
    "/api/tweets",
    summary="Получить ленту с твитами",
)
async def get_tweets(api_key: str = Header(default=None), _session: AsyncSession = Depends(get_db)):
    # logger.debug(f"api_key: {api_key}")
    auth_user = await get_user_by_api_key(api_key, session=_session)

    if auth_user:
        # async with async_session() as session:
        #     async with session.begin():
        #         query = (
        #             select(Tweet).options(selectinload(Tweet.user)
        #                                          ,selectinload(Tweet.images)
        #                                          ,selectinload(Tweet.likes))
        #             .order_by(Tweet.created_at.desc())
        #         )
        #         result = await session.execute(query)
        #         all_tweets = result.scalars().all()
        all_tweets = await get_all_tweets_with_user_images_likes_ordered_by_created_at_desc(session=_session)
        tweets_data = {
            "result": True,
            "tweets": []
        }
        for tweet in all_tweets:
            tweet_entry = {
                "id": tweet.id,
                "content": tweet.text,
                "attachments": [image.path for image in tweet.images],
                "author": {
                    "id": tweet.user.id,
                    "name": tweet.user.username,
                },
                "likes": [{"user_id:": like.user_id, "name": tweet.user.username} for like in tweet.likes]
            }
            tweets_data["tweets"].append(tweet_entry)
        return tweets_data
    return {"result": False, "error_type": "auth_error", "error_message": "Authorization error"}


# endpoints with async_session


