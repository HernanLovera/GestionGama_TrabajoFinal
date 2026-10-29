"""
Formularios del módulo de Descuentos — Gestión Gama.
"""

import json  # noqa
from django import forms
from django.core.exceptions import ValidationError
from django.utils import timezone
from django.db import models
from datetime import date, datetime  # noqa
from apps.inventario.models import Producto
import re  # noqa
from .models import validar_fecha

# Una fecha sin año: día y mes de uno o dos dígitos, separados por "/".
PATRON_FECHA = re.compile(r"^(\d{1,2})/(\d{1,2})$")


def buscar_productos(termino, limite=8):
    """
    Los productos activos (empaquetados o fraccionados) cuyo nombre o código
    contiene el texto, sin distinguir mayúsculas, ordenados por nombre: como
    máximo `limite`. Sin texto no devuelve ninguno.

    Se consulta al servidor en lugar de filtrar una lista ya cargada en el
    navegador porque el inventario puede tener cientos de productos.
    """
    if not termino:
        return []
    filtro = models.Q(nombre__icontains=termino) | models.Q(cod_producto__icontains=termino)
    return list(Producto.objects.filter(baja=False).filter(filtro).order_by("nombre")[:limite])


def parsear_dia_mes(texto, etiqueta):
    """
    Convierte un texto con formato "DD/MM" (día y mes de uno o dos dígitos) en
    (día, mes). Controla que la fecha exista con las mismas reglas que el
    modelo: el mes entre 1 y 12 y un día que exista en ese mes (el 29/02
    existe).

    Raises:
        ValidationError: si el formato es incorrecto o la fecha no existe.
    """
    coincidencia = PATRON_FECHA.match(texto.strip())
    if not coincidencia:
        raise ValidationError(
            f"Ingrese la fecha de {etiqueta} con el formato DD/MM, por ejemplo 15/06."
        )
    dia, mes = int(coincidencia.group(1)), int(coincidencia.group(2))
    error = validar_fecha(dia, mes, "dia", "mes")
    if error:
        mensaje = list(error.values())[0]
        raise ValidationError(f"Fecha de {etiqueta}: {mensaje}")
    return dia, mes


class DescPorPlazoForm(forms.Form):
    """
    Formulario para dar de alta un descuento por plazo: nombre, porcentaje, las
    fechas de inicio y de finalización (cada una como "DD/MM") y los productos
    que alcanza.

    Las fechas se cargan como texto y no con un selector de calendario, porque
    el plazo no tiene año: se repite todos los años.

    Los productos llegan como la lista de los que el usuario fue agregando en
    la pantalla (sus ids); deben existir y estar activos.
    """

    nombre_desc = forms.CharField(
        max_length=50,
        error_messages={
            "required": "Ingrese el nombre del descuento.",
            "max_length": "El nombre no puede superar los 50 caracteres.",
        },
    )
    porcentaje_desc = forms.IntegerField(
        min_value=1,
        max_value=99,
        error_messages={
            "required": "Ingrese el porcentaje del descuento.",
            "invalid": "El porcentaje debe ser un número entero.",
            "min_value": "El porcentaje debe estar entre 1 y 99.",
            "max_value": "El porcentaje debe estar entre 1 y 99.",
        },
    )
    fecha_inicio = forms.CharField(error_messages={"required": "Ingrese la fecha de inicio."})
    fecha_finalizacion = forms.CharField(
        error_messages={"required": "Ingrese la fecha de finalización."}
    )
    productos = forms.ModelMultipleChoiceField(
        queryset=Producto.objects.filter(baja=False),
        error_messages={
            "required": "Debe ingresar al menos un producto.",
            "invalid_choice": "El producto no existe.",
            "invalid_pk_value": "El producto no existe.",
        },
    )

    def clean_fecha_inicio(self):
        """Devuelve la fecha de inicio como (día, mes)."""
        return parsear_dia_mes(self.cleaned_data["fecha_inicio"], "inicio")

    def clean_fecha_finalizacion(self):
        """Devuelve la fecha de finalización como (día, mes)."""
        return parsear_dia_mes(self.cleaned_data["fecha_finalizacion"], "finalización")

    def agregar_errores(self, error):
        """
        Pasa al formulario los errores que informó el modelo al registrar, cada
        uno en su campo: los del día o el mes de una fecha, en el campo de esa
        fecha. Hace falta aunque el formulario ya validó todo: entre la
        validación y el registro, otro usuario pudo dar de baja un producto.
        """
        campos = {
            "dia_inicio": "fecha_inicio",
            "mes_inicio": "fecha_inicio",
            "dia_finalizacion": "fecha_finalizacion",
            "mes_finalizacion": "fecha_finalizacion",
        }
        for campo, mensajes in error.message_dict.items():
            campo = campos.get(campo, campo)
            for mensaje in mensajes:
                self.add_error(campo if campo in self.fields else None, mensaje)


