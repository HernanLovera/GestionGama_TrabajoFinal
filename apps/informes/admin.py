"""
Configuración del panel de administración para el módulo de Informes.

Como el de pedidos, el admin sirve como herramienta de respaldo durante el
desarrollo, no es la interfaz que usará el negocio. Los informes, con sus
ventas y sus reservas, solo se consultan: un informe no se modifica ni se
borra, y se genera desde la pantalla de informes o con la tarea mensual. Nada
de lo que se hace desde el admin se anuncia.
"""

from django.contrib import admin

from .models import InformeVenReserva, InformeVenta, InformeVenVenta


class InformeVenVentaInline(admin.TabularInline):
    """Las ventas del informe, dentro del informe: de solo lectura, como el informe."""

    model = InformeVenVenta
    fields = ("venta",)
    extra = 0


class InformeVenReservaInline(admin.TabularInline):
    """Las reservas del informe, dentro del informe: de solo lectura, como el informe."""

    model = InformeVenReserva
    fields = ("reserva",)
    extra = 0


@admin.register(InformeVenta)
class InformeVentaAdmin(admin.ModelAdmin):
    """Los informes de ventas, con sus ventas y sus reservas; solo se consultan."""

    list_display = (
        "cod_informe",
        "es_automatico",
        "periodo_desde",
        "periodo_hasta",
        "usuario",
        "fecha_hora_creacion",
    )
    list_select_related = ("usuario",)
    list_filter = ("es_automatico",)
    search_fields = ("cod_informe",)
    ordering = ("-fecha_hora_creacion", "-pk")
    fields = (
        "cod_informe",
        "es_automatico",
        "usuario",
        "fecha_hora_creacion",
        "periodo_desde",
        "periodo_hasta",
        "nombre_del_archivo",
    )
    readonly_fields = ("nombre_del_archivo",)
    inlines = [InformeVenVentaInline, InformeVenReservaInline]

    @admin.display(description="Archivo")
    def nombre_del_archivo(self, informe):
        """
        El nombre del archivo, como texto: los PDF no son públicos (se entregan
        por la pantalla de informes), así que el enlace que arma Django no
        funcionaría.
        """
        return informe.archivo.name

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
