"""
Tareas en segundo plano del módulo de Clientes — Gestión Gama.

Celery descubre este archivo solo, gracias al autodiscover_tasks() de
config/celery.py: no hace falta registrarlo en ningún lado.
"""

import hashlib
import logging
import secrets

from celery import shared_task
from django.conf import settings
from django.core.mail import send_mail
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import formatear_decimal
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import es_gerente

from .models import Cliente, EnlaceReserva, por_peso

# El registro va al log de la aplicación: la salida del worker puede no ser
# visible, y el log permite revisar después qué correos fallaron.
registro = logging.getLogger(__name__)


def anunciar(operacion, detalle, **datos):
    """
    Anuncia una operación que hizo el sistema solo, sin un usuario que la haya
    pedido. Los datos extra (por ejemplo, solo_gerente) viajan con el anuncio.
    """
    operacion_realizada.send_robust(
        sender=None,
        usuario=None,
        operacion=operacion,
        detalle=detalle,
        exito=True,
        error=None,
        **datos,
    )


def pesos(valor):
    """Un importe como se lee en la Argentina: $2.240,00."""
    return "$" + f"{valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def precios(descuento, producto):
    """El precio original y el rebajado, por kilo si el producto se vende por peso."""
    por_kilo = " el kg" if por_peso(producto) else ""
    antes = pesos(producto.precio_venta) + por_kilo
    ahora = pesos(descuento.precio_rebajado(producto)) + por_kilo
    return antes, ahora


def ultimo_dia(plazo, fecha):
    """
    El último día del período vigente del plazo, con su año: un plazo del 01/12
    al 31/01 que se aplica el 15/12/2026 termina el 31/01/2027.
    """
    anio = fecha.year
    cruza_el_anio = (plazo.mes_inicio, plazo.dia_inicio) > (
        plazo.mes_finalizacion,
        plazo.dia_finalizacion,
    )
    if cruza_el_anio and (fecha.month, fecha.day) >= (plazo.mes_inicio, plazo.dia_inicio):
        anio += 1
    return f"{plazo.dia_finalizacion:02d}/{plazo.mes_finalizacion:02d}/{anio}"


def promocion_de_plazo(plazo, fecha):
    """
    Lo que el correo dice de un descuento por plazo: el porcentaje, el último
    día y los productos.
    """
    lineas = [
        f'Tenemos una nueva promoción disponible para vos: "{plazo.nombre_desc}", con un '
        f"{plazo.porcentaje_desc} % de descuento hasta el {ultimo_dia(plazo, fecha)} en los "
        "siguientes productos:",
        "",
    ]
    for producto in plazo.productos.filter(baja=False).order_by("nombre"):
        antes, ahora = precios(plazo, producto)
        lineas.append(f"- {producto.nombre}: antes {antes}, ahora {ahora}.")
    return "\n".join(lineas)


def promocion_de_expiracion(descuento, fecha):
    """
    Lo que el correo dice de un descuento por expiración: el producto, sus
    precios y cada lote dentro de la anticipación, por fecha de vencimiento.
    """
    producto = descuento.producto
    antes, ahora = precios(descuento, producto)
    lineas = [
        f'Tenemos una nueva promoción disponible para vos: "{descuento.nombre_desc}", con un '
        f"{descuento.porcentaje_desc} % de descuento en {producto.nombre}: antes {antes}, y "
        f"ahora {ahora}.",
        "",
        "La oferta estará disponible hasta agotar unidades o hasta las siguientes fechas:",
    ]
    for vencimiento, unidades in sorted(descuento.lotes_en_anticipacion(fecha).items()):
        if por_peso(producto):
            cantidad = f"{formatear_decimal(unidades)} kg"
        else:
            cantidad = "1 unidad" if unidades == 1 else f"{int(unidades)} unidades"
        lineas.append(f"- {cantidad}, hasta el {vencimiento:%d/%m/%Y}.")
    return "\n".join(lineas)


def avisar_al_gerente(descuento, no_notificados):
    """
    Avisa al gerente qué clientes no recibieron la promoción: por correo y con
    una notificación del sistema solo para él. Si el correo también falla, o no
    hay un gerente activo, el envío termina igual.
    """
    clientes = [
        f"{cliente.nombre_cliente} {cliente.apellido_cliente} ({cliente.correo_cliente})"
        for cliente in no_notificados
    ]
    gerente = next((u for u in Usuario.objects.all() if es_gerente(u)), None)
    if gerente is not None:
        cuerpo = (
            f'No se pudo enviar la promoción "{descuento.nombre_desc}" a estos clientes:\n'
            + "\n".join(f"- {cliente}" for cliente in clientes)
            + "\n\nPodés avisarles por otro medio.\n\n-Gama"
        )
        try:
            send_mail(
                f"Clientes sin notificar: {descuento.nombre_desc}",
                cuerpo,
                None,
                [gerente.correo_usuario],
            )
        except Exception:
            registro.exception("No se pudo avisar al gerente de los clientes sin notificar.")
    anunciar(
        "Clientes sin notificar",
        f'"{descuento.nombre_desc}": ' + ", ".join(clientes),
        solo_gerente=True,
    )


