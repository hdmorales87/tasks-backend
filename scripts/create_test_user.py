#!/usr/bin/env python
import os
import sys

import django

# Add parent directory to path so Django can find settings.
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "core.settings")
django.setup()

from django.contrib.auth import get_user_model


User = get_user_model()
user, created = User.objects.get_or_create(username="tester")
user.set_password("secret123")
user.save()

if created:
    print("Usuario tester creado con exito")
else:
    print("Usuario tester ya existe")

print("  Username: tester")
print("  Password: secret123")
