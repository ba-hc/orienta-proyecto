from django.apps import AppConfig


class OrientaConfig(AppConfig):
    name = "orienta"
    default_auto_field = "django.db.models.BigAutoField"

    def ready(self):
        # Registra los handlers de la cola durable (ENG-03).
        from . import jobs  # noqa: F401
