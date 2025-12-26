from django.apps import AppConfig


class TasksConfig(AppConfig):
    default_auto_field = 'django.db.models.BigAutoField'
    name = 'tasks'
    
    def ready(self):
        """Initialize database when app is ready."""
        from .database import db_manager
        db_manager.init_db()
