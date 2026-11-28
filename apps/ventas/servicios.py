"""
Servicios que el módulo de ventas ofrece a otros módulos.
"""

import logging
from decimal import Decimal

from django.db import transaction
from django.db.models import Exists, OuterRef, Q, Sum
from django.utils import timezone

registro = logging.getLogger(__name__)


def producto_en_reserva_pendiente(producto):
    """
    Indica si un producto participa de alguna reserva pendiente.

    Lo usa inventario antes de dar de baja un producto: no se puede dar de baja
    un producto que forma parte de una reserva pendiente. A diferencia de
    pedidos y consultas, puede recibir tanto el producto empaquetado como su
    fraccionado, porque los clientes pueden reservar productos fraccionados en
    descuento. Cada uno se consulta por separado: la reserva del fraccionado no
    cuenta para su paquete.

    Recibe: el producto (empaquetado o fraccionado).
    Devuelve: True si una reserva "Pendiente" tiene un item del producto; si
    no, False. Las reservas confirmadas o anuladas no cuentan.
    """
    # Importado acá: inventario importa este archivo y el modelo de ventas
    # importa el de inventario.
    from apps.ventas.models import ItemReserva, Reserva

    return ItemReserva.objects.filter(
        producto=producto, reserva__estado=Reserva.Estado.PENDIENTE
    ).exists()


def producto_en_cobro_pendiente(producto):
    """
    Indica si un producto está en una orden de Mercado Pago pendiente.

    Lo usa inventario antes de dar de baja un producto: sus unidades están
    apartadas para un cliente que está pagando. El paquete y su fraccionado se
    consultan por separado. La orden de una reserva no tiene items propios: su
    producto ya está en una reserva pendiente.

    Recibe: el producto (empaquetado o fraccionado).
    Devuelve: True si una orden "Pendiente" tiene un item del producto; si no,
    False.
    """
    # Importado acá: inventario importa este archivo y el modelo de ventas
    # importa el de inventario.
    from apps.ventas.models import ItemOrdenPago, OrdenPago

    return ItemOrdenPago.objects.filter(
        producto=producto, orden__estado=OrdenPago.Estado.PENDIENTE
    ).exists()


def unidades_en_cobro(producto):
    """
    Las unidades del producto apartadas por los cobros con Mercado Pago
    pendientes de las ventas comunes: no se pueden vender, cobrar ni
    fraccionar, aunque siguen en el stock. El paquete y su fraccionado se
    consultan por separado.

    Recibe: el producto (empaquetado o fraccionado).
    Devuelve: la cantidad (0 si no está en ningún cobro).
    """
    from apps.ventas.models import ItemOrdenPago, OrdenPago

    return ItemOrdenPago.objects.filter(
        producto=producto, orden__estado=OrdenPago.Estado.PENDIENTE
    ).aggregate(total=Sum("cantidad"))["total"] or Decimal("0")


def unidades_en_cobro_por_lote(producto):
    """
    Las unidades de cada lote del producto apartadas por los cobros pendientes:
    las de los items con descuento por expiración, que guardan de qué lote
    salen.

    Recibe: el producto (empaquetado o fraccionado).
    Devuelve: {fecha de vencimiento: unidades}.
    """
    from apps.ventas.models import LoteOrdenPago, OrdenPago

    por_lote = {}
    for vence, cantidad in LoteOrdenPago.objects.filter(
        item__producto=producto, item__orden__estado=OrdenPago.Estado.PENDIENTE
    ).values_list("fecha_expiracion_lote", "cantidad"):
        por_lote[vence] = por_lote.get(vence, Decimal("0")) + cantidad
    return por_lote


def vencer_cobros_pendientes():
    """
    Vence las órdenes de Mercado Pago pasadas de plazo: sus unidades quedan libres.

    La llaman inventario y descuentos antes de usar el stock o los lotes, para
    no depender de que la tarea programada haya corrido. Nunca espera a otra
    operación en curso.
    """
    from apps.ventas.models import OrdenPago

    OrdenPago.vencer_pendientes()


def descuento_en_reserva_pendiente(descuento):
    """
    Indica si un descuento está aplicado en algún item de una reserva pendiente.

    Lo usa descuentos antes de dar de baja un descuento o de desactivar un
    plazo: no se puede mientras una reserva pendiente lo use. Las reservas
    confirmadas o anuladas no cuentan.

    Recibe: el descuento (por plazo o por expiración).
    Devuelve: True o False.
    """
    from apps.ventas.models import ItemReserva, Reserva

    return ItemReserva.objects.filter(
        descuento_id=descuento.pk, reserva__estado=Reserva.Estado.PENDIENTE
    ).exists()


