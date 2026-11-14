"""
Configuración del panel de administración para el módulo de Inventario.

El admin de Django sirve como herramienta de respaldo durante el desarrollo:
permite crear, editar y revisar productos sin depender de que las pantallas
propias del sistema estén terminadas. No es la interfaz que usará el negocio.

Las bajas son lógicas, como en el resto del sistema: nada se borra desde el
admin, y la baja se hace con la acción "Dar de baja", que usa la misma operación
del modelo que las pantallas (con sus controles).
"""

from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import (
    Categoria,
    FormulaCalculo,
    HistorialProducto,
    Lote,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    ProductoFraccionado,
    Tamano,
)


class BajaLogicaAdmin(admin.ModelAdmin):
    """
    Configuración común de lo que se da de baja de forma lógica: no se borra
    desde el admin, la marca de baja no se edita a mano y la baja se hace con la
    acción "Dar de baja", que llama a dar_baja() de cada registro.
    """

    actions = ["dar_de_baja"]

    def has_delete_permission(self, request, obj=None):
        return False

    def get_readonly_fields(self, request, obj=None):
        return (*super().get_readonly_fields(request, obj), "baja")

    @admin.action(description="Dar de baja los seleccionados")
    def dar_de_baja(self, request, queryset):
        """Da de baja cada registro con su operación del modelo e informa lo que no se pudo."""
        for obj in queryset:
            try:
                obj.dar_baja()
            except ValidationError as error:
                self.message_user(request, f"{obj}: {' '.join(error.messages)}", messages.ERROR)
            else:
                self.message_user(request, f"{obj}: dado de baja.")


class ClasificacionAdmin(BajaLogicaAdmin):
    """
    Configuración común a las cuatro clasificaciones de producto.

    Categoría, marca, modelo y tamaño son estructuralmente idénticas —un nombre
    único entre las activas— así que comparten la misma configuración en lugar
    de repetirla cuatro veces.
    """

    list_display = ("nombre", "cantidad_productos", "baja")
    list_filter = ("baja",)
    search_fields = ("nombre",)
    ordering = ("nombre",)

    @admin.display(description="Productos asignados")
    def cantidad_productos(self, obj):
        """
        Cuántos productos activos usan esta clasificación. Es el dato que
        determina si puede darse de baja: una con productos activos no se da de
        baja hasta reasignarlos.
        """
        return obj.productos_asignados().count()


@admin.register(Categoria)
class CategoriaProductoAdmin(ClasificacionAdmin):
    pass


@admin.register(Marca)
class MarcaProductoAdmin(ClasificacionAdmin):
    pass


@admin.register(Modelo)
class ModeloProductoAdmin(ClasificacionAdmin):
    pass


@admin.register(Tamano)
class TamanoProductoAdmin(ClasificacionAdmin):
    pass


