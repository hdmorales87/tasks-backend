from django.contrib import admin

from tasks.models import Task


@admin.register(Task)
class TaskAdmin(admin.ModelAdmin):
    list_display = ("title", "status", "due_date", "is_deleted", "created_at")
    list_filter = ("status", "is_deleted")
    search_fields = ("title", "description", "created_by")
