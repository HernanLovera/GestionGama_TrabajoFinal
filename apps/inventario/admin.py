"""
Configuración del panel de administración para el módulo de Inventario.

El admin de Django sirve como herramienta de respaldo durante el desarrollo:
permite crear, editar y revisar productos sin depender de que las pantallas
propias del sistema estén terminadas. No es la interfaz que usará el negocio.
"""

from django.contrib import admin

from .models import ProductoEmpaquetado


@admin.register(ProductoEmpaquetado)
class ProductoEmpaquetadoAdmin(admin.ModelAdmin):
    list_display = (
        "codigo",
        "nombre",
        "marca",
        "categoria",
        "tamano",
        "precio_venta",
        "cantidad_stock",
        "umbral_minimo",
        "estado",
        "es_fraccionable",
        "activo",
    )
    list_filter = ("estado", "categoria", "marca", "es_fraccionable", "medicion", "activo")
    search_fields = ("codigo", "nombre", "marca", "modelo")
    ordering = ("nombre",)

    # Campos calculados por el sistema, no editables a mano:
    #   - precio_venta: lo determina la fórmula vigente (CU-08)
    #   - estado: lo recalcula save() a partir del stock y el umbral
    readonly_fields = ("precio_venta", "estado", "creado", "modificado")

    fieldsets = (
        (
            "Identificación",
            {
                "fields": ("codigo", "nombre", "marca", "modelo", "categoria", "tamano"),
            },
        ),
        (
            "Precios",
            {
                "fields": ("precio_compra", "precio_venta"),
            },
        ),
        (
            "Fraccionamiento",
            {
                "fields": ("es_fraccionable", "medicion", "cantidad_por_paquete"),
            },
        ),
        (
            "Stock",
            {
                "fields": ("cantidad_stock", "umbral_minimo", "estado"),
            },
        ),
        (
            "Control",
            {
                "fields": ("activo", "creado", "modificado"),
            },
        ),
    )