@admin.register(ProductoEmpaquetado)
class ProductoEmpaquetadoAdmin(BajaLogicaAdmin):
    list_display = (
        "cod_producto",
        "nombre",
        "marca",
        "categoria",
        "tamano",
        "precio_venta",
        "cant_stock",
        "umbral_minimo",
        "estado_stock",
        "es_fraccionable",
        "baja",
    )
    list_filter = (
        "estado_stock",
        "categoria",
        "marca",
        "es_fraccionable",
        "es_expirable",
        "tipo_medicion",
        "baja",
    )
    search_fields = ("cod_producto", "nombre", "marca__nombre", "modelo__nombre")
    ordering = ("nombre",)

    # Las cuatro clasificaciones son claves foráneas, así que sin esto Django
    # consultaría cada una por separado en cada fila del listado.
    list_select_related = ("marca", "categoria", "tamano", "modelo")

    # Campos que el sistema calcula y nadie debe cargar a mano:
    #   - precio_venta: lo determina la fórmula vigente
    #   - estado_stock: lo recalcula save() a partir del stock y el umbral
    #   - tipo_producto: lo asigna save() según la subclase
    readonly_fields = ("precio_venta", "estado_stock", "tipo_producto")

    def get_readonly_fields(self, request, obj=None):
        """
        Al modificar un producto existente, solo se editan los datos que permite
        la pantalla de modificación: el código, la medición, el contenido del
        paquete, si es fraccionable o expirable y el stock se cargan únicamente
        en el alta (el stock lo cambian después los procesos del sistema).
        """
        if obj is None:
            return self.readonly_fields
        return (
            *self.readonly_fields,
            "cod_producto",
            "es_fraccionable",
            "tipo_medicion",
            "cant_paquete",
            "es_expirable",
            "cant_stock",
        )

    def has_change_permission(self, request, obj=None):
        """Un producto dado de baja solo se consulta."""
        if obj is not None and obj.baja:
            return False
        return super().has_change_permission(request, obj)

    def save_model(self, request, obj, form, change):
        """
        El alta guarda como siempre. La modificación usa las operaciones del
        modelo, como la pantalla: guardan el stock de la base y rechazan un
        producto dado de baja mientras tanto.
        """
        if not change:
            super().save_model(request, obj, form, change)
            return
        datos = form.cleaned_data
        obj.modificar(
            nombre=datos["nombre"],
            marca=datos["marca"],
            modelo=datos["modelo"],
            categoria=datos["categoria"],
            tamano=datos["tamano"],
            precio_compra=datos["precio_compra"],
            cant_reposicion=datos["cant_reposicion"],
        )
        obj.modificar_umbral(datos["umbral_minimo"])

    fieldsets = (
        (
            "Identificación",
            {
                "fields": (
                    "cod_producto",
                    "nombre",
                    "marca",
                    "modelo",
                    "categoria",
                    "tamano",
                ),
            },
        ),
        (
            "Precios",
            {
                "fields": ("precio_compra", "precio_venta"),
                "description": (
                    "El precio de venta no se carga a mano: resulta de aplicar "
                    "la fórmula vigente sobre el precio de compra."
                ),
            },
        ),
        (
            "Fraccionamiento",
            {
                "fields": ("es_fraccionable", "tipo_medicion", "cant_paquete"),
                "description": (
                    "El producto fraccionado de un paquete fraccionable se da de "
                    'alta aparte, en "Productos fraccionados", eligiendo este '
                    "paquete como origen."
                ),
            },
        ),
        (
            "Stock",
            {
                "fields": (
                    "cant_stock",
                    "umbral_minimo",
                    "cant_reposicion",
                    "estado_stock",
                ),
            },
        ),
        (
            "Control",
            {
                "fields": ("es_expirable", "baja", "tipo_producto"),
            },
        ),
    )


