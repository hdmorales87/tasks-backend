# Tasks Backend

## Requisitos
- Python 3.10+
- PostgreSQL 16 (o una instancia accesible localmente)
- PowerShell
- Opcional: Docker Compose si deseas levantar PostgreSQL y pgAdmin

## Setup
### 1. Crear entorno virtual
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

### 2. Instalar dependencias
```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Variables de entorno
Crea un archivo `.env` en la raíz del proyecto con las siguientes variables:

```env
DB_ENGINE=django.db.backends.postgresql
DB_NAME=tasksdb
DB_USER=tasksuser
DB_PASSWORD=taskspassword
DB_HOST=127.0.0.1
DB_PORT=5432
```

También puedes usar el archivo de ejemplo `.env.example` si lo agregas a tu proyecto. Para un setup rápido, el script [scripts/setup_and_run.ps1](scripts/setup_and_run.ps1) crea este archivo automáticamente si no existe.

## Migraciones y comandos
### 4. Aplicar migraciones
```powershell
python manage.py migrate
```

### 5. Crear usuario de prueba
```powershell
python manage.py createsuperuser
```
O si prefieres crear un usuario rápidamente sin interacción:
```powershell
python manage.py shell
>>> from django.contrib.auth import get_user_model
>>> User = get_user_model()
>>> User.objects.create_user(username='tester', password='secret123')
```

### 6. Ejecutar el proyecto
```powershell
python manage.py runserver 0.0.0.0:8000
```

### 7. Ejecutar pruebas
```powershell
python manage.py test
```

## Ejecutar con script reproducible
```powershell
powershell -ExecutionPolicy Bypass -File .\scripts\setup_and_run.ps1
```

## Documentación de la API
La API cuenta con documentación OpenAPI/Swagger disponible en:
- Swagger UI: http://127.0.0.1:8000/api/schema/swagger-ui/
- Redoc: http://127.0.0.1:8000/api/schema/redoc/
- Esquema OpenAPI JSON: http://127.0.0.1:8000/api/schema/

## Autenticación JWT
Los endpoints de tareas requieren un token JWT válido. Para obtenerlo:
```http
POST /api/token/
Content-Type: application/json

{
  "username": "tester",
  "password": "secret123"
}
```

Luego envía el `access` token en el header:
```http
Authorization: Bearer <access_token>
```

## Colección Postman
La colección de Postman está en [postman_collection.json](postman_collection.json).

### Cómo usarla
1. Importa [postman_collection.json](postman_collection.json) en Postman.
2. Asegúrate de que la variable `base_url` apunte a tu entorno local, por ejemplo `http://127.0.0.1:8000`.
3. Ejecuta los requests en el orden deseado. La petición de creación de tarea actualiza automáticamente la variable `task_id`.

## Criterio de tareas próximas a vencer
El endpoint `GET /api/v1/tasks/due-soon/` devuelve tareas con `due_date` dentro de una ventana futura definida por el parámetro `hours`.

### Parámetro
- `hours` (opcional, por defecto `24`)

### Ejemplo
```http
GET /api/v1/tasks/due-soon/?hours=24
```

Esto devuelve tareas que vencen en las próximas 24 horas, siempre que tengan `due_date` y no estén marcadas como eliminadas.

### Ejemplos adicionales
```http
GET /api/v1/tasks/due-soon/?hours=48
GET /api/v1/tasks/due-soon/?hours=0
```
