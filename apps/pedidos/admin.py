"""
Configuración del panel de administración para el módulo de Pedidos.

Como el de las consultas y los catálogos de proveedores, el admin sirve como
herramienta de respaldo durante el desarrollo, no es la interfaz que usará el
negocio. Los pedidos y sus productos solo se consultan: no se agregan,
modifican ni borran. Confirmar la llegada y rechazar se hacen desde la
pantalla, que pide la carga de lotes, avisa al gerente y manda los correos.
Nada de lo que se hace desde el admin se anuncia.
"""

from django.contrib import admin

from .models import ItemPedido, Pedido


class ItemPedidoInline(admin.TabularInline):
    """Los productos del pedido, dentro del pedido: de solo lectura, como el pedido."""

    model = ItemPedido
    fields = ("producto", "cantidad", "precio_total_compra")
    extra = 0


@admin.register(Pedido)
class PedidoAdmin(admin.ModelAdmin):
    """Los pedidos de mercancía, con sus productos; solo se consultan."""

    list_display = (
        "cod_pedido",
        "proveedor",
        "estado_pedido",
        "es_automatico",
        "usuario",
        "fecha_hora_creacion",
        "fecha_hora_finalizacion",
    )
    list_select_related = ("proveedor", "usuario")
    list_filter = ("estado_pedido", "es_automatico")
    search_fields = ("cod_pedido", "proveedor__nombre_proveedor")
    ordering = ("-fecha_hora_creacion", "-pk")
    inlines = [ItemPedidoInline]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
