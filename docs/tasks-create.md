# POST /api/v1/tasks/

## Request
```http
POST /api/v1/tasks/ HTTP/1.1
Host: 127.0.0.1:8000
Content-Type: application/json

{
  "title": "Revisar PR",
  "description": "Revisar el código del PR",
  "status": "pendiente",
  "due_date": "2026-07-12T14:30:00",
  "created_by": "tester"
}
```

## Response 201
```json
{
  "id": 1,
  "uuid": "4e7d8d7a-2a1c-4c9b-9e8c-6ec4b7f4f3cd",
  "title": "Revisar PR",
  "description": "Revisar el código del PR",
  "status": "pendiente",
  "due_date": "2026-07-12T14:30:00",
  "created_at": "2026-07-08T10:00:00",
  "updated_at": null,
  "created_by": "tester",
  "is_deleted": false
}
```

## Error 400 ejemplo
```json
{
  "detail": "title is required"
}
```
