"""
Configuración del panel de administración para el módulo de Inventario.

El admin de Django sirve como herramienta de respaldo durante el desarrollo:
permite crear, editar y revisar productos sin depender de que las pantallas
propias del sistema estén terminadas. No es la interfaz que usará el negocio.
"""

from django.contrib import admin

from .models import FormulaCalculo, ProductoEmpaquetado, ProductoFraccionado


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
                "fields": ("paquete_origen", "precio_venta"),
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


@admin.register(FormulaCalculo)
class FormulaCalculoAdmin(admin.ModelAdmin):
    list_display = ("iva", "ganancia", "factor", "modificado")
    readonly_fields = ("factor", "expresion", "modificado")

    # Es un singleton: no debe poder crearse una segunda configuración ni
    # borrarse la existente, porque sin fórmula el sistema no puede calcular
    # ningún precio de venta.
    def has_add_permission(self, request):
        return not FormulaCalculo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        """Al cambiar la fórmula, recalcula todos los precios (CU-09)."""
        super().save_model(request, obj, form, change)
        empaquetados, fraccionados = obj.recalcular_todos_los_precios()
        self.message_user(
            request,
            f"Se recalcularon {empaquetados} precios de empaquetados "
            f"y {fraccionados} de fraccionados.",
        )