def items_reservados(producto, ahora=None):
    """
    Los items del producto que tienen sus unidades reservadas en ese momento
    (por defecto, ahora): los de las reservas pendientes que todavía no
    vencieron. Una reserva con un cobro con Mercado Pago en curso cuenta
    siempre, aunque hayan pasado sus 48 horas: no se cancela mientras se espera
    el pago, y la orden de una reserva no aparta nada aparte.
    """
    from apps.ventas.models import ItemReserva, OrdenPago, Reserva

    ahora = ahora or timezone.now()
    en_cobro = OrdenPago.objects.filter(
        reserva=OuterRef("reserva"), estado=OrdenPago.Estado.PENDIENTE
    )
    return ItemReserva.objects.filter(
        Q(reserva__fecha_hora_reservado__gt=ahora - Reserva.DURACION) | Q(Exists(en_cobro)),
        producto=producto,
        reserva__estado=Reserva.Estado.PENDIENTE,
    )


def unidades_reservadas(producto, ahora=None):
    """
    Las unidades del producto apartadas por las reservas pendientes en ese
    momento (por defecto, ahora): no se pueden vender, cobrar ni fraccionar,
    aunque siguen en el stock. El paquete y su fraccionado se consultan por
    separado.

    Recibe: el producto (empaquetado o fraccionado) y el momento.
    Devuelve: la cantidad (0 si no tiene reservas).
    """
    return items_reservados(producto, ahora).aggregate(total=Sum("cantidad"))["total"] or Decimal(
        "0"
    )


def unidades_reservadas_por_lote(producto, ahora=None):
    """
    Las unidades reservadas de cada lote del producto en ese momento (por
    defecto, ahora): las de los items con descuento por expiración, que
    guardan la fecha de vencimiento de su lote. Los items sin lote no están.

    Recibe: el producto (empaquetado o fraccionado) y el momento.
    Devuelve: {fecha de vencimiento: unidades}.
    """
    por_lote = {}
    for vence, cantidad in (
        items_reservados(producto, ahora)
        .filter(fecha_expiracion_lote__isnull=False)
        .values_list("fecha_expiracion_lote", "cantidad")
    ):
        por_lote[vence] = por_lote.get(vence, Decimal("0")) + cantidad
    return por_lote


def cancelar_reservas_vencidas(ahora=None):
    """
    Cancela las reservas pendientes vencidas en ese momento (por defecto,
    ahora): las que cumplieron la duración de una reserva. Quedan "Anulada",
    con sus items y sus importes. Anuncia cada cancelación, como una operación
    del sistema, y pide el correo al cliente, que sale cuando se confirma la
    operación.

    Cada reserva se bloquea y se vuelve a leer: si otro la está confirmando o
    cancelando, espera y ve lo que dejó. Una reserva que ya no está pendiente
    no se toca, ni una con un cobro con Mercado Pago en curso; si la orden no
    se aprueba, la cancela la llamada siguiente.

    Recibe: el momento.
    Devuelve: las reservas canceladas.
    """
    from apps.auditoria.servicios import registrar_log
    from apps.clientes.servicios import notificar_cancelacion_reserva
    from apps.comun.operaciones import operacion_realizada
    from apps.ventas.auditoria import de_la_reserva
    from apps.ventas.models import Reserva

    ahora = ahora or timezone.now()
    vencidas = Reserva.objects.filter(
        estado=Reserva.Estado.PENDIENTE, fecha_hora_reservado__lte=ahora - Reserva.DURACION
    ).order_by("pk")
    canceladas = []
    for reserva in vencidas:
        try:
            # La cancelación y su log, juntos: si el log falla, la reserva
            # sigue pendiente y se sigue con las demás.
            with transaction.atomic():
                bloqueada = Reserva.objects.select_for_update().get(pk=reserva.pk)
                pendiente = bloqueada.estado == Reserva.Estado.PENDIENTE
                if not pendiente or bloqueada.orden_pendiente() is not None:
                    continue
                anterior = de_la_reserva(bloqueada)
                bloqueada.estado = Reserva.Estado.ANULADA
                bloqueada.fecha_hora_finalizacion = timezone.now()
                bloqueada.save(update_fields=["estado", "fecha_hora_finalizacion"])
                registrar_log(
                    "Cancelación automática de reserva",
                    None,
                    anterior,
                    de_la_reserva(bloqueada),
                )
        except Exception as falla:
            registro.exception("No se pudo cancelar la reserva %s.", reserva.cod_reserva)
            operacion_realizada.send_robust(
                sender=None,
                usuario=None,
                operacion="Cancelación automática de reserva",
                detalle=reserva.cod_reserva,
                exito=False,
                error=str(falla),
            )
            continue
        operacion_realizada.send_robust(
            sender=None,
            usuario=None,
            operacion="Cancelación automática de reserva",
            detalle=f"{bloqueada.cod_reserva} (pasaron 48 horas)",
            exito=True,
            error=None,
        )
        notificar_cancelacion_reserva(bloqueada, vencida=True)
        canceladas.append(bloqueada)
    return canceladas


