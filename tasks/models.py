import uuid

from django.db import models
from django.utils import timezone


class Task(models.Model):
    STATUS_CHOICES = [
        ("pendiente", "Pendiente"),
        ("completada", "Completada"),
        ("pospuesta", "Pospuesta"),
    ]

    id = models.BigAutoField(primary_key=True)
    uuid = models.UUIDField(default=uuid.uuid4, editable=False, unique=True)
    title = models.CharField(max_length=255)
    description = models.TextField(blank=True, default="")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pendiente")
    due_date = models.DateTimeField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(blank=True, null=True)
    created_by = models.CharField(max_length=255, blank=True, default="")
    is_deleted = models.BooleanField(default=False)

    class Meta:
        db_table = "tasks"
        ordering = ["-created_at"]

    def save(self, *args, **kwargs):
        if self.due_date and self.due_date.tzinfo is None:
            self.due_date = timezone.make_aware(self.due_date)

        if self.pk is not None:
            self.updated_at = timezone.now()
        else:
            self.updated_at = None
        super().save(*args, **kwargs)

    def __str__(self):
        return self.title
