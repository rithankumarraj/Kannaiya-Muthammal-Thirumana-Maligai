import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "maligai_site.settings")

from django.core.management import call_command
from django.db import connection
from maligai_site.wsgi import application


def _ensure_db_ready():
    """Run migrations and create default admin user if tables are missing (e.g. cold-start /tmp SQLite on Vercel)."""
    try:
        tables = set(connection.introspection.table_names())
    except Exception:
        tables = set()

    if "events_eventphoto" not in tables or "events_event" not in tables:
        call_command("migrate", interactive=False, verbosity=0)

    from django.contrib.auth import get_user_model

    User = get_user_model()
    if not User.objects.filter(username="admin").exists():
        User.objects.create_superuser(
            "admin",
            "admin@example.com",
            os.environ.get("ADMIN_PASSWORD", "admin123"),
        )


_ensure_db_ready()
app = application
