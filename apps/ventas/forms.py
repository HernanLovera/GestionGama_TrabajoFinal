"""
Formularios del registro y de la anulación de una venta — Gestión Gama.

La venta en curso vive en la ventana: lo cargado (solo códigos y cantidades)
viaja oculto en cada pedido y el servidor arma la venta de nuevo. Cada botón de
la ventana envía su formulario, que controla lo que recibe y deja cada error en
su campo:

    AgregarProductoForm   "Agregar": la cantidad, el código y lo cargado.
    ConfirmarVentaForm    "Confirmar venta": el método de pago, el comentario y
                          lo cargado.
    CobroForm             "Confirmar el cobro": el comprobante firmado y la
                          casilla del cobro.
    CargasForm            volver y cancelar: solo lo cargado.
    QuitarProductoForm    quitar: lo cargado y el código del producto a quitar.

Al volver a mostrar la carga, el método de pago y el comentario que la ventana
reenvía se controlan con MetodoYComentarioForm, sin dar error.

El cobro con Mercado Pago: OrdenCajeroForm (la orden del cajero, en la consulta
del estado y al cancelar), SimularPagoForm (los botones de la simulación) y
AvisoPasarelaForm (los datos del aviso de la pasarela, ya con la firma
controlada).

La anulación tiene su propio formulario, AnularVentaForm: la razón y las notas.

Los filtros de la pestaña de ventas se controlan con FiltroVentasForm, y los de
la pestaña de reservas, con FiltroReservasForm: el estado, el cliente y el
código buscado.
"""

import json
from datetime import date
from decimal import Decimal, InvalidOperation

from django import forms
from django.core import signing
from django.core.exceptions import ValidationError

from apps.clientes.models import Cliente

from .models import OrdenPago, Reserva, Venta

ROTO = "No se pudo leer la venta en curso. Cárguela de nuevo."

# El comprobante que se confirma viaja firmado por el servidor.
FIRMA = "ventas.cobro"


def leer_cargas(texto):
    """
    Lo cargado que reenvía la ventana: una lista de pares [código, cantidad],
    con la cantidad como texto. Devuelve la lista de pares (código, Decimal), o
    None si no tiene ese formato (llegó roto o alterado).
    """
    try:
        datos = json.loads(texto or "[]")
    except ValueError:
        return None
    if not isinstance(datos, list):
        return None
    cargas = []
    for renglon in datos:
        if not (
            isinstance(renglon, list)
            and len(renglon) == 2
            and all(isinstance(dato, str) for dato in renglon)
        ):
            return None
        try:
            cantidad = Decimal(renglon[1])
        except InvalidOperation:
            return None
        # Una cantidad que no cabe en la base (hasta 999.999,99) solo llega alterada.
        if not cantidad.is_finite() or abs(cantidad) >= Decimal("1000000"):
            return None
        cargas.append((renglon[0], cantidad))
    return cargas


class CargasForm(forms.Form):
    """
    Lo cargado, como lo reenvía la ventana. Si no es una lista de códigos y
    cantidades, el error lleva el código "rotas": la ventana no lo muestra en
    el campo, sino que vuelve sin productos con el aviso.
    """

    cargas = forms.CharField(required=False)

    def clean_cargas(self):
        cargas = leer_cargas(self.cleaned_data["cargas"])
        if cargas is None:
            raise ValidationError(ROTO, code="rotas")
        # Lo cargado ya leído y controlado, aparte: si después se le marca un
        # error (por ejemplo, falta stock), Django lo saca de lo validado, y la
        # ventana lo necesita para volver a mostrarlo con ese error.
        self.cargas_leidas = cargas
        return cargas


class QuitarProductoForm(CargasForm):
    """
    Quitar un producto: lo cargado y el código del producto a quitar. Un código
    que no está en lo cargado, o que no se puede validar, no quita nada.
    """

    codigo = forms.CharField(required=False)


