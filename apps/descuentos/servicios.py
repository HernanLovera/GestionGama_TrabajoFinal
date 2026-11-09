"""
Servicios del módulo de Descuentos — Gestión Gama.

Guardar como apps/descuentos/servicios.py

Reúne la lógica que consultan otros módulos. Vive acá y no en las vistas porque
el registro de ventas la necesita, y una vista no debería importar de otra: eso
las ataría entre sí y haría que un cambio en la interfaz de ventas rompiera la
de descuentos.
"""

from decimal import Decimal

from django.db import transaction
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

    Su descuento por expiración se da de baja de forma lógica, conservando sus
    lotes para el historial. Los descuentos por plazo no se modifican: siguen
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


def solicitar_carga_de_lotes(request, producto, propuesta=None):
    """
    Solicita que se carguen en lotes las unidades nuevas de un producto
    expirable cuyo stock aumentó.

    La usa la pantalla que provocó el aumento (por ejemplo, la de confirmar la
    llegada de un pedido), y también descuentos después de crear el descuento
    de un producto con stock o de fraccionar. El modelo de inventario no la
    llama: las unidades nuevas quedan por cargar hasta que se carguen.

    Recibe: el pedido de la pantalla (lo que necesita la ventana se guarda en
    su sesión), el producto expirable cuyo stock aumentó y, al fraccionar, la
    propuesta de lotes del fraccionado, como pares (fecha de vencimiento,
    cantidad).
    Devuelve: la dirección de la ventana de la propuesta, si la propuesta tiene
    lotes; si no, la de la carga automática de los lotes del producto. None si
    no corresponde (no tiene un descuento por expiración sin dar de baja, el
    usuario no tiene el permiso o no hay unidades por cargar).
    """
    from apps.descuentos.models import DescPorExpiracion
    from apps.descuentos.views.lotes import guardar_propuesta

    descuento = DescPorExpiracion.objects.filter(producto=producto, baja=False).first()
    if descuento is None or not tiene_permiso(request.user, "descuentos.cargar_lotes"):
        return None
    if descuento.unidades_por_cargar() <= 0:
        return None
    if propuesta:
        guardar_propuesta(request, descuento, propuesta)
        return reverse("descuentos:propuesta_lotes", args=[descuento.pk])
    return reverse("descuentos:cargar_lotes", args=[descuento.pk])


def descontar_lotes_por_fraccionamiento(paquete, cantidad_a_fraccionar):
    """
    Ajusta los lotes al fraccionar un empaquetado expirable.

    Si el empaquetado tiene descuento por expiración, descuenta los paquetes
    fraccionados de sus lotes, desde el que vence primero. Si su fraccionado
    tiene descuento por expiración, arma con esos lotes descontados la propuesta
    de lotes del fraccionado, que no se guarda: la confirma el usuario.

    Recibe: el empaquetado y la cantidad de paquetes fraccionados.
    Devuelve:
        None  -> el fraccionado no tiene descuento por expiración;
        []    -> lo tiene, pero no se descontó ningún lote del empaquetado:
                 el usuario carga los lotes a mano;
        lista -> la propuesta de lotes, como pares (fecha de vencimiento, cantidad).
    """
    from apps.descuentos.models import DescPorExpiracion
    from apps.ventas.servicios import cancelar_reservas_obsoletas

    descontados = descontar_unidades_de_lotes(paquete, cantidad_a_fraccionar)
    # Un lote reservado del empaquetado puede haber dejado de existir.
    cancelar_reservas_obsoletas()
    fraccionado = getattr(paquete, "producto_fraccionado", None)
    descuento = DescPorExpiracion.objects.filter(producto=fraccionado, baja=False).first()
    if descuento is None:
        return None
    return descuento.calcular_propuesta_lotes(descontados, paquete.cant_paquete)


def descontar_unidades_de_lotes(producto, cantidad):
    """
    Descuenta unidades de los lotes del descuento por expiración de un producto
    cuyo stock disminuyó, desde el lote que vence primero.

    Lo usa inventario cuando disminuye el stock de un producto expirable, salvo
    por un fraccionamiento. Si el producto no tiene descuento por expiración, no
    hace nada. Si en los lotes hay menos unidades cargadas que las que se
    descuentan (no debería ocurrir), descuenta lo cargado y sigue: el stock ya
    cambió y no hay nada que rechazar.

    Recibe: el producto y la cantidad en que disminuyó su stock.
    Devuelve: los lotes descontados, como pares (fecha de vencimiento,
    cantidad); vacía si no se descontó nada.
    """
    from apps.descuentos.models import DescPorExpiracion

    descuento = DescPorExpiracion.objects.filter(producto=producto, baja=False).first()
    if descuento is None:
        return []
    cargadas = sum((lote.cant_unidades for lote in descuento.lotes.all()), Decimal("0"))
    return descuento.descontar_lotes(min(Decimal(cantidad), cargadas))


def devolver_unidades_a_lotes(producto, lotes):
    """
    Devuelve a los lotes las unidades que se les descontaron, cuando vuelven al
    stock (por ejemplo, una orden de Mercado Pago que no se aprobó).

    Se devuelven al descuento por expiración vigente del producto: suma la
    cantidad al lote de esa fecha o, si ya no existe, lo vuelve a crear, aunque
    la fecha haya pasado (lo elimina después la venta siguiente o la tarea
    diaria, como cualquier lote vencido). Recalcula el estado del descuento. Si
    el producto no tiene un descuento vigente, no hace nada: los lotes de un
    descuento dado de baja se conservan solo como registro. No cambia el stock.

    Recibe: el producto y los lotes, como pares (fecha de vencimiento, cantidad).
    Devuelve: nada.
    """
    from apps.descuentos.models import DescPorExpiracion, Lote

    descuento = DescPorExpiracion.objects.filter(producto=producto, baja=False).first()
    if descuento is None or not lotes:
        return
    with transaction.atomic():
        for vence, cantidad in lotes:
            lote = descuento.lotes.filter(fecha_expiracion=vence).first()
            if lote is None:
                Lote.objects.create(
                    descuento=descuento, cant_unidades=cantidad, fecha_expiracion=vence
                )
            else:
                lote.cant_unidades += cantidad
                lote.save()
        descuento.actualizar_estado()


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
    como su anticipación (los vencidos no cuentan); como los lotes se descuentan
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
        por_vencer = sum(
            (
                lote.cant_unidades
                for lote in expiracion.lotes.all()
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
