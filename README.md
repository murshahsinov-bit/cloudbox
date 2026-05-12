```markdown
# CloudBox — облачное хранилище с заметками, картами и погодой

Проект для Яндекс Лицея (2 год). Полноценное веб-приложение с REST API, десктопным PyQt-клиентом и консольной утилитой для пакетной загрузки.

## Возможности

- Регистрация и авторизация пользователей
- Загрузка, скачивание и удаление файлов
- Управление видимостью файлов (публичные/приватные)
- Заметки с привязкой к адресу
- Автоматическая загрузка карты и погоды для каждой заметки
- REST API для файлов и заметок
- Десктопный клиент на PyQt6
- Консольная утилита для загрузки из CSV

## Технологии

- Flask, SQLAlchemy, Flask-Login, Flask-WTF, Flask-RESTful
- Bootstrap 5
- SQLite / PostgreSQL
- API Яндекс.Карт (Геокодер, Static API)
- API Яндекс.Погоды
- PyQt6
- Requests, argparse

## Установка

```bash
git clone <url-репозитория>
cd cloudbox
python -m venv venv
venv\Scripts\activate      # Windows
source venv/bin/activate   # Linux/Mac
pip install -r requirements.txt
```

## Запуск веб-приложения

```bash
python run.py
```

Сайт доступен по адресу http://127.0.0.1:5000

## Запуск десктопного клиента

```bash
python -m desktop_client.main
```

## Использование консольной утилиты

```bash
python -m tools.upload_from_csv путь_к_файлу.csv --type notes --server http://127.0.0.1:5000
```
```