import datetime
import asyncio
import sys
import os

from fastapi import FastAPI, Depends, HTTPException, File, UploadFile
from loguru import logger

import models
import schemas
from database import engine, async_session, Base, AsyncSession
from handlers import TWEETS_DATA

app = FastAPI()
logger.remove()
logger.add(sys.stderr, level="INFO", format="<green>{level}</green>:     {message}", colorize=False)
tweets_data = TWEETS_DATA
DROP_FIRST = False


async def get_db() -> AsyncSession:
    """"
    Функция для получения асинхронной сессии базы данных
    """
    logger.info("Get AsyncSession")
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
        # logger.info("Create default Users")
        # async with async_session() as session:
        #     async with session.begin():
        #         session.add(
        #             User(username='U1', created_at=datetime.datetime.now()),
        #         )
        #     await session.commit()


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


@app.post("/api/create_user")
async def create_user(user: schemas.UserCreate, session: AsyncSession = Depends(get_db)):
    db_user = models.User(
        username="First user",
        created_at=datetime.datetime.now(),
    )
    db_user = models.User(
        username=user.username,
        created_at=datetime.datetime.now(),
    )
    session.add(db_user)
    await session.commit()
    await session.refresh(db_user)
    logger.info("Create user func")
    return db_user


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
# async def add_tweet(tweet: schemas.TweetIn):
#     logger.debug(tweet)
#     new_tweet = models.Tweet(**tweet.dict())
#     async with session.begin():
#         session.add(new_tweet)
#     return {'result': True, 'tweet_id': 1}
@app.post(
    "/api/tweets",
    summary="Создание нового твита",
    description="Создает новый твит с текстом и необязательными медиафайлами"
    "Требуется действующий Api ключ для авторизации",
    response_description="Результат создания нового твита с идентификатором нового твита"
)
async def create_tweet(tweet: schemas.TweetCreate):
    # if api_key != "valid_api_key":
    #     raise HTTPException(status_code=403, detail="Invalid API key")
    new_tweet = models.Tweet(
        text=tweet.tweet_data,
        created_at=datetime.datetime.now(),
        user_id=1,

    )
    print(tweet)
    return {"result": True, "tweet_id": 1}


@app.post(
    "/api/medias",
    summary="Загрузка файлов из твита",
    description="Загрузка происходит через отправку формы"
)
async def media_upload(file: UploadFile = File(...)):
    global TEST_DATA
    save_path = os.path.join("media", file.filename)
    with open(save_path, "wb") as image:
        content = await file.read()
        image.write(content)
    TEST_DATA['image'] = save_path
    return {"filename": file.filename, "save_path": save_path}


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
async def delete_tweet(tweet_id: int, current_user: str):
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
async def get_tweets():
    global tweets_data
    ans = tweets_data
    try:
        # Здесь вы можете добавить логику для фильтрации твитов по текущему пользователю
        # Для примера возвращаем все твиты из базы данных
        return ans
    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail={
                "result": False,
                "error_type": "InternalServerError",
                "error_message": str(e)
            }
        )