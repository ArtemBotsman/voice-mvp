# Voice Command Recognition MVP

Simple Django monolith for offline voice command recognition (student MVP/demo).

## Stack
- Python 3.11
- Django
- PostgreSQL
- Bootstrap + JavaScript MediaRecorder
- VOSK (offline speech recognition)

## Features
- Login/password authentication
- Roles via `UserProfile`: `operator`, `admin`
- Blocked users cannot work in the system
- Audio recording in browser and upload to backend
- Original audio file stored on disk
- Backend recognition with VOSK
- Command + identifier extraction from recognized text
- History with filters (date, command, identifier, user)
- Record detail page: playback, manual correction, confirmation
- Full correction audit trail

## Local setup

### Platform note
This project was developed and tested primarily on **macOS**. It should also work on Linux/Windows, but you may need small environment-specific tweaks (PostgreSQL tools in PATH, PowerShell execution policy, etc.).

### 1) Install system requirements
- Python 3.11
- PostgreSQL
- FFmpeg (required by `pydub`)

macOS example:
```bash
brew install postgresql@16 ffmpeg
```

### Quick start (copy-paste)

#### macOS / Linux (bash/zsh)

```bash
git clone https://github.com/ArtemBotsman/voice-mvp.git
cd voice-mvp

# Start PostgreSQL (macOS/Homebrew). On Linux use your service manager.
brew services start postgresql@16 || true

# Create database (ignore error if it already exists)
createdb voice_mvp || true

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env

# Download and configure VOSK model (required for /upload/)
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
print("VOSK_MODEL_PATH set to:", model_path)
PY

python manage.py migrate
python manage.py createsuperuser
python manage.py runserver
```

#### Windows (PowerShell)

```powershell
git clone https://github.com/ArtemBotsman/voice-mvp.git
cd voice-mvp

# If activation is blocked:
# Set-ExecutionPolicy -Scope CurrentUser RemoteSigned

py -3.11 -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env

# Create DB (requires psql in PATH; otherwise use pgAdmin and create voice_mvp manually)
psql -d postgres -c "CREATE DATABASE voice_mvp;" 2>$null

# If psql is not in PATH (common on Windows), try the default installer path:
# & "C:\Program Files\PostgreSQL\16\bin\psql.exe" -d postgres -c "CREATE DATABASE voice_mvp;"
# (adjust 16 to your installed PostgreSQL version)

py manage.py migrate
py manage.py createsuperuser
py manage.py runserver
```

### 2) Create database
```sql
CREATE DATABASE voice_mvp;
```

### PostgreSQL note (common local issue)
On macOS with Homebrew PostgreSQL, the default database role is often your macOS username (e.g. `artem`) and the `postgres` role may not exist.

If you see `FATAL: role "postgres" does not exist` during `migrate`, use one of these options:

- **Option A (recommended for Homebrew/macOS)**: set `POSTGRES_USER` in `.env` to your macOS username and leave `POSTGRES_HOST`, `POSTGRES_PORT`, `POSTGRES_PASSWORD` empty (use local socket auth).
- **Option B**: create the `postgres` role:

```bash
createuser -s postgres
```

### 3) Prepare environment
```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` if your PostgreSQL credentials or host differ.

### 4) Configure VOSK model
1. Download a Russian VOSK model from [VOSK models](https://alphacephei.com/vosk/models) (recommended: `vosk-model-small-ru-0.22`).
2. Unpack it locally (for example into `./models/vosk-model-small-ru-0.22`).
3. Set `VOSK_MODEL_PATH` in `.env` to that directory (absolute path recommended).

If you get `Failed to create a model` during audio upload, it means `VOSK_MODEL_PATH` is wrong or the model is not downloaded.

### 5) Run migrations
```bash
python manage.py migrate
```

### 6) Create admin user
```bash
python manage.py createsuperuser
```

### Role note (UserProfile)
This project uses Django `User` for authentication, and `UserProfile.role` for app roles (`operator` / `admin`).

Important: even if you created a Django superuser, you may still need to set `UserProfile.role = admin` to access the in-app **Users** page (`/manage/`).
You can do it in Django admin: `http://127.0.0.1:8000/admin/` → `Users` → `User profiles`.

### 7) Start server
```bash
python manage.py runserver
```

Open:
- `http://127.0.0.1:8000/login/`
- `http://127.0.0.1:8000/admin/`

## Notes
- Uploaded audio is stored in `media/audio/...`.
- Converted temporary WAV files are deleted after recognition.
- If no command or identifier is detected, corresponding fields stay empty.
