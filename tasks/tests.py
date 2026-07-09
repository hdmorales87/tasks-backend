from datetime import datetime, timedelta

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone
from rest_framework.test import APIClient

from tasks.application.services import get_test_payload
from tasks.models import Task


class TestHealthEndpoint(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(username="tester", password="secret123")
        response = self.client.post(
            reverse("token_obtain_pair"),
            {"username": self.user.username, "password": "secret123"},
            content_type="application/json",
        )
        self.access_token = response.json()["access"]

    def test_service_returns_expected_payload(self):
        payload = get_test_payload()

        self.assertEqual(payload["status"], "ok")
        self.assertEqual(payload["message"], "Backend listo")

    def test_health_endpoint_returns_payload(self):
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access_token}")
        response = self.client.get(reverse("health-check"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["status"], "ok")


class TestTaskModel(TestCase):
    def setUp(self):
        self.client = APIClient()
        self.user = get_user_model().objects.create_user(username="tester", password="secret123")
        response = self.client.post(
            reverse("token_obtain_pair"),
            {"username": self.user.username, "password": "secret123"},
            content_type="application/json",
        )
        self.access_token = response.json()["access"]
        self.client.credentials(HTTP_AUTHORIZATION=f"Bearer {self.access_token}")

    def test_task_can_be_created_with_required_fields(self):
        task = Task.objects.create(
            title="Planificar sprint",
            description="Definir tareas del sprint",
            status="pendiente",
            due_date=timezone.make_aware(datetime(2026, 7, 10, 15, 30)),
            created_by="admin",
        )

        self.assertEqual(task.title, "Planificar sprint")
        self.assertEqual(task.status, "pendiente")
        self.assertFalse(task.is_deleted)
        self.assertIsNotNone(task.uuid)

    def test_create_task_endpoint_creates_a_new_task(self):
        response = self.client.post(
            reverse("task-list"),
            {
                "title": "Revisar PR",
                "description": "Revisar código del PR #42",
                "status": "pendiente",
                "due_date": "2026-07-12T14:30:00",
                "created_by": "tester",
            },
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["title"], "Revisar PR")
        self.assertEqual(response.json()["status"], "pendiente")
        self.assertTrue(Task.objects.filter(title="Revisar PR").exists())

    def test_patch_task_endpoint_updates_selected_fields(self):
        task = Task.objects.create(
            title="Tarea inicial",
            description="Descripción inicial",
            status="pendiente",
            created_by="tester",
        )

        response = self.client.patch(
            reverse("task-detail", kwargs={"pk": task.pk}),
            {"status": "completada", "title": "Tarea actualizada"},
            content_type="application/json",
        )

        self.assertEqual(response.status_code, 200)
        task.refresh_from_db()
        self.assertEqual(task.title, "Tarea actualizada")
        self.assertEqual(task.status, "completada")
        self.assertIsNotNone(task.updated_at)

    def test_delete_task_endpoint_marks_task_as_deleted(self):
        task = Task.objects.create(
            title="Tarea a eliminar",
            description="Será eliminada lógicamente",
            status="pendiente",
            created_by="tester",
        )

        response = self.client.delete(reverse("task-detail", kwargs={"pk": task.pk}))

        self.assertEqual(response.status_code, 200)
        task.refresh_from_db()
        self.assertTrue(task.is_deleted)

    def test_list_task_endpoint_excludes_deleted_tasks(self):
        Task.objects.create(
            title="Tarea visible",
            description="Debe aparecer",
            status="pendiente",
            created_by="tester",
        )
        Task.objects.create(
            title="Tarea oculta",
            description="Debe estar excluida",
            status="pendiente",
            created_by="tester",
            is_deleted=True,
        )

        response = self.client.get(reverse("task-list"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["title"], "Tarea visible")

    def test_due_soon_endpoint_returns_tasks_within_hours_window(self):
        today = timezone.now().date()

        Task.objects.create(
            title="Vence pronto",
            description="Debe aparecer",
            status="pendiente",
            created_by="tester",
            due_date=timezone.make_aware(datetime.combine(today + timedelta(days=1), datetime.min.time())),
        )
        Task.objects.create(
            title="Vence luego",
            description="No debe aparecer",
            status="pendiente",
            created_by="tester",
            due_date=timezone.make_aware(datetime.combine(today + timedelta(days=3), datetime.min.time())),
        )

        response = self.client.get(reverse("due-soon-tasks"), {"hours": 48})

        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json()), 1)
        self.assertEqual(response.json()[0]["title"], "Vence pronto")

    def test_create_task_endpoint_validates_required_and_allowed_fields(self):
        invalid_status_response = self.client.post(
            reverse("task-list"),
            {"title": "Tarea inválida", "status": "invalido"},
            content_type="application/json",
        )
        self.assertEqual(invalid_status_response.status_code, 400)

        missing_title_response = self.client.post(
            reverse("task-list"),
            {"description": "Falta título"},
            content_type="application/json",
        )
        self.assertEqual(missing_title_response.status_code, 400)

        invalid_date_response = self.client.post(
            reverse("task-list"),
            {"title": "Fecha inválida", "due_date": "not-a-date"},
            content_type="application/json",
        )
        self.assertEqual(invalid_date_response.status_code, 400)

    def test_patch_task_endpoint_validates_updates(self):
        task = Task.objects.create(
            title="Tarea a actualizar",
            description="Descripción",
            status="pendiente",
            created_by="tester",
        )

        invalid_status_response = self.client.patch(
            reverse("task-detail", kwargs={"pk": task.pk}),
            {"status": "mala"},
            content_type="application/json",
        )
        self.assertEqual(invalid_status_response.status_code, 400)

        empty_title_response = self.client.patch(
            reverse("task-detail", kwargs={"pk": task.pk}),
            {"title": "   "},
            content_type="application/json",
        )
        self.assertEqual(empty_title_response.status_code, 400)

    def test_query_parameter_errors_return_consistent_payloads(self):
        invalid_date_response = self.client.get(reverse("task-list"), {"start_date": "not-a-date"})
        self.assertEqual(invalid_date_response.status_code, 400)
        self.assertEqual(invalid_date_response.json(), {"detail": "start_date must be a valid datetime"})

        invalid_hours_response = self.client.get(reverse("due-soon-tasks"), {"hours": "abc"})
        self.assertEqual(invalid_hours_response.status_code, 400)
        self.assertEqual(invalid_hours_response.json(), {"detail": "hours must be a non-negative integer"})

    def test_list_task_endpoint_supports_optional_filters(self):
        today = timezone.now().date()
        Task.objects.create(
            title="Reunión de planificación",
            description="Preparar alcance",
            status="pendiente",
            created_by="tester",
            due_date=timezone.make_aware(datetime.combine(today + timedelta(days=1), datetime.min.time())),
        )
        Task.objects.create(
            title="Entregar informe",
            description="Enviar reporte final",
            status="completada",
            created_by="tester",
            due_date=timezone.make_aware(datetime.combine(today + timedelta(days=2), datetime.min.time())),
        )

        status_response = self.client.get(reverse("task-list"), {"status": "pendiente"})
        self.assertEqual(status_response.status_code, 200)
        self.assertEqual(len(status_response.json()), 1)
        self.assertEqual(status_response.json()[0]["title"], "Reunión de planificación")

        range_response = self.client.get(
            reverse("task-list"),
            {"start_date": (today + timedelta(days=1)).isoformat(), "end_date": (today + timedelta(days=2)).isoformat()},
        )
        self.assertEqual(range_response.status_code, 200)
        self.assertEqual(len(range_response.json()), 2)

        search_response = self.client.get(reverse("task-list"), {"search": "planificación"})
        self.assertEqual(search_response.status_code, 200)
        self.assertEqual(len(search_response.json()), 1)
        self.assertEqual(search_response.json()[0]["title"], "Reunión de planificación")
