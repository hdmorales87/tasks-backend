# GET /api/v1/tasks/

## Request
```http
GET /api/v1/tasks/ HTTP/1.1
Host: 127.0.0.1:8000
```

## Query params opcionales
- `status=pendiente`
- `start_date=2026-07-01T00:00:00`
- `end_date=2026-07-31T23:59:59`
- `search=planificación`

## Response 200
```json
[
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
]
```
