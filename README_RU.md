# MVP: распознавание голосовых команд

Простой монолит на Django для **оффлайн** распознавания голосовых команд (студенческий MVP/демо).

## Стек
- Python 3.11
- Django
- PostgreSQL
- Bootstrap + JavaScript MediaRecorder
- VOSK (оффлайн распознавание речи)

## Возможности
- Аутентификация по логину/паролю
- Роли через `UserProfile`: `operator`, `admin`
- Заблокированные пользователи не могут работать в системе
- Запись аудио в браузере и загрузка на backend
- Оригинальные аудиофайлы сохраняются на диск
- Распознавание на backend через VOSK
- Извлечение из текста: команда + идентификатор
- История с фильтрами (дата, команда, идентификатор, пользователь)
- Карточка записи: прослушивание, ручная корректировка, подтверждение
- Полная история исправлений (audit trail)

## Запуск локально

### 1) Установить системные зависимости
- Python 3.11
- PostgreSQL
- FFmpeg (нужен для `pydub`, чтобы конвертировать аудио в WAV 16kHz mono)

Пример для macOS (Homebrew):

```bash
brew install postgresql@16 ffmpeg
```

### 2) Создать базу данных

В psql:

```sql
CREATE DATABASE voice_mvp;
```

### Важно про PostgreSQL (типовая ошибка на macOS/Homebrew)

На macOS с PostgreSQL из Homebrew роль по умолчанию часто совпадает с именем пользователя системы (например, `artem`), а роли `postgres` может не быть.

Если при `python manage.py migrate` вы видите ошибку:
`FATAL: role "postgres" does not exist`

Используйте один из вариантов:

- **Вариант A (рекомендуется для Homebrew/macOS)**: в `.env` поставьте `POSTGRES_USER` равным вашему имени пользователя macOS и оставьте `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_PASSWORD` пустыми (подключение через локальный сокет).
- **Вариант B**: создайте роль `postgres`:

```bash
createuser -s postgres
```

### 3) Подготовить окружение проекта

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Откройте `.env` и при необходимости исправьте параметры PostgreSQL (логин/хост/порт/пароль).

### 4) Настроить модель VOSK

1. Скачайте русскую модель VOSK: [VOSK models](https://alphacephei.com/vosk/models)
2. Распакуйте архив локально
3. В `.env` укажите путь до папки модели:
   - `VOSK_MODEL_PATH=/полный/путь/до/vosk-model-...`

### 5) Применить миграции

```bash
python manage.py migrate
```

### 6) Создать администратора

```bash
python manage.py createsuperuser
```

### Важно про роли (UserProfile)
В проекте используется Django `User` для входа, а роли в самом приложении задаются через `UserProfile.role` (`operator` / `admin`).

Важно: даже если вы создали суперпользователя Django, для доступа к странице **«Пользователи»** (`/manage/`) может потребоваться один раз выставить `UserProfile.role = admin`.
Сделать это можно в админке Django: `http://127.0.0.1:8000/admin/` → `Users` → `User profiles`.

### 7) Запустить сервер разработки

```bash
python manage.py runserver
```

Откройте в браузере (важно: **http**, не https):
- `http://127.0.0.1:8000/login/` — вход в приложение
- `http://127.0.0.1:8000/admin/` — админка Django

## Примечания
- Загруженные аудио сохраняются в `media/audio/...`.
- Временные WAV-файлы для распознавания удаляются после обработки.
- Если команда/идентификатор не распознаны, соответствующие поля остаются пустыми.

