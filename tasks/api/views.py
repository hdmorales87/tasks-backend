from datetime import datetime, timedelta

from django.db.models import Q
from django.utils import timezone
from drf_spectacular.utils import OpenApiParameter, extend_schema
from rest_framework import status
from rest_framework.permissions import AllowAny, IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView

from tasks.api.serializers import TaskSerializer
from tasks.application.error_messages import (
    INVALID_END_DATE,
    INVALID_HOURS_PARAMETER,
    INVALID_START_DATE,
    TASK_NOT_FOUND,
    DEFAULT_HOURS_WINDOW,
)
from tasks.application.services import create_task, delete_task, get_test_payload, update_task
from tasks.models import Task


def serialize_task(task: Task) -> dict:
    return {
        "id": task.id,
        "uuid": str(task.uuid),
        "title": task.title,
        "description": task.description,
        "status": task.status,
        "due_date": task.due_date.isoformat() if task.due_date else None,
        "created_at": task.created_at.isoformat(),
        "updated_at": task.updated_at.isoformat() if task.updated_at else None,
        "created_by": task.created_by,
        "is_deleted": task.is_deleted,
    }


def _parse_datetime_query_value(value: str, field_name: str):
    try:
        parsed = datetime.fromisoformat(value)
    except ValueError as exc:
        raise ValueError(f"{field_name} must be a valid datetime") from exc

    if parsed.tzinfo is None:
        parsed = timezone.make_aware(parsed)

    return parsed


class HealthCheckView(APIView):
    serializer_class = TaskSerializer
    permission_classes = [AllowAny]

    def get(self, request):
        return Response(get_test_payload())


class TaskListView(APIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter("status", type=str, location=OpenApiParameter.QUERY, description="Filtrar por estado"),
            OpenApiParameter("start_date", type=str, location=OpenApiParameter.QUERY, description="Fecha inicial del rango"),
            OpenApiParameter("end_date", type=str, location=OpenApiParameter.QUERY, description="Fecha final del rango"),
            OpenApiParameter("search", type=str, location=OpenApiParameter.QUERY, description="Buscar por título, descripción o creador"),
        ]
    )
    def get(self, request):
        queryset = Task.objects.filter(is_deleted=False)

        status_filter = request.query_params.get("status")
        if status_filter:
            queryset = queryset.filter(status=status_filter)

        start_date = request.query_params.get("start_date")
        end_date = request.query_params.get("end_date")
        if start_date:
            try:
                start_dt = _parse_datetime_query_value(start_date, "start_date")
            except ValueError:
                return Response({"detail": INVALID_START_DATE}, status=status.HTTP_400_BAD_REQUEST)
            queryset = queryset.filter(due_date__gte=start_dt)

        end_date = request.query_params.get("end_date")
        if end_date:
            try:
                end_dt = _parse_datetime_query_value(end_date, "end_date")
            except ValueError:
                return Response({"detail": INVALID_END_DATE}, status=status.HTTP_400_BAD_REQUEST)
            queryset = queryset.filter(due_date__lte=end_dt)

        search = request.query_params.get("search")
        if search:
            queryset = queryset.filter(
                Q(title__icontains=search) | Q(description__icontains=search) | Q(created_by__icontains=search)
            )

        tasks = queryset.order_by("-created_at")
        return Response([serialize_task(task) for task in tasks])

    def post(self, request):
        serializer = self.serializer_class(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        payload = dict(serializer.validated_data)
        payload["created_by"] = request.user.username

        try:
            task = create_task(payload)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serialize_task(task), status=status.HTTP_201_CREATED)


class DueSoonTasksView(APIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    @extend_schema(
        parameters=[
            OpenApiParameter(
                "hours",
                type=int,
                location=OpenApiParameter.QUERY,
                description="Número de horas hacia adelante para buscar tareas por vencer",
                required=False,
                default=24,
            )
        ]
    )
    def get(self, request):
        hours_param = request.query_params.get("hours", str(DEFAULT_HOURS_WINDOW))
        try:
            hours = int(hours_param)
        except (TypeError, ValueError):
            return Response({"detail": INVALID_HOURS_PARAMETER}, status=status.HTTP_400_BAD_REQUEST)

        if hours < 0:
            return Response({"detail": INVALID_HOURS_PARAMETER}, status=status.HTTP_400_BAD_REQUEST)

        now = timezone.now()
        window_end = now + timedelta(hours=hours)

        tasks = (
            Task.objects.filter(is_deleted=False)
            .filter(due_date__isnull=False)
            .filter(due_date__gte=now, due_date__lte=window_end)
            .order_by("due_date", "created_at")
        )
        return Response([serialize_task(task) for task in tasks])


class TaskDetailView(APIView):
    serializer_class = TaskSerializer
    permission_classes = [IsAuthenticated]

    def patch(self, request, pk):
        try:
            task = Task.objects.get(pk=pk, is_deleted=False)
        except Task.DoesNotExist:
            return Response({"detail": TASK_NOT_FOUND}, status=status.HTTP_404_NOT_FOUND)

        serializer = self.serializer_class(instance=task, data=request.data, partial=True)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        try:
            task = update_task(task, serializer.validated_data)
        except ValueError as exc:
            return Response({"detail": str(exc)}, status=status.HTTP_400_BAD_REQUEST)

        return Response(serialize_task(task))

    def delete(self, request, pk):
        try:
            task = Task.objects.get(pk=pk, is_deleted=False)
        except Task.DoesNotExist:
            return Response({"detail": TASK_NOT_FOUND}, status=status.HTTP_404_NOT_FOUND)

        task = delete_task(task)
        return Response(serialize_task(task))
