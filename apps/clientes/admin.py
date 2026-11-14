"""
Configuración del panel de administración para el módulo de Clientes.

Como el del inventario y el de descuentos, el admin sirve como herramienta de
respaldo durante el desarrollo, no es la interfaz que usará el negocio. De un
cliente se modifican solo el nombre, el apellido, el correo y el teléfono, con
la misma operación del modelo que la pantalla (y sus mismos controles); el DNI
y la baja se consultan, y un cliente dado de baja solo se consulta. No se
agrega (el alta tiene su pantalla y su correo de bienvenida) ni se borra: la
baja es lógica y se hace con la acción "Dar de baja", que usa la operación del
modelo. Desde el admin no se envía ningún correo. Los enlaces de reserva solo
se consultan.
"""

from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import Cliente, EnlaceReserva


@admin.register(Cliente)
class ClienteAdmin(admin.ModelAdmin):
    list_display = (
        "apellido_cliente",
        "nombre_cliente",
        "dni_cliente",
        "correo_cliente",
        "telefono_cliente",
        "baja",
    )
    list_filter = ("baja",)
    search_fields = ("nombre_cliente", "apellido_cliente", "dni_cliente")
    ordering = ("apellido_cliente", "nombre_cliente")
    fields = (
        "nombre_cliente",
        "apellido_cliente",
        "dni_cliente",
        "correo_cliente",
        "telefono_cliente",
        "baja",
    )
    readonly_fields = ("dni_cliente", "baja")
    actions = ["dar_de_baja", "reactivar"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        # Un cliente dado de baja ya no se modifica: solo se consulta.
        if obj is not None and obj.baja:
            return False
        return super().has_change_permission(request, obj)

    def save_model(self, request, obj, form, change):
        """Guarda los cambios con la operación del modelo, como la pantalla."""
        datos = form.cleaned_data
        Cliente.objects.get(pk=obj.pk).modificar(
            datos["nombre_cliente"],
            datos["apellido_cliente"],
            datos["correo_cliente"],
            datos["telefono_cliente"],
        )

    @admin.action(description="Dar de baja los seleccionados")
    def dar_de_baja(self, request, queryset):
        """Da de baja cada cliente con su operación del modelo e informa lo que no se pudo."""
        for cliente in queryset:
            try:
                cliente.dar_baja()
            except ValidationError as error:
                self.message_user(request, f"{cliente}: {' '.join(error.messages)}", messages.ERROR)
            else:
                self.message_user(request, f"{cliente}: dado de baja.")

    @admin.action(description="Reactivar los seleccionados")
    def reactivar(self, request, queryset):
        """Reactiva cada cliente con su operación del modelo e informa lo que no se pudo."""
        for cliente in queryset:
            try:
                cliente.reactivar()
            except ValidationError as error:
                self.message_user(request, f"{cliente}: {' '.join(error.messages)}", messages.ERROR)
            else:
                self.message_user(request, f"{cliente}: reactivado.")


@admin.register(EnlaceReserva)
class EnlaceReservaAdmin(admin.ModelAdmin):
    """Los enlaces de reserva enviados a los clientes; solo se consultan."""

    list_display = ("cliente", "descuento", "fecha_hora_envio", "enviado")
    list_select_related = ("cliente", "descuento")
    ordering = ("-fecha_hora_envio",)

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