class DescPorPlazoModificarForm(forms.Form):
    """
    Formulario para modificar un descuento por plazo: solo el nombre y el
    porcentaje (las fechas y los productos no se modifican).
    """

    nombre_desc = forms.CharField(
        max_length=50,
        error_messages={
            "required": "Ingrese el nombre del descuento.",
            "max_length": "El nombre no puede superar los 50 caracteres.",
        },
    )
    porcentaje_desc = forms.IntegerField(
        min_value=1,
        max_value=99,
        error_messages={
            "required": "Ingrese el porcentaje del descuento.",
            "invalid": "El porcentaje debe ser un número entero.",
            "min_value": "El porcentaje debe estar entre 1 y 99.",
            "max_value": "El porcentaje debe estar entre 1 y 99.",
        },
    )

    def agregar_errores(self, error):
        """
        Pasa al formulario los errores que informó el modelo al guardar, cada
        uno en su campo (los generales, arriba del formulario). Hace falta
        aunque el formulario ya validó todo: entre la validación y el guardado,
        otro usuario pudo dar de baja el descuento.
        """
        for campo, mensajes in error.message_dict.items():
            for mensaje in mensajes:
                self.add_error(campo if campo in self.fields else None, mensaje)


class DescPorExpiracionForm(forms.Form):
    """
    Formulario del alta automática y de la modificación de un descuento por
    expiración: nombre, porcentaje y días de anticipación. El producto no se
    elige: en el alta es el que se acaba de dar de alta en el inventario, y en
    la modificación no cambia.
    """

    nombre_desc = forms.CharField(
        max_length=50,
        error_messages={
            "required": "Ingrese el nombre del descuento.",
            "max_length": "El nombre no puede superar los 50 caracteres.",
        },
    )
    porcentaje_desc = forms.IntegerField(
        min_value=1,
        max_value=99,
        error_messages={
            "required": "Ingrese el porcentaje del descuento.",
            "invalid": "El porcentaje debe ser un número entero.",
            "min_value": "El porcentaje debe estar entre 1 y 99.",
            "max_value": "El porcentaje debe estar entre 1 y 99.",
        },
    )
    dias_anticipacion = forms.IntegerField(
        min_value=2,
        error_messages={
            "required": "Ingrese los días de anticipación.",
            "invalid": "Los días de anticipación deben ser un número entero.",
            "min_value": "Los días de anticipación deben ser al menos 2.",
        },
    )

    def agregar_errores(self, error):
        """
        Pasa al formulario los errores que informó el modelo al guardar, cada
        uno en su campo (los generales, arriba del formulario). Hace falta
        aunque el formulario ya validó todo: entre la validación y el guardado,
        otro usuario pudo dar de baja el producto o el descuento, o crearle otro
        descuento al producto.
        """
        for campo, mensajes in error.message_dict.items():
            for mensaje in mensajes:
                self.add_error(campo if campo in self.fields else None, mensaje)


