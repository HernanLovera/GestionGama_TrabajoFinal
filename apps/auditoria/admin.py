"""
Configuración del panel de administración para el módulo de Auditoría.

Como el de informes, el admin sirve como herramienta de respaldo durante el
desarrollo, no es la interfaz que usará el negocio. Los logs y los reportes,
con sus logs, solo se consultan: nada de auditoría se modifica ni se borra, y
los logs los registran las operaciones y los reportes se generan desde la
pestaña de reportes. Nada de lo que se hace desde el admin se anuncia.
"""

from django.contrib import admin

from .models import LogAuditoria, LogReporte, ReporteAuditoria


class SoloConsulta:
    """Lo común a los admin de auditoría: no se agrega, modifica ni borra nada."""

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(LogAuditoria)
class LogAuditoriaAdmin(SoloConsulta, admin.ModelAdmin):
    """Los logs, con su instancia anterior y la posterior; solo se consultan."""

    list_display = (
        "id",
        "fecha_hora",
        "tipo_operacion",
        "operacion",
        "modulo",
        "nombre_usuario",
    )
    list_filter = ("tipo_operacion", "modulo", "nombre_usuario")
    # El ID, exacto; la operación, por una parte de su nombre.
    search_fields = ("=id", "operacion")
    ordering = ("-fecha_hora", "-pk")
    fields = (
        "id",
        "fecha_hora",
        "tipo_operacion",
        "operacion",
        "modulo",
        "nombre_usuario",
        "instancia_anterior",
        "instancia_posterior",
    )
    readonly_fields = ("id",)


class LogReporteInline(SoloConsulta, admin.TabularInline):
    """Los logs del reporte, dentro del reporte: de solo lectura, como el reporte."""

    model = LogReporte
    fields = ("log",)
    extra = 0


@admin.register(ReporteAuditoria)
class ReporteAuditoriaAdmin(SoloConsulta, admin.ModelAdmin):
    """Los reportes, con sus logs; solo se consultan."""

    list_display = (
        "cod_reporte",
        "periodo_desde",
        "periodo_hasta",
        "usuario",
        "fecha_hora_creacion",
    )
    list_select_related = ("usuario",)
    search_fields = ("cod_reporte",)
    ordering = ("-fecha_hora_creacion", "-pk")
    fields = (
        "cod_reporte",
        "usuario",
        "fecha_hora_creacion",
        "periodo_desde",
        "periodo_hasta",
        "nombre_del_archivo",
    )
    readonly_fields = ("nombre_del_archivo",)
    inlines = (LogReporteInline,)

    @admin.display(description="Archivo")
    def nombre_del_archivo(self, reporte):
        """
        El nombre del archivo, como texto: los PDF no son públicos (se entregan
        por la pestaña de reportes), así que el enlace que arma Django no
        funcionaría.
        """
        return reporte.archivo.name
