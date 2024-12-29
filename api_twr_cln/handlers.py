from datetime import datetime
from api_twr_cln.models import User, Tweet, Like
from api_twr_cln.database.base import engine, async_session, Base, AsyncSession, select, selectinload, delete, desc, joinedload

users_data = [
    {"username": "First user", "api_key": "test"},
    {"username": "Second user", "api_key": "test2"},
    {"username": "Third user", "api_key": "test3"},
]


async def create_user_with_api_key(api_key: str, username: str):
    async with async_session as session:
        async with session.begin():
            db_user = User(username=username, api_key=api_key, created_at=datetime.now())
            session.add(db_user)
            await session.commit()
            await session.refresh(db_user)
            return db_user


# async def get_user_by_api_key(api_key: str):
#     async with async_session() as session:
#         async with session.begin():
#             result = await session.execute(select(User).filter(User.api_key == api_key))
#             user = result.scalars().first()
#             return user
async def get_user_by_api_key(api_key: str, session: AsyncSession = None):
    result = await session.execute(select(User).filter(User.api_key == api_key))
    user = result.scalars().first()
    return user


async def get_tweet_by_id(tweet_id: str, session: AsyncSession = None):
    tweet_id = int(tweet_id)
    result = await session.execute(select(Tweet).filter(Tweet.id == tweet_id))
    tweet = result.scalars().first()
    return tweet


# async def get_tweet_by_id_with_likes(tweet_id: str, session: AsyncSession = None):
#     tweet_id = int(tweet_id)
#     async with session as sess:
#         async with sess.begin():
#             result = await sess.execute(select(Tweet).options(selectinload(Tweet.likes))
#                                            .filter(Tweet.id == tweet_id)
#                                            )
#             tweet = result.scalars().first()
#             return tweet
async def get_tweet_by_id_with_likes(tweet_id: str, session: AsyncSession = None):
    tweet_id = int(tweet_id)
    result = await session.execute(select(Tweet).options(selectinload(Tweet.likes))
                                   .filter(Tweet.id == tweet_id)
                                   )
    tweet = result.scalars().first()
    return tweet


# async def get_tweet_by_id_with_likes_and_users(tweet_id: str):
#     tweet_id = int(tweet_id)
#     async with async_session() as session:
#         async with session.begin():
#             # result = await session.execute(select(Tweet)
#             #                                .options(selectinload(Tweet.likes),
#             #                                         selectinload(Tweet.user))
#             #                                .filter(Tweet.id == tweet_id)
#             #                                )
#             result = await session.execute(
#                 select(Tweet)
#                 .options(
#                     selectinload(Tweet.user),
#                     selectinload(Tweet.likes).selectinload(Like.user)
#                 )
#                 .filter(Tweet.id == tweet_id)
#             )
#             tweet = result.scalars().first()
#             return tweet
async def get_tweet_by_id_with_likes_and_users(tweet_id: str, session: AsyncSession = None):
    tweet_id = int(tweet_id)
    result = await session.execute(
        select(Tweet)
        .options(
            selectinload(Tweet.user),
            selectinload(Tweet.likes).selectinload(Like.user)
        )
        .filter(Tweet.id == tweet_id)
    )
    tweet = result.scalars().first()
    return tweet


async def delete_like_for_tweet(like: Like):
    async with async_session() as session:
        async with session.begin():
            await session.delete(like)
            return True


# async def delete_like_for_tweet_by_user_id(tweet_id: str, user_id: int):
#     tweet_id = int(tweet_id)
#     async with async_session() as session:
#         async with session.begin():
#             result = await session.execute(select(Like).filter(Like.tweet_id == tweet_id, Like.user_id == user_id))
#             like = result.scalars().first()
#             if like:
#                 await session.delete(like)
#                 return True
#             else:
#                 return False
async def delete_like_for_tweet_by_user_id(tweet_id: str, user_id: int, session: AsyncSession = None):
    tweet_id = int(tweet_id)
    result = await session.execute(select(Like).filter(Like.tweet_id == tweet_id, Like.user_id == user_id))
    like = result.scalars().first()
    if like:
        await session.delete(like)
        return True
    else:
        return False


async def delete_tweet_by_id(tweet_id: str, session: AsyncSession = None):
    tweet_id = int(tweet_id)
    await session.execute(delete(Tweet).where(Tweet.id == tweet_id))
    await session.commit()
    return True


async def create_like(user: User, tweet: Tweet):
    async with async_session() as session:
        async with session.begin():
            new_like = Like(
                user_id=user.id,
                tweet_id=tweet.id,
            )
            session.add(new_like)
            return new_like


async def delete_llike():
    pass


# GET /api/tweets
TWEETS_DATA = {
    "result": "true",
    "tweets": [
        {
            "id": 1,
            "content": "second text",
            "attachments": [
                "media/cat_1-min.jpg"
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
                "media/cat_2-min.jpg"
            ],
            "author": {
                "id": 2,
                "name": "first user"
            },
            "likes": []
        },
{
            "id": 3,
            "content": "third text",
            "attachments": [
                "media/cat_3-min.jpg"
            ],
            "author": {
                "id": 3,
                "name": "third user"
            },
            "likes": []
        }
    ]
}

api_tweets_ans_1 = {
    "result": True,
    "tweet_id": 1,
}

api_medias_2 = {
    "result": True,
    "media_id": 1,
}

api_tweets_id_3 = {
    "result": True,
}

api_tweets_id_likes = {
    "result": True,
}

api_tweets_id_likes_4 = {
    "result": True,
}

api_users_id_follow_5 = {
    "result": True,
}

api_users_id_follow_6 = {
    "result": True,
}

api_users_me_8 = {
    "result": True,
    "user": {
        "id": 1,
        "name": "str",
        "folowers": [
            {
                "id": "int",
                "name": "str"
            },
        ],
        "folowing": [
            {
                "id": "int",
                "name": "str"
            },
        ]
    }
}

api_users_id_9 = {
    "result": True,
    "user": {
        "id": "int",
        "name": "str",
        "folowers": [
            {
                "id": "int",
                "name": "str"
            }
        ],
        "folowing": [
            {
                "id": "int",
                "name": "str"
            }
        ]
    }
}
