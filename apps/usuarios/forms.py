from django import forms
from django.core.cache import cache
from django.core.exceptions import ValidationError

from apps.comun.operaciones import operacion_realizada

from .models import Usuario


class LoginForm(forms.Form):
    """
    Formulario del inicio de sesión: el correo y la contraseña.

    Además de los datos obligatorios, controla las credenciales y el bloqueo
    del dispositivo:

    - Un correo que no corresponde a ninguna cuenta y una contraseña incorrecta
      se informan con el mismo mensaje, sin decir cuál de los dos falló: así no
      se puede averiguar qué correos están registrados.
    - El estado de la cuenta (pendiente o dada de baja) se informa solo si la
      contraseña es correcta, por la misma razón.
    - Después de 5 intentos seguidos con credenciales inválidas, el dispositivo
      queda bloqueado 5 minutos: durante el bloqueo se rechaza cualquier
      intento, sin controlar las credenciales ni contarlo. Al empezar el
      bloqueo se avisa al gerente.

    Los intentos se cuentan en la caché, por la dirección del dispositivo que
    recibe el formulario. Si el inicio de sesión es correcto, la cuenta vuelve
    a cero y el usuario queda en self.usuario.
    """

    correo = forms.CharField(
        label="Correo electrónico",
        error_messages={"required": "El correo es obligatorio."},
    )
    contrasena = forms.CharField(
        label="Contraseña",
        strip=False,
        widget=forms.PasswordInput,
        error_messages={"required": "La contraseña es obligatoria."},
    )

    def __init__(self, *args, dispositivo, **kwargs):
        super().__init__(*args, **kwargs)
        self.dispositivo = dispositivo
        self.usuario = None

    def clean(self):
        clave_bloqueo = f"inicio_de_sesion:bloqueo:{self.dispositivo}"
        clave_intentos = f"inicio_de_sesion:intentos:{self.dispositivo}"
        if cache.get(clave_bloqueo):
            raise ValidationError(
                "Demasiados intentos fallidos. Intente nuevamente en 5 minutos.", code="bloqueo"
            )

        correo = self.cleaned_data.get("correo")
        contrasena = self.cleaned_data.get("contrasena")
        if correo is None or contrasena is None:
            # Falta algún dato: ya se informa en su campo, y no cuenta como intento.
            return self.cleaned_data

        usuario = Usuario.objects.filter(correo_usuario=correo).first()
        if usuario is None or not usuario.check_password(contrasena):
            intentos = (cache.get(clave_intentos) or 0) + 1
            if intentos >= 5:
                # El bloqueo dura 5 minutos (300 segundos) desde el quinto fallo.
                cache.set(clave_bloqueo, True, 300)
                cache.delete(clave_intentos)
                operacion_realizada.send_robust(
                    sender=None,
                    usuario=None,
                    operacion="Inicio de sesión bloqueado",
                    detalle=(
                        f"5 intentos fallidos desde el dispositivo {self.dispositivo}, "
                        f"con el correo {correo}."
                    ),
                    exito=True,
                    error=None,
                    solo_gerente=True,
                )
            else:
                # Sin vencimiento: los fallos se cuentan seguidos hasta que se
                # inicia sesión o se llega al bloqueo.
                cache.set(clave_intentos, intentos, None)
            raise ValidationError("Las credenciales son inválidas.", code="credenciales")

        if usuario.estado == Usuario.Estado.PENDIENTE:
            raise ValidationError(
                "Su registro todavía no fue aprobado por el gerente.", code="pendiente"
            )
        if not usuario.is_active:
            raise ValidationError("Su cuenta ya no está activa.", code="inactiva")

        cache.delete(clave_intentos)
        self.usuario = usuario
        return self.cleaned_data


class FiltroUsuariosForm(forms.Form):
    """
    La búsqueda y el filtro de la lista de usuarios: el texto buscado, dónde
    buscarlo (por nombre o por DNI) y el estado. Llegan en la dirección y pueden
    escribirse a mano, así que ningún valor da error: un campo desconocido busca
    por nombre, un estado desconocido no filtra, y un dato que no se puede
    validar (por ejemplo, con un carácter nulo) toma su valor por defecto.
    """

    q = forms.CharField(required=False)
    campo = forms.CharField(required=False)
    estado = forms.CharField(required=False)

    def clean_campo(self):
        return "dni" if self.cleaned_data["campo"] == "dni" else "nombre"

    def clean_estado(self):
        estado = self.cleaned_data["estado"]
        return estado if estado in Usuario.Estado.values else ""

    def filtros(self):
        """Lo validado; el dato que no se pudo validar, con su valor por defecto."""
        self.is_valid()
        return {"q": "", "campo": "nombre", "estado": "", **self.cleaned_data}


class RegistroForm(forms.Form):
    """
    Formulario del registro de una cuenta: los datos del usuario, la contraseña
    y su confirmación.

    Los datos se controlan con las reglas y los mensajes del usuario
    (Usuario.validar_registro), sin guardar nada: los obligatorios, los
    formatos, los largos, el DNI y el correo repetidos y los requisitos de la
    contraseña. Por eso los campos no son obligatorios en el formulario: el
    mensaje de un dato faltante es el del usuario. El formulario agrega solo la
    confirmación de la contraseña, que no es un dato del usuario.
    """

    nombre_usuario = forms.CharField(required=False)
    apellido_usuario = forms.CharField(required=False)
    dni_usuario = forms.CharField(required=False)
    telefono_usuario = forms.CharField(required=False)
    direccion_usuario = forms.CharField(required=False)
    correo_usuario = forms.CharField(required=False)
    contrasena_usuario = forms.CharField(required=False, strip=False)
    confirmacion_contrasena = forms.CharField(
        strip=False, error_messages={"required": "Debe repetir la contraseña."}
    )

    def clean(self):
        datos = self.cleaned_data
        contrasena = datos.get("contrasena_usuario", "")
        confirmacion = datos.get("confirmacion_contrasena")
        if confirmacion is not None and confirmacion != contrasena:
            self.add_error("confirmacion_contrasena", "Las contraseñas no coinciden.")
        try:
            Usuario.validar_registro(
                datos.get("nombre_usuario", ""),
                datos.get("apellido_usuario", ""),
                datos.get("dni_usuario", ""),
                datos.get("correo_usuario", ""),
                datos.get("telefono_usuario", ""),
                datos.get("direccion_usuario", ""),
                contrasena,
            )
        except ValidationError as error:
            # Cada error, debajo de su campo; los de la contraseña del usuario
            # (password), debajo del campo de la contraseña.
            for campo, mensajes in error.message_dict.items():
                destino = "contrasena_usuario" if campo == "password" else campo
                for mensaje in mensajes:
                    self.add_error(destino if destino in self.fields else None, mensaje)
        return self.cleaned_data
