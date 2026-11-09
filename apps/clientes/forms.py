from decimal import Decimal, InvalidOperation

from django import forms
from django.core.exceptions import ValidationError
from django.core.validators import MaxLengthValidator

from .models import Cliente, disponible_texto, por_peso


class FiltroClientesForm(forms.Form):
    """
    La búsqueda de la lista de clientes: el texto buscado y dónde buscarlo
    (por nombre o por DNI). Llegan en la dirección y pueden escribirse a mano,
    así que ningún valor da error: un campo desconocido busca por nombre, y la
    búsqueda se toma sin los espacios de los extremos.
    """

    q = forms.CharField(required=False)
    campo = forms.CharField(required=False)

    def clean_campo(self):
        return "dni" if self.cleaned_data["campo"] == "dni" else "nombre"

    def filtros(self):
        """La búsqueda validada; el dato que no se pudo validar, con su valor por defecto."""
        self.is_valid()
        return {"q": "", "campo": "nombre", **self.cleaned_data}


class ClienteAltaForm(forms.ModelForm):
    """
    Formulario del alta de un cliente. Las reglas de cada dato y sus mensajes
    son los del modelo (el formulario no agrega los suyos), y cada dato se toma
    sin los espacios de los extremos. Los datos llevan los nombres del modelo
    relacional, como en los contratos.
    """

    class Meta:
        model = Cliente
        fields = [
            "nombre_cliente",
            "apellido_cliente",
            "dni_cliente",
            "correo_cliente",
            "telefono_cliente",
        ]
        labels = {
            "nombre_cliente": "Nombres",
            "apellido_cliente": "Apellido",
            "dni_cliente": "DNI",
            "correo_cliente": "Correo",
            "telefono_cliente": "Teléfono",
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Los datos obligatorios y los largos máximos se informan con los
        # mensajes del modelo. Donde el modelo no tiene un mensaje para el
        # largo (el DNI y el teléfono, limitados por su formato), el largo lo
        # controla el modelo.
        for nombre, campo in self.fields.items():
            mensajes = Cliente._meta.get_field(nombre).error_messages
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

    def validate_unique(self):
        """El DNI repetido lo informa el modelo, nombrando al cliente que lo tiene."""

    def agregar_errores(self, error):
        """
        Pasa al formulario los errores que informó el modelo al guardar, cada
        uno en su dato (los generales, arriba del formulario). Hace falta
        aunque el formulario ya validó todo: entre la validación y el guardado,
        otro usuario pudo registrar el mismo DNI o dar de baja al cliente.
        """
        if not hasattr(error, "error_dict"):
            self.add_error(None, error)
            return
        for campo, mensajes in error.message_dict.items():
            for mensaje in mensajes:
                self.add_error(campo if campo in self.fields else None, mensaje)


class ClienteModificacionForm(ClienteAltaForm):
    """
    Formulario de la modificación de un cliente: los mismos datos del alta,
    salvo el DNI, que no se modifica.
    """

    class Meta(ClienteAltaForm.Meta):
        fields = ["nombre_cliente", "apellido_cliente", "correo_cliente", "telefono_cliente"]


class ReservaClienteForm(forms.Form):
    """
    Lo que envía la página de reserva del enlace: los productos marcados
    (`producto`, con su código), la cantidad de cada fila (`cantidad_<código>`)
    y el precio y el porcentaje que la página mostró de cada uno
    (`precio_<código>` y `porcentaje_<código>`), solo para compararlos con los
    actuales: nunca se usan para la reserva.

    Se arma con la oferta del enlace (los productos que se pueden reservar,
    con lo disponible). Las filas sin marcar y los datos que el formulario no
    tiene se ignoran. Validado, deja en cleaned_data las cantidades
    ({código: cantidad}) y lo mostrado ({código: (precio, porcentaje)}) de los
    productos marcados.
    """

    def __init__(self, oferta, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.filas = {fila["producto"].cod_producto: fila for fila in oferta}
        # Un producto marcado que ya no se ofrece significa que la promoción
        # cambió desde que se abrió la página.
        self.fields["producto"] = forms.MultipleChoiceField(
            required=False,
            choices=[(codigo, codigo) for codigo in self.filas],
            error_messages={
                "invalid_choice": (
                    "Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla."
                )
            },
        )
        for codigo in self.filas:
            self.fields[f"cantidad_{codigo}"] = forms.CharField(required=False)
            self.fields[f"precio_{codigo}"] = forms.CharField(required=False)
            self.fields[f"porcentaje_{codigo}"] = forms.CharField(required=False)

    def cantidad_de(self, codigo):
        """
        La cantidad escrita en la fila del producto, controlada: la devuelve, o
        agrega el error en su campo y devuelve None.
        """
        fila = self.filas[codigo]
        campo = f"cantidad_{codigo}"
        texto = self.cleaned_data.get(campo, "")
        if not texto:
            self.add_error(campo, "La cantidad es obligatoria.")
            return None
        try:
            cantidad = Decimal(texto)
        except InvalidOperation:
            cantidad = None
        if cantidad is None or not cantidad.is_finite():
            self.add_error(campo, "La cantidad debe ser un número.")
            return None
        if cantidad <= 0:
            self.add_error(campo, "La cantidad debe ser mayor a 0.")
            return None
        # Se mira el exponente y no se hacen cuentas: un número enorme no las
        # soporta.
        exponente = cantidad.normalize().as_tuple().exponent
        if not por_peso(fila["producto"]) and exponente < 0:
            self.add_error(campo, "La cantidad de este producto debe ser entera.")
            return None
        if exponente < -2:
            self.add_error(campo, "La cantidad admite hasta dos decimales.")
            return None
        if cantidad > fila["disponible"]:
            self.add_error(campo, f"No hay unidades suficientes: hay {disponible_texto(fila)}.")
            return None
        return cantidad

    def mostrado_de(self, codigo):
        """
        El precio y el porcentaje que la página mostró del producto, si son los
        actuales; None si no se pueden leer o ya no lo son.
        """
        fila = self.filas[codigo]
        try:
            precio = Decimal(self.cleaned_data.get(f"precio_{codigo}", ""))
            porcentaje = int(self.cleaned_data.get(f"porcentaje_{codigo}", ""))
        except (InvalidOperation, ValueError):
            return None
        if not precio.is_finite():
            return None
        if (precio, porcentaje) != (fila["producto"].precio_venta, fila["porcentaje"]):
            return None
        return precio, porcentaje

    def clean(self):
        datos = super().clean()
        if self.has_error("producto"):
            return datos
        marcados = datos.get("producto") or []
        if not marcados:
            raise ValidationError("Seleccioná al menos un producto.")

        cantidades = {}
        mostrados = {}
        cambiaron = False
        for codigo in marcados:
            mostrado = self.mostrado_de(codigo)
            if mostrado is None:
                cambiaron = True
            else:
                mostrados[codigo] = mostrado
            cantidad = self.cantidad_de(codigo)
            if cantidad is not None:
                cantidades[codigo] = cantidad
        if cambiaron:
            self.add_error(
                None, "Los datos de la promoción cambiaron. Revisá tu reserva y volvé a enviarla."
            )
        datos["cantidades"] = cantidades
        datos["mostrados"] = mostrados
        return datos
