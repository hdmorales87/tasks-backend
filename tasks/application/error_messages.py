"""
Error messages and business logic constants.
Centralized error messages to avoid hardcoding across the application.
"""

# Validation error messages
INVALID_DUE_DATE = "due_date must be a valid datetime"
EMPTY_DUE_DATE = "due_date cannot be empty"
REQUIRED_TITLE = "title is required"
INVALID_STATUS = "status must be one of: pendiente, completada, pospuesta"
EMPTY_CREATED_BY = "created_by cannot be empty"

# Query parameter error messages
INVALID_START_DATE = "start_date must be a valid datetime"
INVALID_END_DATE = "end_date must be a valid datetime"
INVALID_HOURS_PARAMETER = "hours must be a non-negative integer"

# Resource not found messages
TASK_NOT_FOUND = "Task not found"

# Status messages
BACKEND_READY = "Backend ready to accept requests"

# Allowed values
ALLOWED_STATUSES = {"pendiente", "completada", "pospuesta"}
DEFAULT_STATUS = "pendiente"
DEFAULT_HOURS_WINDOW = 24