class DescPorExpiracionManualForm(forms.Form):
    """
    Formulario del alta manual de un descuento por expiración: el producto
    (uno de los expirables que no tienen un descuento por expiración sin dar
    de baja), el nombre, el porcentaje y los días de anticipación.
    """

    producto = forms.ModelChoiceField(
        queryset=Producto.objects.filter(baja=False, es_expirable=True)
        .exclude(descuentos_expiracion__baja=False)
        .order_by("nombre"),
        empty_label="Seleccione un producto",
        error_messages={
            "required": "Debe seleccionar un producto.",
            "invalid_choice": "El producto no admite un descuento por expiración.",
        },
    )
    nombre_desc = forms.CharField(
        max_length=50,
        error_messages={
            "required": "Ingrese el nombre del descuento.",
            "max_length": "El nombre no puede superar los 50 caracteres.",
        },
    )
    porcentaje_desc = forms.IntegerField(
        min_value=1,
        max_value=99,
        error_messages={
            "required": "Ingrese el porcentaje del descuento.",
            "invalid": "El porcentaje debe ser un número entero.",
            "min_value": "El porcentaje debe estar entre 1 y 99.",
            "max_value": "El porcentaje debe estar entre 1 y 99.",
        },
    )
    dias_anticipacion = forms.IntegerField(
        min_value=2,
        error_messages={
            "required": "Ingrese los días de anticipación.",
            "invalid": "Los días de anticipación deben ser un número entero.",
            "min_value": "Los días de anticipación deben ser al menos 2.",
        },
    )

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Cada producto se muestra con su código: "Latex interior 4 L (LAT004)".
        self.fields["producto"].label_from_instance = lambda p: f"{p.nombre} ({p.cod_producto})"

    def agregar_errores(self, error):
        """
        Pasa al formulario los errores que informó el modelo al registrar, cada
        uno en su campo (los generales, arriba del formulario). Hace falta
        aunque el formulario ya validó todo: entre la validación y el registro,
        otro usuario pudo dar de baja el producto o crearle un descuento.
        """
        for campo, mensajes in error.message_dict.items():
            for mensaje in mensajes:
                self.add_error(campo if campo in self.fields else None, mensaje)


class LoteForm(forms.Form):
    """
    El lote que se agrega con "+" en la ventana de los lotes: la cantidad y la
    fecha de vencimiento, que se elige en el calendario del navegador y llega
    como AAAA-MM-DD.

    Recibe el producto del descuento, para saber si admite decimales (un
    fraccionado por peso, hasta dos), y las unidades que faltan por cargar,
    que la cantidad no puede superar.
    """

    cantidad = forms.DecimalField(
        decimal_places=2,
        error_messages={
            "required": "Ingrese la cantidad del lote.",
            "invalid": "La cantidad debe ser un número.",
            "max_decimal_places": "La cantidad admite hasta dos decimales.",
        },
    )
    fecha = forms.DateField(
        input_formats=["%Y-%m-%d"],
        error_messages={
            "required": "Ingrese la fecha de vencimiento.",
            "invalid": "Elija una fecha válida.",
        },
    )

    def __init__(self, *args, producto, por_cargar, **kwargs):
        super().__init__(*args, **kwargs)
        self.producto = producto
        self.por_cargar = por_cargar

    def clean_cantidad(self):
        cantidad = self.cleaned_data["cantidad"]
        if cantidad <= 0:
            raise ValidationError("La cantidad debe ser mayor a 0.")
        if not self.producto.admite_stock_decimal() and cantidad != cantidad.to_integral_value():
            raise ValidationError("La cantidad debe ser un número entero.")
        if cantidad > self.por_cargar:
            faltan = self.por_cargar.normalize()
            raise ValidationError(
                f"La cantidad no puede superar las {faltan:f} unidades por cargar."
            )
        return cantidad

    def clean_fecha(self):
        # El calendario no ofrece días pasados, pero el pedido puede armarse a
        # mano: la fecha se vuelve a controlar acá.
        fecha = self.cleaned_data["fecha"]
        if fecha < timezone.localdate():
            raise ValidationError("La fecha de vencimiento no puede ser anterior a hoy.")
        return fecha