@shared_task(name="apps.clientes.tasks.enviar_promocion")
def enviar_promocion(id_descuento, fecha=None):
    """
    Envía a cada cliente activo el correo de la promoción del descuento, con su
    propio enlace de reserva, y registra cada envío. Si un correo falla, sigue
    con los demás y al final avisa al gerente. Termina anunciando cuántos
    clientes fueron notificados.

    Si el descuento ya no se aplica (se desactivó, se dio de baja o no le queda
    ningún lote dentro de la anticipación), o no hay clientes activos, no
    envía nada.

    Celery la llama con el id del descuento; la fecha se recibe para poder
    probarla.
    """
    fecha = fecha or timezone.localdate()
    plazo = DescPorPlazo.objects.filter(pk=id_descuento).first()
    descuento = plazo or (
        DescPorExpiracion.objects.select_related("producto").filter(pk=id_descuento).first()
    )
    if descuento is None or not descuento.aplica_en(fecha):
        return
    clientes = list(
        Cliente.objects.filter(baja=False).order_by("apellido_cliente", "nombre_cliente", "pk")
    )
    if not clientes:
        return

    if plazo:
        promocion = promocion_de_plazo(plazo, fecha)
    else:
        promocion = promocion_de_expiracion(descuento, fecha)
    asunto = f"Promoción disponible en Gama: {descuento.nombre_desc}"
    direccion = settings.URL_DEL_SISTEMA.rstrip("/")

    no_notificados = []
    for cliente in clientes:
        # El correo lleva el código; la base, solo su huella.
        codigo = secrets.token_urlsafe(32)
        enlace = EnlaceReserva.objects.create(
            cliente=cliente,
            descuento=descuento,
            codigo_enlace=hashlib.sha256(codigo.encode()).hexdigest(),
            fecha_hora_envio=timezone.now(),
            enviado=False,
        )
        cuerpo = (
            f"Hola {cliente.nombre_cliente}:\n\n{promocion}\n\n"
            "Podés reservar tu compra con estos precios y descuentos desde el enlace, válido "
            f"por 24 horas y de uso único:\n{direccion}/clientes/reservar/{codigo}/\n\n-Gama"
        )
        try:
            send_mail(asunto, cuerpo, None, [cliente.correo_cliente])
        except Exception:
            registro.exception("No se pudo enviar la promoción a %s.", cliente.correo_cliente)
            no_notificados.append(cliente)
        else:
            enlace.enviado = True
            enlace.save(update_fields=["enviado"])

    if no_notificados:
        avisar_al_gerente(descuento, no_notificados)
    notificados = len(clientes) - len(no_notificados)
    anunciar(
        "Notificación de promoción",
        f'{notificados} de {len(clientes)} clientes notificados de "{descuento.nombre_desc}"',
    )


@shared_task(name="apps.clientes.tasks.enviar_cancelacion_reserva")
def enviar_cancelacion_reserva(id_reserva, nombre_descuento=None, vencida=False):
    """
    Envía al cliente el correo de la cancelación de su reserva: con la razón,
    si se canceló sola porque dejó de estar vigente su descuento o porque
    venció. Si el correo falla, la cancelación se mantiene y se avisa solo al
    gerente que debe contactar al cliente de forma manual.
    """
    from apps.ventas.models import Reserva

    reserva = Reserva.objects.select_related("cliente").get(pk=id_reserva)
    cliente = reserva.cliente
    if vencida:
        motivo = (
            f"Tu reserva {reserva.cod_reserva} fue cancelada porque pasaron 48 horas sin "
            "que se confirmara."
        )
    elif nombre_descuento:
        motivo = (
            f"Tu reserva {reserva.cod_reserva} fue cancelada porque el descuento "
            f'"{nombre_descuento}" dejó de estar vigente.'
        )
    else:
        motivo = f"Te informamos que tu reserva {reserva.cod_reserva} fue cancelada."
    try:
        send_mail(
            f"Cancelación de reserva {reserva.cod_reserva}",
            f"Hola {cliente.nombre_cliente}:\n\n{motivo}\n\n-Gama",
            None,
            [cliente.correo_cliente],
        )
    except Exception:
        registro.exception("No se pudo enviar la cancelación a %s.", cliente.correo_cliente)
        anunciar(
            "Correo no enviado",
            f"{reserva.cod_reserva}: contactar a {cliente.nombre_cliente} "
            f"{cliente.apellido_cliente} ({cliente.telefono_cliente}) de forma manual",
            solo_gerente=True,
        )
