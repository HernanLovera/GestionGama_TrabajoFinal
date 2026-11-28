"""
Configuración del panel de administración para el módulo de Ventas.

Como el del inventario y el de descuentos, el admin sirve como herramienta de
respaldo durante el desarrollo, no es la interfaz que usará el negocio. Las
ventas, las reservas, el historial de descuentos y las órdenes de pago son
registros de dinero y de stock: desde el admin solo se consultan. No se agrega,
modifica ni borra nada; anular una venta y confirmar o cancelar una reserva
tienen sus pantallas, con sus controles.
"""

from django.contrib import admin

from .models import (
    HistorialDescuento,
    ItemOrdenPago,
    ItemReserva,
    ItemVenta,
    OrdenPago,
    Reserva,
    Venta,
)


class ItemVentaInline(admin.TabularInline):
    """Los items de la venta, dentro de la venta; solo se consultan."""

    model = ItemVenta
    extra = 0

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ItemReservaInline(admin.TabularInline):
    """Los items de la reserva, dentro de la reserva; solo se consultan."""

    model = ItemReserva
    extra = 0

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Venta)
class VentaAdmin(admin.ModelAdmin):
    list_display = (
        "cod_venta",
        "fecha_hora",
        "usuario",
        "cliente",
        "metodo_de_pago",
        "precio_total",
        "estado",
    )
    list_filter = ("estado", "metodo_de_pago")
    search_fields = ("cod_venta",)
    list_select_related = ("usuario", "cliente")
    ordering = ("-fecha_hora",)
    inlines = (ItemVentaInline,)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Reserva)
class ReservaAdmin(admin.ModelAdmin):
    list_display = ("cod_reserva", "fecha_hora_reservado", "cliente", "precio_total", "estado")
    list_filter = ("estado",)
    search_fields = ("cod_reserva",)
    list_select_related = ("cliente",)
    ordering = ("-fecha_hora_reservado",)
    inlines = (ItemReservaInline,)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(HistorialDescuento)
class HistorialDescuentoAdmin(admin.ModelAdmin):
    list_display = (
        "fecha_hora_registro",
        "venta",
        "nombre_descuento",
        "tipo_descuento",
        "cod_producto",
        "porcentaje_desc",
        "cant_vendida",
    )
    list_select_related = ("venta",)
    ordering = ("-fecha_hora_registro",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ItemOrdenPagoInline(admin.TabularInline):
    """Los items de la orden de pago, con sus lotes, dentro de la orden; solo se consultan."""

    model = ItemOrdenPago
    extra = 0
    fields = (
        "cod_producto",
        "nombre_producto",
        "cantidad",
        "precio_unit",
        "porcentaje_desc",
        "precio_total",
        "lotes_del_item",
    )
    readonly_fields = fields

    @admin.display(description="lotes")
    def lotes_del_item(self, item):
        """De qué lotes salen sus unidades: "6 del 30/10/2026"."""
        return ", ".join(
            f"{lote.cantidad.normalize():f} del {lote.fecha_expiracion_lote:%d/%m/%Y}"
            for lote in item.lotes.order_by("fecha_expiracion_lote")
        )

    def has_add_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(OrdenPago)
class OrdenPagoAdmin(admin.ModelAdmin):
    inlines = (ItemOrdenPagoInline,)
    list_display = (
        "clave_cobro",
        "usuario",
        "reserva",
        "estado",
        "precio_total",
        "fecha_hora_creacion",
        "fecha_hora_vencimiento",
        "venta",
    )
    list_filter = ("estado",)
    list_select_related = ("usuario", "reserva", "venta")
    ordering = ("-fecha_hora_creacion",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
