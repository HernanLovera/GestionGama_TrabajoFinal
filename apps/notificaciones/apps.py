from django.apps import AppConfig


class NotificacionesConfig(AppConfig):
    name = "apps.notificaciones"

    def ready(self):
        # Al arrancar, empieza a escuchar los anuncios de las operaciones.
        from . import receptores  # noqa: F401