class MetodoYComentarioForm(forms.Form):
    """
    El método de pago y el comentario que la ventana reenvía al volver a
    mostrar la carga (agregar, quitar, volver, cancelar). No dan error: un
    método desconocido, o que no se puede validar, vuelve a "Efectivo"; el
    comentario se toma sin los espacios de los extremos, y si no se puede
    validar, vacío. Al confirmar la venta se controlan de verdad
    (ConfirmarVentaForm).
    """

    metodo_de_pago = forms.CharField(required=False)
    comentario = forms.CharField(required=False)

    def clean_metodo_de_pago(self):
        metodo = self.cleaned_data["metodo_de_pago"]
        return metodo if metodo in Venta.MetodoPago.values else Venta.MetodoPago.EFECTIVO

    def valores(self):
        """El método y el comentario validados; el que no se pudo validar, por defecto."""
        self.is_valid()
        return {"metodo_de_pago": Venta.MetodoPago.EFECTIVO, "comentario": "", **self.cleaned_data}


class AgregarProductoForm(CargasForm):
    """
    "Agregar" (o Enter en el código, que es lo que hace el escáner): la cantidad
    y el código del producto que se suma a lo cargado.

    Además de controlar cada campo, arma la venta para saber si el producto se
    puede agregar: primero solo (sumada a lo cargado, una cantidad inválida
    podría pasar inadvertida) y después con todo lo cargado, por el stock. El
    modelo informa sus errores en el código del producto; acá van en el campo
    del código. Si se puede agregar, lo cargado queda con el producto sumado.
    """

    cantidad = forms.CharField(error_messages={"required": "La cantidad debe ser un número."})
    codigo = forms.CharField(error_messages={"required": "Ingrese el código del producto."})

    def clean_cantidad(self):
        # Se acepta la coma decimal, que es la que se escribe en el teclado.
        try:
            cantidad = Decimal(self.cleaned_data["cantidad"].replace(",", "."))
        except InvalidOperation:
            raise ValidationError("La cantidad debe ser un número.") from None
        if not cantidad.is_finite():
            raise ValidationError("La cantidad debe ser un número.")
        # El tope de la cantidad en la base: number(8,2).
        if cantidad >= Decimal("1000000"):
            raise ValidationError("La cantidad no puede superar 999.999,99.")
        return cantidad

    def clean(self):
        datos = super().clean()
        if self.errors:
            return datos
        codigo, cantidad = datos["codigo"], datos["cantidad"]
        sumadas = dict(datos["cargas"])
        sumadas[codigo] = sumadas.get(codigo, Decimal("0")) + cantidad
        try:
            Venta.armar([(codigo, cantidad)])
            Venta.armar(list(sumadas.items()))
        except ValidationError as error:
            for mensaje in error.messages:
                self.add_error("codigo", mensaje)
        else:
            datos["cargas"] = list(sumadas.items())
        return datos


class ConfirmarVentaForm(CargasForm):
    """
    "Confirmar venta", con efectivo y con Mercado Pago: el método de pago, el
    comentario y lo cargado, que tiene que tener al menos un producto y poder
    armarse (el modelo controla cada producto y el stock). Los errores de lo
    cargado se muestran arriba de la lista del comprobante.
    """

    metodo_de_pago = forms.ChoiceField(
        choices=Venta.MetodoPago.choices,
        error_messages={
            "required": "Seleccione un método de pago.",
            "invalid_choice": "Seleccione un método de pago.",
        },
    )
    # Sin los espacios del principio y del final (un comentario de solo espacios
    # queda vacío).
    comentario = forms.CharField(
        required=False,
        max_length=200,
        error_messages={"max_length": "El comentario admite hasta 200 caracteres."},
    )

    def clean(self):
        datos = super().clean()
        if "cargas" not in datos:
            return datos
        if not datos["cargas"]:
            self.add_error("cargas", "Cargue al menos un producto.")
            return datos
        try:
            Venta.armar(datos["cargas"])
        except ValidationError as error:
            for mensaje in error.messages:
                self.add_error("cargas", mensaje)
        return datos


