import logging
from datetime import timedelta

from django import forms
from django.core.cache import cache
from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol

from .auditoria import registrar_bloqueo
from .models import Registro, Usuario

fallas = logging.getLogger(__name__)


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
      queda bloqueado 20 segundos: durante el bloqueo se rechaza cualquier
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
                "Demasiados intentos fallidos. Intente nuevamente en 20 segundos.",
                code="bloqueo",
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
                # El bloqueo dura 20 segundos desde el quinto fallo.
                cache.set(clave_bloqueo, True, 20)
                cache.delete(clave_intentos)
                # El dispositivo queda bloqueado igual aunque falle el log.
                try:
                    registrar_bloqueo(
                        self.dispositivo, correo, 5, timezone.now() + timedelta(seconds=20)
                    )
                except Exception as falla:
                    fallas.exception("No se pudo registrar el bloqueo de %s.", self.dispositivo)
                    exito, error = False, str(falla)
                else:
                    exito, error = True, None
                operacion_realizada.send_robust(
                    sender=None,
                    usuario=None,
                    operacion="Inicio de sesión bloqueado",
                    detalle=(
                        f"5 intentos fallidos desde el dispositivo {self.dispositivo}, "
                        f"con el correo {correo}."
                    ),
                    exito=exito,
                    error=error,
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


class AvisosLoginForm(forms.Form):
    """
    Las marcas que el sistema agrega a la dirección del inicio de sesión para
    mostrar un aviso: sesion_vencida=1 cuando un pedido llegó sin sesión, y
    registro=pendiente después de registrarse.

    Cada campo queda en True solo con el valor exacto que pone el sistema, sin
    quitar los espacios de los extremos (con espacios no es el mismo valor). La
    dirección puede escribirse a mano, así que ningún valor da error: sin la
    marca o con otro valor, el campo queda en False, y si algo no se puede
    validar (por ejemplo, un carácter nulo), el formulario no es válido y no se
    muestra ningún aviso.
    """

    sesion_vencida = forms.CharField(required=False, strip=False)
    registro = forms.CharField(required=False, strip=False)

    def clean_sesion_vencida(self):
        return self.cleaned_data["sesion_vencida"] == "1"

    def clean_registro(self):
        return self.cleaned_data["registro"] == "pendiente"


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

    Los datos se controlan como un registro (Registro.validar_registro), sin
    guardar nada: con las reglas y los mensajes del usuario (los obligatorios,
    los formatos, los largos, el DNI y el correo repetidos y los requisitos de
    la contraseña) y los registros sin confirmar con el mismo DNI o correo.
    Por eso los campos no son obligatorios en el formulario: el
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
            Registro.validar_registro(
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


class VueltaDeGoogleForm(forms.Form):
    """
    Lo que Google manda en la dirección de vuelta: el código para pedir los
    datos de la persona (code), el código de la ida (state) y, si la persona
    canceló o algo falló, el motivo (error). Es válido solo si no hay error,
    llegó el código y el state coincide con el guardado en la sesión al ir a
    Google. La dirección puede escribirse a mano: lo que no corresponde deja el
    formulario inválido, sin más detalle.
    """

    code = forms.CharField(required=False, strip=False)
    state = forms.CharField(required=False, strip=False)
    error = forms.CharField(required=False, strip=False)

    def __init__(self, *args, state_guardado=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.state_guardado = state_guardado

    def clean(self):
        datos = super().clean()
        if (
            datos.get("error")
            or not datos.get("code")
            or not self.state_guardado
            or datos.get("state") != self.state_guardado
        ):
            raise ValidationError("No se pudo completar el ingreso con Google.")
        return datos


class RegistroConGoogleForm(forms.Form):
    """
    Formulario del registro con Google: el nombre y el apellido (vienen de
    Google y se pueden corregir), el DNI, el teléfono y la dirección. El correo
    no es un campo: es el de Google, que se recibe aparte y no se puede
    cambiar. Los datos se controlan con Usuario.validar_registro_con_google,
    con las reglas y los mensajes del usuario; cada error, debajo de su campo,
    y los del correo, arriba.
    """

    nombre_usuario = forms.CharField(required=False)
    apellido_usuario = forms.CharField(required=False)
    dni_usuario = forms.CharField(required=False)
    telefono_usuario = forms.CharField(required=False)
    direccion_usuario = forms.CharField(required=False)

    def __init__(self, *args, correo="", **kwargs):
        super().__init__(*args, **kwargs)
        self.correo = correo

    def clean(self):
        datos = self.cleaned_data
        try:
            Usuario.validar_registro_con_google(
                datos.get("nombre_usuario", ""),
                datos.get("apellido_usuario", ""),
                self.correo,
                datos.get("dni_usuario", ""),
                datos.get("telefono_usuario", ""),
                datos.get("direccion_usuario", ""),
            )
        except ValidationError as error:
            for campo, mensajes in error.message_dict.items():
                for mensaje in mensajes:
                    self.add_error(campo if campo in self.fields else None, mensaje)
        return self.cleaned_data


class RolesUsuarioForm(forms.Form):
    """
    Los roles que el gerente le asigna a un usuario y el texto con el que busca
    en la tabla de la ventana.

    Los roles pueden quedar vacíos: el usuario puede quedar sin roles. Un rol
    que no existe se informa como tal; el de gerente y uno dado de baja no se
    pueden asignar, y se informan con los mensajes del usuario. En esos dos
    casos los demás roles elegidos se conservan en cleaned_data, para que la
    ventana los siga mostrando seleccionados junto al error.
    """

    q = forms.CharField(required=False)
    roles = forms.ModelMultipleChoiceField(
        queryset=Rol.objects.all(),
        required=False,
        error_messages={
            "invalid_choice": "El rol seleccionado no existe.",
            "invalid_pk_value": "El rol seleccionado no existe.",
        },
    )

    def clean(self):
        datos = super().clean()
        if "roles" not in datos:
            return datos
        asignables = []
        for rol in datos["roles"]:
            if rol.es_gerente:
                self.add_error(None, "El rol de gerente no se puede asignar.")
            elif rol.baja:
                self.add_error(
                    None,
                    f"No se puede asignar el rol {rol.nombre_rol}: está dado de baja.",
                )
            else:
                asignables.append(rol)
        datos["roles"] = asignables
        return datos


class ConfirmacionContrasenaForm(forms.Form):
    """
    Le pide al gerente que vuelva a escribir su contraseña antes de dar de baja
    a un usuario. La contraseña se compara con la guardada cifrada: nunca se
    descifra ni queda expuesta.
    """

    password = forms.CharField(
        strip=False,
        error_messages={"required": "La contraseña es obligatoria."},
    )

    def __init__(self, *args, usuario=None, **kwargs):
        # El usuario que hace la operación: su contraseña es la que se controla.
        self.usuario = usuario
        super().__init__(*args, **kwargs)

    def clean_password(self):
        password = self.cleaned_data["password"]
        if self.usuario is None or not self.usuario.check_password(password):
            raise ValidationError("La contraseña es incorrecta.")
        return password


class DatosPropiosForm(forms.ModelForm):
    """
    Los datos que cada usuario modifica de su propia cuenta: el nombre, el
    apellido, el teléfono y la dirección. Cualquier otro dato que se envíe (el
    DNI, el correo, la contraseña, los roles, el estado) se ignora, porque el
    formulario no lo tiene.

    Las reglas de cada dato y sus mensajes son los del usuario (el formulario
    no agrega los suyos), y cada dato se toma sin los espacios de los extremos.
    """

    class Meta:
        model = Usuario
        fields = [
            "nombre_usuario",
            "apellido_usuario",
            "telefono_usuario",
            "direccion_usuario",
        ]
        labels = {
            "nombre_usuario": "Nombre",
            "apellido_usuario": "Apellido",
            "telefono_usuario": "Teléfono",
            "direccion_usuario": "Dirección",
        }
        # Las mismas ayudas que la pantalla del registro.
        widgets = {
            "nombre_usuario": forms.TextInput(attrs={"placeholder": "Ingrese su nombre"}),
            "apellido_usuario": forms.TextInput(attrs={"placeholder": "Ingrese su apellido"}),
            "telefono_usuario": forms.TextInput(attrs={"placeholder": "Ingrese su teléfono"}),
            "direccion_usuario": forms.TextInput(
                attrs={"placeholder": "Calle, número y localidad"}
            ),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Los datos obligatorios y los largos máximos se informan con los
        # mensajes del usuario. Donde el usuario no tiene un mensaje para el
        # largo (el teléfono, limitado por su formato), el largo lo controla el
        # modelo.
        for nombre, campo in self.fields.items():
            mensajes = Usuario._meta.get_field(nombre).error_messages
            campo.error_messages["required"] = mensajes["blank"]
            if "max_length" in mensajes:
                campo.error_messages["max_length"] = mensajes["max_length"]
            else:
                campo.max_length = None
                campo.validators = [
                    validador
                    for validador in campo.validators
                    if not isinstance(validador, MaxLengthValidator)
                ]
