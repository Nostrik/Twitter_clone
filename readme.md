# 🐦 Twitter Clone API

Этот проект — API для социальной сети, вдохновленной Twitter.  
Реализован с использованием **FastAPI**, **SQLAlchemy (async)** и **PostgreSQL**.  

---

## 🚀 Возможности

- Регистрация пользователей (через сиды при старте)
- Авторизация с помощью `api_key`
- Публикация твитов (с медиафайлами или без)
- Удаление твитов (только автором)
- Лайки и дизлайки твитов
- Подписки и отписки между пользователями
- Получение ленты твитов (с авторами, лайками и медиа)

---

## 🛠️ Технологии

- [FastAPI](https://fastapi.tiangolo.com/) — веб-фреймворк
- [SQLAlchemy Async ORM](https://docs.sqlalchemy.org/en/20/orm/extensions/asyncio.html) — асинхронная работа с БД
- [Alembic](https://alembic.sqlalchemy.org/) (опционально) — миграции
- [Loguru](https://github.com/Delgan/loguru) — логирование
- [PostgreSQL](https://www.postgresql.org/) — база данных

---

## 📦 Установка и запуск

1. Клонируем репозиторий:
   ```bash
   git clone https://github.com/your-username/twitter-clone-api.git
   cd twitter-clone-api
