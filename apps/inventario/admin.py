"""
Configuración del panel de administración para el módulo de Inventario.

El admin de Django sirve como herramienta de respaldo durante el desarrollo:
permite crear, editar y revisar productos sin depender de que las pantallas
propias del sistema estén terminadas. No es la interfaz que usará el negocio.
"""

from django.contrib import admin

from .models import ProductoEmpaquetado, ProductoFraccionado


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


@admin.register(ProductoFraccionado)
class ProductoFraccionadoAdmin(admin.ModelAdmin):
    list_display = (
        "codigo",
        "nombre",
        "paquete_origen",
        "precio_compra_calculado",
        "precio_venta",
        "cantidad_stock",
        "estado",
        "activo",
    )
    list_filter = ("estado", "categoria", "marca", "medicion", "activo")
    search_fields = ("codigo", "nombre", "marca", "paquete_origen__nombre")
    ordering = ("nombre",)

    # Campos calculados por el sistema:
    #   - precio_venta: lo determina la fórmula vigente (CU-08)
    #   - estado: lo recalcula save() a partir del stock y el umbral
    #   - precio_compra_calculado: deriva del paquete de origen (RF-02)
    readonly_fields = (
        "precio_compra_calculado",
        "precio_venta",
        "estado",
        "creado",
        "modificado",
    )

    # El campo paquete_origen se muestra como cuadro de búsqueda en vez de un
    # desplegable: con cientos de productos en el inventario, un <select> con
    # todos ellos sería inmanejable.
    raw_id_fields = ("paquete_origen",)

    fieldsets = (
        (
            "Identificación",
            {
                "fields": ("codigo", "nombre", "marca", "modelo", "categoria", "tamano"),
            },
        ),
        (
            "Origen y precios",
            {
                "fields": ("paquete_origen", "precio_compra_calculado", "precio_venta"),
                "description": (
                    "El precio de compra no se carga a mano: se calcula dividiendo "
                    "el precio del paquete de origen por su contenido (RF-02)."
                ),
            },
        ),
        (
            "Stock",
            {
                "fields": ("medicion", "cantidad_stock", "umbral_minimo", "estado"),
            },
        ),
        (
            "Control",
            {
                "fields": ("activo", "creado", "modificado"),
            },
        ),
    )

    @admin.display(description="precio de compra (calculado)")
    def precio_compra_calculado(self, obj):
        """
        Muestra el precio de compra derivado del paquete de origen.

        Se define como método del admin y no se referencia la propiedad
        directamente porque el admin necesita una etiqueta legible y un manejo
        explícito del caso en que el paquete todavía no tenga precio cargado.
        """
        precio = obj.precio_compra
        if precio is None:
            return "—"
        return f"$ {precio} por {obj.unidad_texto}"