class CobroForm(forms.Form):
    """
    "Confirmar el cobro": el comprobante que firmó el servidor al mostrar la
    confirmación y la casilla de que el cobro fue efectuado.

    El comprobante vence a la hora de mostrarse la confirmación. Una firma que
    no coincide lleva el código "rotas" (se responde como lo cargado roto); una
    vencida, el código "vencida" (se vuelve a la carga). Si es válido, el campo
    queda con los datos del comprobante.
    """

    comprobante = forms.CharField(required=False)
    cobro_efectuado = forms.BooleanField(
        error_messages={"required": "Confirme que el cobro fue efectuado."}
    )

    def clean_comprobante(self):
        try:
            return signing.loads(self.cleaned_data["comprobante"], salt=FIRMA, max_age=3600)
        except signing.SignatureExpired:
            # La firma es del servidor pero pasó la hora: se guarda aparte lo que
            # tenía, para volver a la carga con eso.
            self.comprobante_vencido = signing.loads(self.cleaned_data["comprobante"], salt=FIRMA)
            raise ValidationError(
                "La confirmación venció. Confírmela de nuevo.", code="vencida"
            ) from None
        except signing.BadSignature:
            raise ValidationError(ROTO, code="rotas") from None


class AnularVentaForm(forms.Form):
    """
    "Aceptar", "Volver" y "Sí, anular" de la anulación: la razón, obligatoria y
    una de las tres, y las notas, opcionales y de hasta 200 caracteres, sin los
    espacios del principio y del final. Al anular, el modelo lo vuelve a
    controlar.
    """

    razon_anulacion = forms.ChoiceField(
        choices=Venta.RazonAnulacion.choices,
        error_messages={
            "required": "Seleccione la razón de la anulación.",
            "invalid_choice": "El valor '%(value)s' no es una opción válida.",
        },
    )
    notas_anulacion = forms.CharField(required=False, max_length=200)


class FiltroReservasForm(forms.Form):
    """
    Los filtros de la pestaña de reservas: el estado, el cliente y el código
    buscado. Todos son opcionales: vacíos, no restringen.

    El cliente se elige entre todos, también los dados de baja, para poder
    consultar sus reservas; se muestran como "Apellido, Nombre". El código se
    busca sin los espacios del principio y del final, y no puede ser más largo
    que un código.

    Un valor que no corresponde a ninguna opción (escrito a mano en la
    dirección) deja el formulario inválido, y la pantalla no muestra reservas.
    """

    estado = forms.ChoiceField(
        required=False,
        choices=[
            ("", "Todas"),
            (Reserva.Estado.PENDIENTE, "Pendientes"),
            (Reserva.Estado.CONFIRMADA, "Confirmadas"),
            (Reserva.Estado.ANULADA, "Anuladas"),
        ],
    )
    cliente = forms.ModelChoiceField(
        required=False,
        queryset=Cliente.objects.order_by("apellido_cliente", "nombre_cliente", "pk"),
        empty_label="Todos",
    )
    q = forms.CharField(required=False, max_length=30)


class FiltroVentasForm(forms.Form):
    """
    Los filtros de la pestaña de ventas: la pestaña, el estado, el cajero, la
    fecha, el método de pago y el código buscado. Llegan en la dirección y
    pueden escribirse a mano, así que ningún valor da error:

      - una pestaña desconocida muestra la de ventas (lo resuelve la vista,
        que solo pregunta si es la de reservas);
      - un estado, un cajero, una fecha o un método de pago que no corresponde
        a ninguno no encuentra ninguna venta;
      - un valor que no se puede validar (por ejemplo, con un carácter nulo)
        toma su valor por defecto, como si no se hubiera elegido;
      - la búsqueda se toma sin los espacios de los extremos.

    Además de los filtros como texto (para volver a marcarlos y para los
    enlaces de las páginas), deja el cajero como número y la fecha como día, y
    sin_resultados si el cajero o la fecha no corresponden a ninguno.
    """

    pestana = forms.CharField(required=False)
    estado = forms.CharField(required=False)
    cajero = forms.CharField(required=False)
    fecha = forms.CharField(required=False)
    metodo_de_pago = forms.CharField(required=False)
    q = forms.CharField(required=False)

    def filtros(self):
        """Los filtros validados; el que no se pudo validar, con su valor por defecto."""
        self.is_valid()
        filtros = {
            "pestana": "ventas",
            "estado": "",
            "cajero": "",
            "fecha": "",
            "metodo_de_pago": "",
            "q": "",
            **self.cleaned_data,
        }
        filtros["id_cajero"] = int(filtros["cajero"]) if filtros["cajero"].isdigit() else None
        try:
            filtros["dia"] = date.fromisoformat(filtros["fecha"]) if filtros["fecha"] else None
        except ValueError:
            filtros["dia"] = None
        filtros["sin_resultados"] = (filtros["cajero"] and filtros["id_cajero"] is None) or bool(
            filtros["fecha"] and filtros["dia"] is None
        )
        return filtros


