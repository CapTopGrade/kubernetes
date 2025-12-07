# Two-container demo (API + Postgres)

Демонстрация сети из двух Docker-контейнеров: входная точка на Flask запрашивает данные из Postgres. Данные сохраняются между перезапусками благодаря volume `db_data`.

## Структура
- `app/` — Flask API, подключается к БД и отдает `GET /contacts`.
- `db/` — образ Postgres с первоначальным дампом `init-db.sql`.
- `docker-compose.yml` — сборка и запуск двух сервисов, проброс портов 8000 (API) и 5432 (DB).

## Быстрый старт
```bash
# Сборка и запуск
docker compose up --build -d

# Проверка, что API доступен
curl http://localhost:8000/contacts

# Логи API
docker compose logs -f app

# Остановка, данные остаются (volume db_data)
docker compose down
```

Повторный запуск `docker compose up -d` использует те же данные в `db_data`. Чтобы сбросить БД и volume:
```bash
docker compose down -v
```

## Проверка персистентности
1. Запустите стек: `docker compose up --build -d`
2. Вставьте новую запись (пример):  
   `docker compose exec db psql -U cloud -d contacts -c "INSERT INTO contacts (name, email, city) VALUES ('New User','new@example.com','Berlin');"`
3. Остановите сервисы: `docker compose down`
4. Поднимите снова: `docker compose up -d`
5. Запросите данные: `curl http://localhost:8000/contacts` — новая запись останется.

## Docker Hub (шаблон ссылок)
После `docker login` можно запушить собранные образы:
```bash
docker compose build
docker tag cloud-hw-app:latest <your-dockerhub-username>/cloud-hw-app:latest
docker tag cloud-hw-db:latest <your-dockerhub-username>/cloud-hw-db:latest
docker push <your-dockerhub-username>/cloud-hw-app:latest
docker push <your-dockerhub-username>/cloud-hw-db:latest
```
Пример ссылок (замените `<your-dockerhub-username>`):
- API: https://hub.docker.com/r/<your-dockerhub-username>/cloud-hw-app
- DB: https://hub.docker.com/r/<your-dockerhub-username>/cloud-hw-db

## Переменные окружения
Заданы в `docker-compose.yml`:
- DB: `POSTGRES_USER=cloud`, `POSTGRES_PASSWORD=cloudpass`, `POSTGRES_DB=contacts`
- API: `DB_HOST=db`, `DB_PORT=5432`, `DB_NAME=contacts`, `DB_USER=cloud`, `DB_PASSWORD=cloudpass`
