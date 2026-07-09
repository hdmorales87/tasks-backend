# Docker Setup Guide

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