def descuento_obsoleto(reserva, fecha):
    """
    El descuento de un item de la reserva que dejó de estar vigente en la
    fecha, o None si todos siguen vigentes. Un plazo, si ya no se aplica; un
    descuento por expiración, si ya no existe el lote del item o si quedó fuera
    de la anticipación.
    Bajar las unidades de un lote no cuenta: se controla al confirmar.
    """
    from apps.descuentos.models import DescPorExpiracion, DescPorPlazo

    for item in reserva.items.all():
        if item.descuento_id is None:
            continue
        plazo = DescPorPlazo.objects.filter(pk=item.descuento_id).first()
        if plazo is not None:
            if not plazo.aplica_en(fecha):
                return plazo
            continue
        expiracion = DescPorExpiracion.objects.get(pk=item.descuento_id)
        vence = item.fecha_expiracion_lote
        en_anticipacion = (
            vence is not None and 0 <= (vence - fecha).days <= expiracion.dias_anticipacion
        )
        existe = expiracion.producto.lotes.filter(fecha_expiracion=vence).exists()
        if expiracion.baja or not en_anticipacion or not existe:
            return expiracion
    return None


def cancelar_reservas_obsoletas(fecha=None):
    """
    Cancela las reservas pendientes con un item cuyo descuento dejó de estar
    vigente en la fecha (por defecto, hoy): quedan "Anulada", con sus items y
    sus importes. Anuncia cada cancelación, como una operación del sistema, y
    pide el correo al cliente, que sale cuando se confirma la operación.

    La llaman las operaciones que pueden dejar obsoleta una reserva, dentro de
    su transacción y con sus productos ya bloqueados: cada reserva se bloquea
    después y se vuelve a leer (si otro la está cancelando o confirmando,
    espera y ve lo que dejó). Una reserva que ya no está pendiente no se toca,
    ni una con un cobro con Mercado Pago en curso: se cobra con el precio de la
    reserva; si la orden no se aprueba, la revisa la llamada siguiente.

    Recibe: la fecha.
    Devuelve: las reservas canceladas.
    """
    from apps.auditoria.servicios import registrar_log
    from apps.clientes.servicios import notificar_cancelacion_reserva
    from apps.comun.operaciones import operacion_realizada
    from apps.ventas.auditoria import de_la_reserva
    from apps.ventas.models import Reserva

    fecha = fecha or timezone.localdate()
    pendientes = Reserva.objects.filter(estado=Reserva.Estado.PENDIENTE).order_by("pk")
    if not pendientes.exists():
        return []
    canceladas = []
    for reserva in pendientes:
        descuento = descuento_obsoleto(reserva, fecha)
        if descuento is None:
            continue
        try:
            # La cancelación y su log, juntos: si el log falla, la reserva
            # sigue pendiente y se sigue con las demás.
            with transaction.atomic():
                bloqueada = Reserva.objects.select_for_update().get(pk=reserva.pk)
                pendiente = bloqueada.estado == Reserva.Estado.PENDIENTE
                if not pendiente or bloqueada.orden_pendiente() is not None:
                    continue
                anterior = de_la_reserva(bloqueada)
                bloqueada.estado = Reserva.Estado.ANULADA
                bloqueada.fecha_hora_finalizacion = timezone.now()
                bloqueada.save(update_fields=["estado", "fecha_hora_finalizacion"])
                registrar_log(
                    "Cancelación automática de reserva",
                    None,
                    anterior,
                    de_la_reserva(bloqueada),
                )
        except Exception as falla:
            registro.exception("No se pudo cancelar la reserva %s.", reserva.cod_reserva)
            operacion_realizada.send_robust(
                sender=None,
                usuario=None,
                operacion="Cancelación automática de reserva",
                detalle=reserva.cod_reserva,
                exito=False,
                error=str(falla),
            )
            continue
        operacion_realizada.send_robust(
            sender=None,
            usuario=None,
            operacion="Cancelación automática de reserva",
            detalle=(
                f'{bloqueada.cod_reserva} (el descuento "{descuento.nombre_desc}" dejó de '
                "estar vigente)"
            ),
            exito=True,
            error=None,
        )
        notificar_cancelacion_reserva(bloqueada, descuento.nombre_desc)
        canceladas.append(bloqueada)
    return canceladas
