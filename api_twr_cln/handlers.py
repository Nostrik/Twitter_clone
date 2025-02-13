from datetime import datetime
from api_twr_cln.models import User, Tweet, Like, Subscription
from api_twr_cln.database.base import (
    engine,
    async_session,
    Base,
    AsyncSession,
    select,
    selectinload,
    delete,
    desc,
    joinedload,
)

users_data = [
    {"username": "First user", "api_key": "test"},
    {"username": "Second user", "api_key": "test2"},
    {"username": "Third user", "api_key": "test3"},
]


async def create_user_with_api_key(api_key: str, username: str):
    async with async_session as session:
        async with session.begin():
            db_user = User(
                username=username, api_key=api_key, created_at=datetime.now()
            )
            session.add(db_user)
            await session.commit()
            await session.refresh(db_user)
            return db_user


async def get_user_by_api_key(api_key: str, session: AsyncSession = None):
    result = await session.execute(select(User).filter(User.api_key == api_key))
    user = result.scalars().first()
    return user


async def get_user_by_id(user_id: str, session: AsyncSession = None):
    user_id = int(user_id)
    result = await session.execute(select(User).filter(User.id == user_id))
    user = result.scalars().first()
    return user


async def get_tweet_by_id(tweet_id: str, session: AsyncSession = None):
    tweet_id = int(tweet_id)
    result = await session.execute(select(Tweet).filter(Tweet.id == tweet_id))
    tweet = result.scalars().first()
    return tweet


async def get_tweet_by_id_with_likes(tweet_id: str, session: AsyncSession = None):
    tweet_id = int(tweet_id)
    result = await session.execute(
        select(Tweet).options(selectinload(Tweet.likes)).filter(Tweet.id == tweet_id)
    )
    tweet = result.scalars().first()
    return tweet


async def get_subscription_by_follower_id_and_followed_id(
    follower_id: str, followed_id: str, session: AsyncSession = None
):
    follower_id = int(follower_id)
    followed_id = int(followed_id)
    result = await session.execute(
        select(Subscription).filter_by(follower_id=follower_id, followed_id=followed_id)
    )
    subscription = result.scalars().first()
    return subscription


async def get_tweet_by_id_with_likes_and_users(
    tweet_id: str, session: AsyncSession = None
):
    tweet_id = int(tweet_id)
    result = await session.execute(
        select(Tweet)
        .options(
            selectinload(Tweet.user), selectinload(Tweet.likes).selectinload(Like.user)
        )
        .filter(Tweet.id == tweet_id)
    )
    tweet = result.scalars().first()
    return tweet


async def get_tweet_by_id_with_likes_users_image(
    tweet_id: str, session: AsyncSession = None
):
    tweet_id = int(tweet_id)
    result = await session.execute(
        select(Tweet)
        .options(
            selectinload(Tweet.user), selectinload(Tweet.likes).selectinload(Like.user),
            selectinload(Tweet.images)
        )
        .filter(Tweet.id == tweet_id)
    )
    tweet = result.scalars().first()
    return tweet


async def delete_like_for_tweet(like: Like, session: AsyncSession = None):
    # async with async_session() as session:
    #     async with session.begin():
    await session.delete(like)
    await session.commit()
    return True


async def delete_like_for_tweet_by_user_id(
    tweet_id: str, user_id: int, session: AsyncSession = None
):
    tweet_id = int(tweet_id)
    result = await session.execute(
        select(Like).filter(Like.tweet_id == tweet_id, Like.user_id == user_id)
    )
    like = result.scalars().first()
    if like:
        await session.delete(like)
        await session.commit()
        return True
    else:
        return False


async def delete_tweet_by_id(tweet_id: str, session: AsyncSession = None):
    tweet_id = int(tweet_id)
    await session.execute(delete(Tweet).where(Tweet.id == tweet_id))
    await session.commit()
    return True


async def create_like(user: User, tweet: Tweet, session: AsyncSession = None):
    new_like = Like(user_id=user.id, tweet_id=tweet.id)
    session.add(new_like)
    await session.commit()
    return new_like


async def create_subscription(follower_id, followed_id, session: AsyncSession = None):
    new_subscription = Subscription(
        follower_id=follower_id,
        followed_id=followed_id,
    )
    session.add(new_subscription)
    await session.commit()
    return new_subscription


async def delete_subscription(follower_id, followed_id, session: AsyncSession = None):
    pass


async def get_all_tweets_with_user_images_likes_ordered_by_created_at_desc(
    session: AsyncSession = None,
):
    result = await session.execute(
        select(Tweet)
        .options(
            selectinload(Tweet.user),
            selectinload(Tweet.images),
            selectinload(Tweet.likes),
        )
        .order_by(Tweet.created_at.desc())
    )
    tweets = result.scalars().all()
    return tweets
