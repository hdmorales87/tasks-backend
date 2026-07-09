# PATCH /api/v1/tasks/{id}/

## Request
```http
PATCH /api/v1/tasks/1/ HTTP/1.1
Host: 127.0.0.1:8000
Content-Type: application/json

{
  "title": "Tarea actualizada",
  "status": "completada"
}
```

## Response 200
```json
{
  "id": 1,
  "uuid": "4e7d8d7a-2a1c-4c9b-9e8c-6ec4b7f4f3cd",
  "title": "Tarea actualizada",
  "description": "Revisar el código del PR",
  "status": "completada",
  "due_date": "2026-07-12T14:30:00",
  "created_at": "2026-07-08T10:00:00",
  "updated_at": "2026-07-08T11:00:00",
  "created_by": "tester",
  "is_deleted": false
}
```

## Error 404 ejemplo
```json
{
  "detail": "Task not found"
}
```
