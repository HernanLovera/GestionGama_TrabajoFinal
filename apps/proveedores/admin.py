"""
Configuración del panel de administración para el módulo de Proveedores.

Como el de clientes y el de descuentos, el admin sirve como herramienta de
respaldo durante el desarrollo, no es la interfaz que usará el negocio. De un
proveedor se modifican solo el nombre, la dirección y el teléfono, con la misma
operación del modelo que la pantalla (y sus mismos controles y mensajes); el
correo y la baja se consultan, y un proveedor dado de baja solo se consulta. No
se agrega (el alta lleva el catálogo) ni se borra: la baja es lógica y se hace
con la acción "Dar de baja", que usa la operación del modelo. Los catálogos, los
archivos, las consultas y las respuestas solo se consultan. Nada de lo que se
hace desde el admin se anuncia.
"""

from django.contrib import admin, messages
from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator

from .models import (
    ArchivoExcel,
    CatalogoPrecios,
    Consulta,
    ItemCatalogoPrecios,
    ItemConsulta,
    Proveedor,
    RespuestaProveedor,
)


@admin.register(Proveedor)
class ProveedorAdmin(admin.ModelAdmin):
    list_display = (
        "nombre_proveedor",
        "correo_proveedor",
        "telefono_proveedor",
        "direccion_proveedor",
        "baja",
    )
    list_filter = ("baja",)
    search_fields = ("nombre_proveedor", "correo_proveedor")
    ordering = ("nombre_proveedor",)
    fields = (
        "nombre_proveedor",
        "correo_proveedor",
        "direccion_proveedor",
        "telefono_proveedor",
        "baja",
    )
    readonly_fields = ("correo_proveedor", "baja")
    actions = ["dar_de_baja"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        # Un proveedor dado de baja ya no se modifica: solo se consulta.
        if obj is not None and obj.baja:
            return False
        return super().has_change_permission(request, obj)

    def formfield_for_dbfield(self, db_field, request, **kwargs):
        """
        Los datos obligatorios y los largos máximos se informan con los
        mensajes del modelo, como en la pantalla. Donde el modelo no tiene un
        mensaje para el largo (el teléfono, limitado por su formato), el largo
        lo controla el modelo.
        """
        campo = super().formfield_for_dbfield(db_field, request, **kwargs)
        if campo is None or db_field.name not in self.fields:
            return campo
        mensajes = db_field.error_messages
        if campo.required and "blank" in mensajes:
            campo.error_messages["required"] = mensajes["blank"]
        if "max_length" in mensajes:
            campo.error_messages["max_length"] = mensajes["max_length"]
        elif getattr(campo, "max_length", None) is not None:
            campo.max_length = None
            campo.validators = [
                validador
                for validador in campo.validators
                if not isinstance(validador, MaxLengthValidator)
            ]
        return campo

    def save_model(self, request, obj, form, change):
        """Guarda los cambios con la operación del modelo, como la pantalla."""
        datos = form.cleaned_data
        Proveedor.objects.get(pk=obj.pk).modificar(
            datos["nombre_proveedor"],
            datos["direccion_proveedor"],
            datos["telefono_proveedor"],
        )

    @admin.action(description="Dar de baja los seleccionados")
    def dar_de_baja(self, request, queryset):
        """Da de baja cada proveedor con su operación del modelo e informa lo que no se pudo."""
        for proveedor in queryset:
            try:
                proveedor.dar_baja()
            except ValidationError as error:
                self.message_user(
                    request, f"{proveedor}: {' '.join(error.messages)}", messages.ERROR
                )
            else:
                self.message_user(request, f"{proveedor}: dado de baja.")


# ---------------------------------------------------------------------------- el catálogo


class ItemCatalogoPreciosInline(admin.TabularInline):
    """Las filas del catálogo, dentro del catálogo: de solo lectura, como el catálogo."""

    model = ItemCatalogoPrecios
    fields = ("cod_prod_prov", "cod_producto", "nombre_producto", "precio_compra")
    extra = 0


@admin.register(CatalogoPrecios)
class CatalogoPreciosAdmin(admin.ModelAdmin):
    """Los catálogos de precios, con sus filas; solo se consultan."""

    list_display = ("proveedor",)
    list_select_related = ("proveedor",)
    ordering = ("proveedor__nombre_proveedor",)
    inlines = [ItemCatalogoPreciosInline]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


@admin.register(ArchivoExcel)
class ArchivoExcelAdmin(admin.ModelAdmin):
    """Los archivos de catálogo subidos; solo se consultan."""

    list_display = ("nombre_archivo", "proveedor", "fecha_subida", "mas_reciente")
    list_select_related = ("proveedor",)
    ordering = ("-fecha_subida",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


# ---------------------------------------------------------------------------- las consultas


class RespuestaProveedorInline(admin.TabularInline):
    """Las respuestas, dentro de la consulta: de solo lectura, como la consulta."""

    model = RespuestaProveedor
    # La huella del código del enlace no se muestra: no sirve para nada en el admin.
    fields = ("proveedor", "estado", "enviado", "fecha_hora_respuesta", "precio_total_consulta")
    extra = 0


@admin.register(Consulta)
class ConsultaAdmin(admin.ModelAdmin):
    """Las consultas de disponibilidad, con sus respuestas; solo se consultan."""

    list_display = ("cod_consulta", "fecha_hora_creacion", "usuario", "es_automatica", "estado")
    list_select_related = ("usuario",)
    list_filter = ("estado",)
    search_fields = ("cod_consulta",)
    ordering = ("-fecha_hora_creacion",)
    inlines = [RespuestaProveedorInline]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False


class ItemConsultaInline(admin.TabularInline):
    """Los productos de la respuesta, dentro de la respuesta: de solo lectura, como la respuesta."""

    model = ItemConsulta
    fields = ("producto", "cant_solicitada", "hay_disponible", "precio_unit", "precio_total")
    extra = 0


@admin.register(RespuestaProveedor)
class RespuestaProveedorAdmin(admin.ModelAdmin):
    """Las respuestas de los proveedores, con sus productos; solo se consultan."""

    list_display = ("consulta", "proveedor", "estado", "enviado", "fecha_hora_respuesta")
    list_select_related = ("consulta", "proveedor")
    ordering = ("consulta__cod_consulta", "proveedor__nombre_proveedor")
    # La huella del código del enlace no se muestra: no sirve para nada en el admin.
    fields = (
        "consulta",
        "proveedor",
        "estado",
        "enviado",
        "fecha_hora_respuesta",
        "precio_total_consulta",
    )
    inlines = [ItemConsultaInline]

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
