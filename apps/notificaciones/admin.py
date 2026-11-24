"""
Configuración del panel de administración para el módulo de Notificaciones.

Como el de auditoría, el admin sirve como herramienta de respaldo durante el
desarrollo, no es la interfaz que usará el negocio. Las notificaciones, con sus
copias, solo se consultan: las crea el sistema con cada operación y las borra
solo la limpieza diaria, a los 30 días.
"""

from django.contrib import admin

from apps.auditoria.admin import SoloConsulta

from .models import Notificacion, UsuarioNotificacion


class UsuarioNotificacionInline(SoloConsulta, admin.TabularInline):
    """Las copias de la notificación, dentro de ella: de solo lectura, como la notificación."""

    model = UsuarioNotificacion
    fields = ("usuario", "canal", "leida")
    extra = 0


@admin.register(Notificacion)
class NotificacionAdmin(SoloConsulta, admin.ModelAdmin):
    """Las notificaciones, con sus copias; solo se consultan."""

    list_display = ("id", "fecha_hora", "operacion", "nombre_usuario", "exito")
    list_filter = ("exito", "operacion")
    # Una parte del mensaje.
    search_fields = ("mensaje",)
    ordering = ("-fecha_hora", "-pk")
    fields = ("id", "fecha_hora", "mensaje", "operacion", "nombre_usuario", "exito")
    readonly_fields = ("id",)
    inlines = [UsuarioNotificacionInline]
