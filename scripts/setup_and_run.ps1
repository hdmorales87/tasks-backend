$ErrorActionPreference = "Stop"

$projectPath = Split-Path -Parent $PSScriptRoot
Set-Location $projectPath

if (-not (Test-Path ".venv")) {
    python -m venv .venv
}

.\.venv\Scripts\Activate.ps1

python -m pip install --upgrade pip
pip install -r requirements.txt

if (-not (Test-Path ".env")) {
    @"
DB_ENGINE=django.db.backends.postgresql
DB_NAME=tasksdb
DB_USER=tasksuser
DB_PASSWORD=taskspassword
DB_HOST=127.0.0.1
DB_PORT=5432
"@ | Set-Content .env
}

$env:DB_ENGINE = "django.db.backends.postgresql"
$env:DB_NAME = "tasksdb"
$env:DB_USER = "tasksuser"
$env:DB_PASSWORD = "taskspassword"
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "5432"

python manage.py migrate
python scripts/create_test_user.py
python manage.py runserver 0.0.0.0:8000
