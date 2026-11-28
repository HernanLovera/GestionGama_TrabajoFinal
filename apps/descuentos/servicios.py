"""
Servicios del módulo de Descuentos — Gestión Gama.

Guardar como apps/descuentos/servicios.py

Reúne la lógica que consultan otros módulos. Vive acá y no en las vistas porque
el registro de ventas la necesita, y una vista no debería importar de otra: eso
las ataría entre sí y haría que un cambio en la interfaz de ventas rompiera la
de descuentos.
"""

from decimal import Decimal

from django.urls import reverse

from apps.usuarios.servicios import tiene_permiso

# ############################################################################
# PUNTOS DE CONTACTO CON INVENTARIO
#
# Funciones acordadas con el módulo de inventario. Ver
# docs/Inventario/pruebas/Dependencias_externas_inventario.md.
#
# Los descuentos dados de baja no cuentan para ninguna: se conservan solo para
# el historial.
# ############################################################################


def quitar_de_descuentos(producto):
    """
    Deja de aplicar los descuentos de un producto que se está dando de baja.

    Su descuento por expiración se da de baja de forma lógica (los lotes son
    del producto y se conservan con él). Los descuentos por plazo no se modifican: siguen
    asociados al producto, por trazabilidad, pero ya no se le aplican porque
    está dado de baja; darlos de baja lo decide el usuario.

    Recibe: el producto (empaquetado o fraccionado) que se da de baja.
    Devuelve: nada.
    """
    from apps.descuentos.models import DescPorExpiracion

    for descuento in DescPorExpiracion.objects.filter(producto=producto, baja=False):
        descuento.dar_baja()


def solicitar_descuento_expiracion(usuario, producto):
    """
    Solicita el alta del descuento por expiración de un producto expirable
    recién dado de alta.

    La usa la pantalla del alta de inventario, una vez registrado el producto,
    y solo por el empaquetado: al terminar su ventana, descuentos pide también
    la del fraccionado, si lo tiene. Pedirle los datos del descuento al usuario
    es responsabilidad de descuentos; si el usuario cancela, el producto queda
    registrado igual, sin descuento.

    Recibe: el usuario que dio de alta el producto y el empaquetado expirable.
    Devuelve: la dirección de la ventana del alta del descuento por expiración
    del producto, o None si el usuario no tiene el permiso de crearlo.
    """
    if not tiene_permiso(usuario, "descuentos.alta_descuento_expiracion"):
        return None
    return reverse("descuentos:alta_automatica_expiracion", args=[producto.pk])


def actualizar_descuento_expiracion(producto, antes, fecha):
    """
    Actualiza el descuento por expiración de un producto cuyos lotes cambiaron.

    La llaman las operaciones de lotes de inventario, al final y dentro de su
    misma transacción: si falla, la operación de lotes se deshace. Si el
    producto tiene un descuento por expiración no dado de baja, recalcula su
    estado con los lotes y la fecha y, si recibe los lotes de antes del cambio,
    pide la notificación de la promoción cuando hay dentro de la anticipación un
    lote que antes no estaba o más unidades de uno que estaba. Sin un descuento
    vigente, no hace nada.

    Recibe: el producto; sus lotes antes del cambio, como {fecha de vencimiento:
    unidades}, o None si solo hay que recalcular el estado (las operaciones que
    no pueden sumar unidades por vencer, y la devolución de unidades, que no
    vuelve a mandar la promoción); y la fecha.
    Devuelve: nada.
    """
    from apps.descuentos.models import DescPorExpiracion

    descuento = DescPorExpiracion.objects.filter(producto=producto, baja=False).first()
    if descuento is None:
        return
    descuento.actualizar_estado(fecha)
    if antes is not None:
        # Un lote que antes estaba fuera de la anticipación sigue fuera (su fecha
        # no cambia): compararlos todos da lo mismo que compararlos filtrados.
        descuento.pedir_notificacion_si_suma(antes, fecha)


def descuentos_del_producto(producto):
    """
    Los nombres de los descuentos de un producto, para informarle al usuario
    cuáles dejarán de aplicarse si lo da de baja.

    Incluye los que no están dados de baja, activos o inactivos: primero los
    descuentos por plazo, ordenados por nombre, y después el de expiración.

    Recibe: el producto que se quiere dar de baja.
    Devuelve: una lista con los nombres (vacía si no tiene descuentos).
    """
    from apps.descuentos.models import DescPorExpiracion, DescPorPlazo

    plazos = DescPorPlazo.objects.filter(productos=producto, baja=False).order_by("nombre_desc")
    expiracion = DescPorExpiracion.objects.filter(producto=producto, baja=False)
    return [descuento.nombre_desc for descuento in [*plazos, *expiracion]]


# ############################################################################
# PUNTOS DE CONTACTO CON VENTAS
# ############################################################################


def repartir_en_descuentos(producto, cantidad, fecha):
    """
    Reparte la cantidad que se vende de un producto entre los descuentos que le
    corresponden en la fecha.

    Se aplica siempre el mayor porcentaje. El descuento por expiración alcanza
    solo a las unidades de los lotes que vencen desde la fecha hasta tantos días
    como su anticipación (los vencidos no cuentan), sin las unidades de cada
    lote reservadas por las reservas pendientes ni las apartadas por los
    cobros con Mercado Pago pendientes; como los lotes se descuentan
    desde el que vence primero, son las primeras unidades de la cantidad. Se
    evalúa con los lotes y la fecha, no con su estado guardado. Si empata con el
    mejor descuento por plazo, predomina la expiración. Entre descuentos por plazo
    con el mismo porcentaje, se aplica el creado primero. A un producto dado de
    baja no se le aplica ninguno.

    Recibe: el producto, la cantidad y la fecha de la venta.
    Devuelve: las partes de la cantidad como pares (descuento o None,
    cantidad), primero la de mayor porcentaje; como mucho dos.
    """
    from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
    from apps.ventas.servicios import unidades_en_cobro_por_lote, unidades_reservadas_por_lote

    if producto.baja:
        return [(None, cantidad)]

    # max() se queda con el primero de los empatados: el creado primero.
    plazos = DescPorPlazo.objects.filter(productos=producto, baja=False).order_by("pk")
    plazo = max(
        (descuento for descuento in plazos if descuento.aplica_en(fecha)),
        key=lambda descuento: descuento.porcentaje_desc,
        default=None,
    )

    expiracion = DescPorExpiracion.objects.filter(producto=producto, baja=False).first()
    por_vencer = Decimal("0")
    if expiracion is not None:
        reservadas = unidades_reservadas_por_lote(producto)
        for vence, unidades in unidades_en_cobro_por_lote(producto).items():
            reservadas[vence] = reservadas.get(vence, 0) + unidades
        por_vencer = sum(
            (
                max(lote.cant_unidades - reservadas.get(lote.fecha_expiracion, 0), 0)
                for lote in expiracion.producto.lotes.all()
                if 0 <= (lote.fecha_expiracion - fecha).days <= expiracion.dias_anticipacion
            ),
            Decimal("0"),
        )

    if por_vencer and (plazo is None or expiracion.porcentaje_desc >= plazo.porcentaje_desc):
        con_expiracion = min(cantidad, por_vencer)
        partes = [(expiracion, con_expiracion)]
        if cantidad > con_expiracion:
            partes.append((plazo, cantidad - con_expiracion))
        return partes
    return [(plazo, cantidad)]