@admin.register(ProductoFraccionado)
class ProductoFraccionadoAdmin(admin.ModelAdmin):
    list_display = (
        "cod_producto",
        "nombre",
        "producto_origen",
        "precio_venta",
        "cant_stock",
        "baja",
    )
    list_filter = ("categoria", "marca", "es_expirable", "tipo_medicion", "baja")
    search_fields = ("cod_producto", "nombre", "producto_origen__nombre")
    ordering = ("nombre",)

    list_select_related = ("marca", "categoria", "producto_origen")

    # Todos los campos que el fraccionado hereda de su paquete de origen son de
    # solo lectura: se copian al guardar mediante sincronizar_con_origen(), y
    # editarlos acá tendría el efecto de que el próximo guardado los pisara.
    # La baja tampoco se edita: el fraccionado se da de baja junto con su
    # paquete.
    #
    # Solo el nombre y el código son propios y editables. El stock lo cambian
    # los procesos del sistema (fraccionamiento, ventas, pedidos).
    readonly_fields = (
        "marca",
        "modelo",
        "categoria",
        "tamano",
        "tipo_medicion",
        "es_expirable",
        "precio_venta",
        "tipo_producto",
        "baja",
        "cant_stock",
    )

    def get_readonly_fields(self, request, obj=None):
        """
        Al modificar un fraccionado existente, solo se edita el nombre, como en
        la pantalla de modificación: el código y el paquete de origen se cargan
        únicamente en el alta.
        """
        if obj is None:
            return self.readonly_fields
        return (*self.readonly_fields, "cod_producto", "producto_origen")

    def has_change_permission(self, request, obj=None):
        """Un producto dado de baja solo se consulta."""
        if obj is not None and obj.baja:
            return False
        return super().has_change_permission(request, obj)

    def save_model(self, request, obj, form, change):
        """
        El alta guarda como siempre. La modificación usa la operación del
        modelo, como la pantalla.
        """
        if not change:
            super().save_model(request, obj, form, change)
            return
        obj.modificar(form.cleaned_data["nombre"])

    # El paquete de origen se muestra como cuadro de búsqueda en vez de un
    # desplegable: con cientos de productos en el inventario, una lista con
    # todos ellos sería inmanejable.
    raw_id_fields = ("producto_origen",)

    fieldsets = (
        (
            "Identificación",
            {
                "fields": ("cod_producto", "nombre"),
            },
        ),
        (
            "Heredado del paquete de origen",
            {
                "fields": (
                    "producto_origen",
                    "marca",
                    "modelo",
                    "categoria",
                    "tamano",
                    "tipo_medicion",
                    "es_expirable",
                ),
                "description": (
                    "Estos datos no se editan acá: se copian del paquete de "
                    "origen cada vez que el fraccionado se guarda."
                ),
            },
        ),
        (
            "Precio y stock",
            {
                "fields": ("precio_venta", "cant_stock"),
                "description": (
                    "El precio de venta resulta de dividir el del paquete de "
                    "origen por su contenido."
                ),
            },
        ),
        (
            "Control",
            {
                "fields": ("baja", "tipo_producto"),
            },
        ),
    )

    # El fraccionado no se borra: se da de baja junto con su paquete.
    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(FormulaCalculo)
class FormulaCalculoAdmin(admin.ModelAdmin):
    list_display = ("iva", "ganancia", "factor")
    readonly_fields = ("factor", "expresion")

    # Es un singleton: no debe poder crearse una segunda configuración ni
    # borrarse la existente, porque sin fórmula el sistema no puede calcular
    # ningún precio de venta.
    def has_add_permission(self, request):
        return not FormulaCalculo.objects.exists()

    def has_delete_permission(self, request, obj=None):
        return False

    def save_model(self, request, obj, form, change):
        """
        Guarda la fórmula con la misma operación del modelo que la pantalla:
        modificar() registra los parámetros y recalcula todos los precios de
        venta en una sola transacción. Si algún precio superaría el máximo, no
        se aplica nada y se informa el error.
        """
        try:
            obj.modificar(form.cleaned_data["iva"], form.cleaned_data["ganancia"])
        except ValidationError as error:
            self.message_user(request, " ".join(error.messages), messages.ERROR)
        else:
            self.message_user(
                request, "Se recalcularon los precios de venta de todos los productos."
            )


@admin.register(HistorialProducto)
class HistorialProductoAdmin(admin.ModelAdmin):
    """
    El historial de cambios de los productos, solo para consultar: lo registra
    el sistema al dar de alta o modificar un producto, y no se edita a mano.
    """

    list_display = (
        "fecha_hora",
        "cod_producto",
        "nombre",
        "tipo_producto",
        "precio_venta",
        "precio_compra",
        "umbral_minimo",
        "cant_reposicion",
    )
    list_filter = ("tipo_producto",)
    search_fields = ("cod_producto", "nombre")
    date_hierarchy = "fecha_hora"
    ordering = ("-fecha_hora", "-pk")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(Lote)
class LoteAdmin(admin.ModelAdmin):
    """Los lotes solo se consultan: se cargan y modifican desde la ventana de los lotes."""

    list_display = ("producto", "cant_unidades", "fecha_expiracion")
    list_select_related = ("producto",)
    ordering = ("producto__nombre", "fecha_expiracion")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
