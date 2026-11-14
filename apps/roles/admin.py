from django.contrib import admin, messages
from django.core.exceptions import ValidationError

from .models import Permiso, Rol


@admin.register(Rol)
class RolAdmin(admin.ModelAdmin):
    """
    Herramienta de respaldo durante el desarrollo: de un rol se modifican solo
    el nombre y la descripción, con la operación del modelo. No se agregan
    roles (el alta tiene su pantalla) ni se borra ninguno.
    """

    list_display = ("nombre_rol", "descripcion", "baja")
    list_filter = ("baja",)
    search_fields = ("nombre_rol",)
    fields = ("nombre_rol", "descripcion", "permisos", "baja")
    readonly_fields = ("permisos", "baja")
    actions = ["dar_de_baja"]

    def has_add_permission(self, request):
        return False

    def has_delete_permission(self, request, obj=None):
        return False

    def has_change_permission(self, request, obj=None):
        # El rol de gerente y un rol dado de baja solo se consultan.
        if obj is not None and (obj.es_gerente or obj.baja):
            return False
        return super().has_change_permission(request, obj)

    def save_model(self, request, obj, form, change):
        """
        Guarda los cambios con la operación del modelo, como la pantalla. Los
        permisos se ven pero no se cambian desde el admin: se conservan los que
        el rol ya tiene.
        """
        datos = form.cleaned_data
        rol = Rol.objects.get(pk=obj.pk)
        rol.modificar(datos["nombre_rol"], datos["descripcion"], list(rol.permisos.all()))

    @admin.action(description="Dar de baja los seleccionados")
    def dar_de_baja(self, request, queryset):
        """Da de baja cada rol con su operación del modelo e informa lo que no se pudo."""
        for rol in queryset:
            try:
                rol.dar_baja()
            except ValidationError as error:
                self.message_user(request, f"{rol}: {' '.join(error.messages)}", messages.ERROR)
            else:
                self.message_user(request, f"{rol}: dado de baja.")


@admin.register(Permiso)
class PermisoAdmin(admin.ModelAdmin):
    """Los permisos son fijos: solo se consultan."""

    list_display = ("nombre", "descripcion")

    def has_add_permission(self, request):
        return False

    def has_change_permission(self, request, obj=None):
        return False

    def has_delete_permission(self, request, obj=None):
        return False
