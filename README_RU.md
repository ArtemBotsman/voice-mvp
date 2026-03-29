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

### Примечание про ОС
Проект разрабатывался и проверялся в основном на **macOS**. На Linux/Windows, как правило, тоже запускается, но иногда нужны небольшие правки под окружение (утилиты PostgreSQL в PATH, политика выполнения скриптов PowerShell и т.п.).

### 1) Установить системные зависимости
- Python 3.11
- PostgreSQL
- FFmpeg (нужен для `pydub`, чтобы конвертировать аудио в WAV 16kHz mono)

Пример для macOS (Homebrew):

```bash
brew install postgresql@16 ffmpeg
```

### Быстрый запуск (скопировать-вставить)

#### macOS / Linux (bash/zsh)

```bash
git clone https://github.com/ArtemBotsman/voice-mvp.git
cd voice-mvp

# Запуск PostgreSQL (macOS/Homebrew). На Linux используйте свой менеджер сервисов.
brew services start postgresql@16 || true

# Создать базу (если уже есть — команда выдаст ошибку, это нормально)
createdb voice_mvp || true

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Скачать и настроить модель VOSK (обязательно для /upload/)
mkdir -p models
curl -L "https://alphacephei.com/vosk/models/vosk-model-small-ru-0.22.zip" -o "models/vosk-model-small-ru-0.22.zip"
unzip -o "models/vosk-model-small-ru-0.22.zip" -d "models"
MODEL_PATH="$(pwd)/models/vosk-model-small-ru-0.22"
MODEL_PATH="$MODEL_PATH" python - <<'PY'
import os, re, pathlib
env_path = pathlib.Path(".env")
data = env_path.read_text(encoding="utf-8") if env_path.exists() else ""
model_path = os.environ.get("MODEL_PATH", "")
if not model_path:
    raise SystemExit("MODEL_PATH env is not set")
if re.search(r"^VOSK_MODEL_PATH=", data, flags=re.M):
    data = re.sub(r"^VOSK_MODEL_PATH=.*$", f"VOSK_MODEL_PATH={model_path}", data, flags=re.M)
else:
    data = data.rstrip() + f"\nVOSK_MODEL_PATH={model_path}\n"
env_path.write_text(data, encoding="utf-8")
print("VOSK_MODEL_PATH установлен:", model_path)
PY

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

#### Windows (PowerShell)

```powershell
git clone https://github.com/ArtemBotsman/voice-mvp.git
cd voice-mvp

# Если активация виртуального окружения заблокирована:
# Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env

# Создать БД (нужен psql в PATH; иначе создайте voice_mvp через pgAdmin вручную)
psql -d postgres -c "CREATE DATABASE voice_mvp;" 2>$null

# Если psql не в PATH (часто на Windows), попробуйте путь по умолчанию:
# & "C:\Program Files\PostgreSQL\16\bin\psql.exe" -d postgres -c "CREATE DATABASE voice_mvp;"
# (замените 16 на вашу версию PostgreSQL)

py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```

### 2) Создать базу данных

Убедитесь, что PostgreSQL запущен (macOS/Homebrew):

```bash
brew services start postgresql@16
```

Дальше — любой вариант.

**Вариант A (самый быстрый)**:

```bash
createdb voice_mvp
```

**Вариант B (через psql)**:

```bash
psql postgres
```

Внутри psql:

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

1. Скачайте русскую модель VOSK: [VOSK models](https://alphacephei.com/vosk/models) (рекомендуется: `vosk-model-small-ru-0.22`)
2. Распакуйте архив локально (например в `./models/vosk-model-small-ru-0.22`)
3. В `.env` укажите путь до папки модели (лучше абсолютный путь):
   - `VOSK_MODEL_PATH=/полный/путь/до/vosk-model-small-ru-0.22`

Если при загрузке аудио вы видите `Failed to create a model`, значит путь `VOSK_MODEL_PATH` неверный или модель не скачана.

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

