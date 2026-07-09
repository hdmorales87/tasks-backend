# Tasks API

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
Este proyecto contiene un docker-compose el cual permite levantar un contenedor de postgresql para la conexión a base de datos
se debe primero levantar el contenedor para que no hayan inconvenientes al momento de intentar conectarse

```bash
docker compose up db -d
```

Ir a la sección de Docker para mas detalles.
Una vez levantado el contenedor con la base de datos se procede a ejecutar el script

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

# Guia de configuración para Docker

## Descripción

Esta guía explica cómo levantar el backend de Tasks usando Docker y Docker Compose.

## Requisitos

- Docker Desktop (incluye Docker Engine y Docker Compose)
- PowerShell (para scripts en Windows)

## Estructura de Contenedores

El `docker-compose.yml` configura tres servicios:

1. **db** - PostgreSQL 16 Alpine
   - Puerto: 5432
   - Base de datos: `tasksdb`
   - Usuario: `tasksuser`
   - Volumen: `postgres_data`

2. **backend** - Aplicación Django
   - Puerto: 8000
   - Imagen: Construida desde el `Dockerfile`
   - Dependencia: Espera a que `db` esté saludable
   - Comando: Ejecuta migraciones y levanta Gunicorn

3. **pgadmin** - Admin de PostgreSQL
   - Puerto: 5050
   - Email: `admin@example.com`
   - Contraseña: `admin1234`

## Guía de Inicio Rápido

### Crear archivo .env desde el ejemplo

```bash
cp .env.example .env
```

### Construir y levantar los contenedores

```bash
docker-compose up -d --build
```

### Ver logs en tiempo real

```bash
docker-compose logs -f
```

### Ver logs de un servicio específico

```bash
docker-compose logs -f backend
docker-compose logs -f db
docker-compose logs -f pgadmin
```

### Detener los contenedores

```bash
docker-compose down
```

### Detener y eliminar volúmenes (limpia la base de datos)

```bash
docker-compose down -v
```

### Detener y eliminar todo (incluyendo imágenes)

```bash
docker-compose down --rmi all
```

## Variables de Entorno

El archivo `.env.example` contiene todas las variables disponibles:

```env
# Database
DB_NAME=tasksdb
DB_USER=tasksuser
DB_PASSWORD=taskspassword
DB_HOST=db
DB_PORT=5432

# Django
DEBUG=False
SECRET_KEY=tu-clave-secreta
ALLOWED_HOSTS=localhost,127.0.0.1

# Puertos
BACKEND_PORT=8000
PGADMIN_PORT=5050

# PgAdmin
PGADMIN_EMAIL=admin@example.com
PGADMIN_PASSWORD=admin1234
```

## Acceso a los Servicios

Una vez que los contenedores estén corriendo:

- **Backend API**: http://localhost:8000
- **API Docs (Swagger)**: http://localhost:8000/api/schema/swagger-ui/
- **Health Check**: http://localhost:8000/health/
- **PgAdmin**: http://localhost:5050

## Dockerfile

El `Dockerfile` usa un enfoque multi-stage:

1. **Builder Stage**: Compila las dependencias Python
2. **Runtime Stage**: Copia solo lo necesario para ejecutar

Características:
- Basado en `python:3.12-slim`
- Instala `gunicorn` para servir la aplicación
- Crea un usuario no-root (`appuser`)
- Health check automático
- Colecta archivos estáticos

## Comandos Útiles

### Ejecutar comandos Django dentro del contenedor

```bash
# Crear un superusuario
docker-compose exec backend python manage.py createsuperuser

# Ejecutar shell de Django
docker-compose exec backend python manage.py shell

# Ver migraciones aplicadas
docker-compose exec backend python manage.py showmigrations

# Crear nueva migración
docker-compose exec backend python manage.py makemigrations
```

### Acceder al contenedor

```bash
# Terminal interactiva del backend
docker-compose exec backend bash

# Terminal interactiva de PostgreSQL
docker-compose exec db psql -U tasksuser -d tasksdb
```

## Solución de Problemas

### Puerto ya en uso
Si el puerto 8000 o 5432 ya está en uso, puedes cambiar los puertos en el `.env`:

```env
BACKEND_PORT=8001
DB_PORT=5433
```

### Problemas de permisos en macOS/Linux
Si encuentras errores de permisos, asegúrate de que Docker tiene acceso a la carpeta del proyecto.

### La base de datos no se conecta
1. Verifica que el servicio `db` esté saludable: `docker-compose ps`
2. Revisa los logs: `docker-compose logs db`
3. Asegúrate de que las credenciales en `.env` coincidan con `docker-compose.yml`

### Cambios en código no se reflejan
El volumen está montado en el contenedor. Para cambios en código Python:
1. Reinicia el contenedor: `docker-compose restart backend`
2. O detén y levanta nuevamente: `docker-compose down && docker-compose up -d --build`

## Consideraciones para Producción

Este setup es para **desarrollo local**. Para producción:

1. Cambiar `DEBUG=False`
2. Usar una clave `SECRET_KEY` fuerte y única
3. Configurar `ALLOWED_HOSTS` correctamente
4. Usar un servidor reverse proxy (nginx)
5. Configurar HTTPS con certificados SSL
6. Usar un gestor de secretos (AWS Secrets Manager, HashiCorp Vault, etc.)
7. Aumentar los workers de Gunicorn según la carga
8. Configurar un backup automático de la base de datos
9. Configurar monitoreo y logs centralizados

## Red de Contenedores

Todos los servicios están en la red `tasks-network`, lo que permite que se comuniquen entre sí usando el nombre del servicio como hostname.

Por ejemplo, el backend accede a PostgreSQL en `db:5432` (nombre del servicio:puerto).

---

Para más información sobre Docker Compose, consulta: https://docs.docker.com/compose/