class OrdenCajeroForm(forms.Form):
    """
    La orden del cobro con Mercado Pago que la ventana reenvía: su clave tiene
    que ser válida y la orden, del cajero. Sin la reserva, solo una orden de una
    venta común; con ella, solo la orden de esa reserva. Validado, deja la orden.
    """

    orden = forms.UUIDField(error_messages={"required": ROTO, "invalid": ROTO})

    def __init__(self, usuario, *args, reserva=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.usuario = usuario
        self.reserva = reserva

    def clean_orden(self):
        orden = OrdenPago.objects.filter(
            clave_cobro=self.cleaned_data["orden"], usuario=self.usuario, reserva=self.reserva
        ).first()
        if orden is None:
            raise ValidationError(ROTO)
        return orden


class SimularPagoForm(OrdenCajeroForm):
    """
    Los botones de la pasarela simulada: la orden del cajero y el resultado.
    Cualquier resultado que no sea "aprobado" cuenta como rechazado.
    """

    resultado = forms.CharField(required=False)

    def clean_resultado(self):
        return "aprobado" if self.cleaned_data["resultado"] == "aprobado" else "rechazado"

    def resultado_elegido(self):
        """El resultado validado; si no se pudo validar, rechazado."""
        return self.cleaned_data.get("resultado", "rechazado")


class AvisoPasarelaForm(forms.Form):
    """
    Los datos del aviso de la pasarela, una vez controlada la firma: la clave
    de la orden y el estado del pago. Los demás datos se ignoran: el monto y
    los productos salen siempre de la orden guardada.
    """

    orden = forms.UUIDField()
    estado = forms.ChoiceField(choices=[("aprobado", "aprobado"), ("rechazado", "rechazado")])


class AvisoMercadoPagoForm(forms.Form):
    """
    Los datos de un aviso de Mercado Pago: el tipo, que tiene que ser "order",
    y el identificador de la orden. Es lo único que se toma del aviso: el
    estado de la orden se le pregunta a Mercado Pago.
    """

    tipo = forms.ChoiceField(choices=[("order", "order")])
    orden = forms.CharField(max_length=40)


class ConfirmarReservaForm(forms.Form):
    """
    La confirmación de una reserva: el método de pago (efectivo o Mercado Pago)
    y, al registrar el cobro en efectivo, la casilla de que el cobro fue
    efectuado. Con la casilla, el único método válido es el efectivo: Mercado
    Pago se confirma con la pasarela.
    """

    metodo_de_pago = forms.ChoiceField(
        choices=[
            (Venta.MetodoPago.EFECTIVO, Venta.MetodoPago.EFECTIVO),
            (Venta.MetodoPago.MERCADO_PAGO, Venta.MetodoPago.MERCADO_PAGO),
        ],
        error_messages={
            "required": "Seleccione un método de pago.",
            "invalid_choice": "Seleccione un método de pago.",
        },
    )

    def __init__(self, *args, con_cobro=False, **kwargs):
        super().__init__(*args, **kwargs)
        if con_cobro:
            self.fields["metodo_de_pago"].choices = [
                (Venta.MetodoPago.EFECTIVO, Venta.MetodoPago.EFECTIVO)
            ]
            self.fields["cobro_efectuado"] = forms.BooleanField(
                error_messages={"required": "Confirme que el cobro fue efectuado."}
            )
