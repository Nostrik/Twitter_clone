from models import Tweet

users_data = [
    {"username": "First user", "api_key": "test"},
    {"username": "Second user", "api_key": "test2"},
    {"username": "Third user", "api_key": "test3"},
]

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

# Пример базы данных твитов
tweets_db = [
    Tweet(id=1, user_id=1, text="Hello World!"),
    Tweet(id=2, user_id=2, text="FastAPI is great!"),
]
