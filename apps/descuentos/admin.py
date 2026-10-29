"""
Configuración del panel de administración para el módulo de Descuentos.

Como el del inventario, el admin sirve como herramienta de respaldo durante el
desarrollo, no es la interfaz que usará el negocio. Las altas, los lotes y los
cambios de estado tienen sus propias operaciones con sus controles, así que
desde el admin solo se consultan; de un descuento se modifican únicamente el
nombre y el porcentaje. Nada se borra: la baja es lógica y se hace con la acción
"Dar de baja", que usa la misma operación del modelo que las pantallas.
"""

from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import DescPorExpiracion, DescPorPlazo, Lote


class DescuentoAdmin(admin.ModelAdmin):
    """Configuración común de los dos tipos de descuento."""

    actions = ["dar_de_baja"]
    list_filter = ("estado_desc", "baja")
    search_fields = ("nombre_desc",)
    ordering = ("nombre_desc",)

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    @admin.action(description="Dar de baja los seleccionados")
    def dar_de_baja(self, request, queryset):
        """Da de baja cada descuento con su operación del modelo e informa lo que no se pudo."""
        for descuento in queryset:
            try:
                descuento.dar_baja()
            except ValidationError as error:
                self.message_user(
                    request, f"{descuento}: {' '.join(error.messages)}", messages.ERROR
                )
            else:
                self.message_user(request, f"{descuento}: dado de baja.")


@admin.register(DescPorPlazo)
class DescPorPlazoAdmin(DescuentoAdmin):
    list_display = (
        "nombre_desc",
        "porcentaje_desc",
        "dia_inicio",
        "mes_inicio",
        "dia_finalizacion",
        "mes_finalizacion",
        "estado_desc",
        "baja",
    )
    fields = (
        "nombre_desc",
        "porcentaje_desc",
        "dia_inicio",
        "mes_inicio",
        "dia_finalizacion",
        "mes_finalizacion",
        "productos",
        "estado_desc",
        "baja",
    )
    readonly_fields = fields[2:]


@admin.register(DescPorExpiracion)
class DescPorExpiracionAdmin(DescuentoAdmin):
    list_display = (
        "nombre_desc",
        "porcentaje_desc",
        "producto",
        "dias_anticipacion",
        "estado_desc",
        "baja",
    )
    list_select_related = ("producto",)
    fields = (
        "nombre_desc",
        "porcentaje_desc",
        "producto",
        "dias_anticipacion",
        "estado_desc",
        "baja",
    )
    # La anticipación cambia el estado: se modifica desde la pantalla, que lo
    # recalcula.
    readonly_fields = fields[2:]


@admin.register(Lote)
class LoteAdmin(admin.ModelAdmin):
    """Los lotes solo se consultan: se cargan y modifican desde la ventana de los lotes."""

    list_display = ("descuento", "cant_unidades", "fecha_expiracion")
    list_select_related = ("descuento",)
    ordering = ("descuento__nombre_desc", "fecha_expiracion")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
