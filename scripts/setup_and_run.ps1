$ErrorActionPreference = "Stop"

$projectPath = Split-Path -Parent $PSScriptRoot
Set-Location $projectPath

$venvPython = Join-Path $projectPath ".venv\Scripts\python.exe"

if (-not (Test-Path $venvPython)) {
    python -m venv .venv
}

if (-not (Test-Path $venvPython)) {
    throw "No se pudo crear el entorno virtual en .venv. Verifica que Python este instalado y disponible en PATH."
}

& $venvPython -m pip install --upgrade pip
& $venvPython -m pip install -r requirements.txt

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

& $venvPython manage.py migrate
& $venvPython scripts/create_test_user.py
& $venvPython manage.py runserver 0.0.0.0:8000
