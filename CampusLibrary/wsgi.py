"""
WSGI config for CampusLibrary project.
"""

import os
from django.core.wsgi import get_wsgi_application

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'CampusLibrary.settings')
application = get_wsgi_application()
