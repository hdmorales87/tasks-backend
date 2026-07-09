#!/usr/bin/env python
import os
import sys
import django

# Add parent directory to path so Django can find settings
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'core.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()
user, created = User.objects.get_or_create(username='tester')
if created:
    user.set_password('secret123')
    user.save()
    print('✓ Usuario tester creado con éxito')
    print('  Username: tester')
    print('  Password: secret123')
else:
    print('✓ Usuario tester ya existe')
    user.set_password('secret123')
    user.save()
    print('  Contraseña actualizada a: secret123')
