from django import forms

from .models import Rol


class FiltroRolesForm(forms.Form):
    """
    La búsqueda de la lista de roles: el texto buscado. Llega en la dirección y
    puede escribirse a mano, así que ningún valor da error: un dato que no se
    puede validar (por ejemplo, con un carácter nulo) busca sin texto.
    """

    q = forms.CharField(required=False)

    def filtros(self):
        """Lo validado; el dato que no se pudo validar, con su valor por defecto."""
        self.is_valid()
        return {"q": "", **self.cleaned_data}


class RolAltaForm(forms.ModelForm):
    """
    Formulario del alta de un rol: el nombre, la descripción y los permisos.
    Las reglas de cada dato y sus mensajes son los del rol (el nombre y la
    descripción, obligatorios y con su largo; el nombre, sin repetirse entre
    los roles activos), y el nombre y la descripción se toman sin los espacios
    de los extremos. El rol debe tener al menos un permiso.
    """

    class Meta:
        model = Rol
        fields = ["nombre_rol", "descripcion", "permisos"]

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Los datos obligatorios y los largos máximos se informan con los
        # mensajes del rol.
        for nombre in ("nombre_rol", "descripcion"):
            mensajes = Rol._meta.get_field(nombre).error_messages
            self.fields[nombre].error_messages["required"] = mensajes["blank"]
            self.fields[nombre].error_messages["max_length"] = mensajes["max_length"]
        self.fields["permisos"].error_messages[
            "required"
        ] = "El rol debe tener al menos un permiso."
