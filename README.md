# my-fastapi-project

Два микросервиса на FastAPI с хранением данных в SQLite, упакованные в Docker.

- `todo_app` - ToDo-сервис (CRUD для задач)
- `shorturl_app` - сервис сокращения ссылок

Документация (Swagger) доступна у каждого сервиса по адресу `/docs`.

## Запуск через Docker

Сборка образов:

```bash
docker build -t todo-service todo_app/
docker build -t shorturl-service shorturl_app/
```

Создание томов:

```bash
docker volume create todo_data
docker volume create shorturl_data
```

Запуск:

```bash
docker run -d -p 8000:80 -v todo_data:/app/data --name todo todo-service
docker run -d -p 8001:80 -v shorturl_data:/app/data --name shorturl shorturl-service
```

- ToDo: http://localhost:8000/docs
- Short URL: http://localhost:8001/docs

## Запуск образов с Docker Hub

```bash
docker run -d -p 8000:80 -v todo_data:/app/data <ваш_логин_hub>/todo-service:latest
docker run -d -p 8001:80 -v shorturl_data:/app/data <ваш_логин_hub>/shorturl-service:latest
```

## Локальный запуск без Docker

Требуется Python 3.10+.

```bash
cd todo_app
pip install -r requirements.txt
uvicorn main:app --port 8000
```

```bash
cd shorturl_app
pip install -r requirements.txt
uvicorn main:app --port 8001
```

## Эндпоинты

**ToDo:** `POST /items`, `GET /items`, `GET /items/{item_id}`, `PUT /items/{item_id}`, `DELETE /items/{item_id}`

**Short URL:** `POST /shorten`, `GET /{short_id}`, `GET /stats/{short_id}`

## Хранение данных

Базы SQLite лежат в `/app/data` внутри контейнера, эта папка подключается как именованный том, поэтому данные сохраняются после перезапуска контейнера.