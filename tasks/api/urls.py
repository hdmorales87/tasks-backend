from django.urls import path

from tasks.api.views import DueSoonTasksView, HealthCheckView, TaskDetailView, TaskListView

urlpatterns = [
    path("health/", HealthCheckView.as_view(), name="health-check"),
    path("tasks/", TaskListView.as_view(), name="task-list"),
    path("tasks/due-soon/", DueSoonTasksView.as_view(), name="due-soon-tasks"),
    path("tasks/<int:pk>/", TaskDetailView.as_view(), name="task-detail"),
]
