from datetime import datetime

from django.utils import timezone

from tasks.models import Task
from tasks.application.error_messages import (
    ALLOWED_STATUSES,
    BACKEND_READY,
    DEFAULT_STATUS,
    EMPTY_CREATED_BY,
    EMPTY_DUE_DATE,
    INVALID_DUE_DATE,
    INVALID_STATUS,
    REQUIRED_TITLE,
)


def _normalize_due_date(value):
    if value is None or value == "":
        return None

    if isinstance(value, datetime):
        due_date = value
    else:
        try:
            due_date = datetime.fromisoformat(str(value))
        except ValueError as exc:
            raise ValueError(INVALID_DUE_DATE) from exc

    if due_date.tzinfo is None:
        due_date = timezone.make_aware(due_date)

    return due_date


def _validate_task_payload(payload: dict, *, require_title: bool = False) -> None:
    title = (payload.get("title") or "").strip()
    if require_title and not title:
        raise ValueError(REQUIRED_TITLE)

    status = payload.get("status")
    if status is not None and status not in ALLOWED_STATUSES:
        raise ValueError(INVALID_STATUS)

    if "due_date" in payload and payload.get("due_date") is not None:
        due_date = _normalize_due_date(payload.get("due_date"))
        if due_date is None:
            raise ValueError(EMPTY_DUE_DATE)

    if "created_by" in payload and payload.get("created_by") is not None and not str(payload.get("created_by")).strip():
        raise ValueError(EMPTY_CREATED_BY)


def get_test_payload() -> dict[str, str]:
    return {
        "status": "ok",
        "message": BACKEND_READY,
    }


def create_task(payload: dict) -> Task:
    _validate_task_payload(payload, require_title=True)

    title = (payload.get("title") or "").strip()
    status = payload.get("status", DEFAULT_STATUS)
    due_date = _normalize_due_date(payload.get("due_date"))

    return Task.objects.create(
        title=title,
        description=payload.get("description", ""),
        status=status,
        due_date=due_date,
        created_by=payload.get("created_by", ""),
    )


def update_task(task: Task, payload: dict) -> Task:
    _validate_task_payload(payload)

    if "title" in payload:
        task.title = (payload.get("title") or "").strip()
        if not task.title:
            raise ValueError(REQUIRED_TITLE)

    if "description" in payload:
        task.description = payload.get("description", "")

    if "status" in payload:
        task.status = payload.get("status", DEFAULT_STATUS)

    if "due_date" in payload:
        task.due_date = _normalize_due_date(payload.get("due_date"))

    if "created_by" in payload:
        task.created_by = payload.get("created_by", "")

    task.save()
    return task


def delete_task(task: Task) -> Task:
    task.is_deleted = True
    task.save()
    return task
