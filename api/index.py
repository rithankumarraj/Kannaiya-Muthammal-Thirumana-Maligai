import os

os.environ.setdefault("DJANGO_SETTINGS_MODULE", "maligai_site.settings")

from django.core.management import call_command
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from maligai_site.wsgi import application


def _ensure_db_ready():
    """Apply any pending migrations on cold start and ensure default admin exists."""
    try:
        executor = MigrationExecutor(connection)
        plan = executor.migration_plan(executor.loader.graph.leaf_nodes())
        if plan:
            call_command("migrate", interactive=False, verbosity=0)
    except Exception:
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
