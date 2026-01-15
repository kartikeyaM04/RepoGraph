"""
WSGI config for repograph project.
"""

import os

from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'repograph.settings')

application = get_wsgi_application()
