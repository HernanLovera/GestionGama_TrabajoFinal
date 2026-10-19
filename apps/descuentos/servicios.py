"""
Servicios del módulo de Descuentos — Gestión Gama.

Guardar como apps/descuentos/servicios.py

Reúne la lógica que consultan otros módulos. Vive acá y no en las vistas porque
el registro de ventas la necesita, y una vista no debería importar de otra: eso
las ataría entre sí y haría que un cambio en la interfaz de ventas rompiera la
de descuentos.
"""


def mejor_descuento(producto):
    """
    Devuelve el mayor porcentaje de descuento aplicable a un producto.

    Un producto puede estar alcanzado por los dos tipos a la vez: un plazo de
    temporada y una liquidación por vencimiento próximo. Se aplica el mayor, que
    es lo que el cliente espera al ver varias ofertas anunciadas.

    Cada tipo tiene su propia condición. El plazo exige que la fecha de hoy
    caiga dentro de su rango; el de expiración, que algún lote haya entrado en
    la ventana de anticipación.

    Args:
        producto: instancia de Producto.

    Returns:
        int: el mayor porcentaje aplicable, o 0 si no hay ninguno vigente.
    """
    porcentajes = []

    # ---- Plazos ----
    #
    # La vigencia depende de la fecha de hoy y no puede resolverse en la
    # consulta: las fechas se guardan como día y mes por separado, y el rango
    # puede cruzar el fin de año.
    plazos = producto.descuento_plazo.filter(estado_descuento=True).order_by("-porcentaje_desc")

    for plazo in plazos:
        if plazo.esta_vigente():
            # Están ordenados de mayor a menor: el primero vigente ya es el
            # mejor de su tipo, así que no hace falta seguir.
            porcentajes.append(plazo.porcentaje_desc)
            break

    # ---- Expiración ----
    if hasattr(producto, "descuento_expiracion"):
        expiracion = producto.descuento_expiracion

        if expiracion.se_esta_aplicando:
            porcentajes.append(expiracion.porcentaje_desc)

    return max(porcentajes, default=0)


def descontar_de_lotes(producto, cantidad):
    """
    Descuenta unidades vendidas de los lotes del producto.

    Se llama al registrar una venta: si el stock del producto baja, los lotes
    deben bajar con él, porque representan la misma mercadería contada de otra
    manera.

    No hace nada si el producto no tiene descuento por expiración: la mayoría no
    lo tiene, y esta función debe poder llamarse sobre cualquier producto sin
    que quien la invoque tenga que preguntarlo antes.

    Returns:
        int: unidades que no pudieron descontarse por falta de lotes.
    """
    if not hasattr(producto, "descuento_expiracion"):
        return 0

    return producto.descuento_expiracion.consumir(cantidad)


def limpiar_descuentos_de(producto):
    """
    Retira un producto de todos los descuentos al darlo de baja.

    Hace falta porque la baja de productos es lógica: el registro sigue
    existiendo con activo=False, así que el borrado en cascada de las claves
    foráneas nunca se dispara. Sin esta limpieza quedarían descuentos apuntando
    a mercadería retirada, y a los de expiración incluso se les podrían seguir
    cargando lotes.

    El descuento por expiración se elimina, porque existe para un único producto
    y sin él no representa nada. De los plazos solo se quita el producto: un
    plazo de liquidación alcanza a diez productos, y dar de baja uno no debería
    cancelar la promoción de los otros nueve.
    """
    if hasattr(producto, "descuento_expiracion"):
        producto.descuento_expiracion.delete()

    producto.descuento_plazo.clear()


# ############################################################################
# PUNTOS DE CONTACTO CON INVENTARIO (D-39)
#
# Funciones acordadas con el módulo de inventario según la documentación del
# proyecto. Todavía no están implementadas: lanzan NotImplementedError hasta que
# se desarrolle el módulo de descuentos (CU-87 a CU-100).
# Ver docs/pruebas/Dependencias_externas_inventario.md.
#
# Lo de arriba de este comentario es código anterior, no alineado a la
# documentación, y se revisará al desarrollar el módulo.
# ############################################################################


def quitar_de_descuentos(producto):
    """
    Deja de aplicar los descuentos de un producto que se está dando de baja
    (DEP-04).

    Lo usa inventario al dar de baja un producto empaquetado y su fraccionado:
    el producto se quita de los descuentos por plazo en los que estuviera
    cargado (CU-06 paso 3) y su descuento por expiración se da de baja de forma
    lógica, conservando su información para el historial (CU-93; CU-03
    postcondición).

    Recibe: el producto (empaquetado o fraccionado) que se da de baja.
    Devuelve: nada.
    """
    raise NotImplementedError("Módulo de descuentos no implementado (DEP-04).")


def solicitar_descuento_expiracion(producto):
    """
    Solicita el alta del descuento por expiración de un producto expirable
    recién dado de alta (DEP-07a; CU-90, RNF-05).

    Lo usa inventario al dar de alta un producto expirable, y también por su
    fraccionado si lo tiene. Pedirle los datos del descuento al usuario es
    responsabilidad de descuentos; si el usuario cancela, el producto queda
    registrado igual, sin descuento ni exigencia de lotes (RNF-05).

    Recibe: el producto expirable recién dado de alta.
    Devuelve: el descuento por expiración creado, o None si el usuario canceló.
    """
    raise NotImplementedError("Módulo de descuentos no implementado (DEP-07a).")


def solicitar_carga_de_lotes(producto):
    """
    Solicita que se carguen en lotes las nuevas unidades de un producto
    expirable cuyo stock aumentó (DEP-07b; CU-91, RNF-07).

    Lo usa inventario cuando aumenta el stock de un producto expirable, salvo por
    un fraccionamiento (sus lotes los resuelve DEP-07c) (D-77). Si el producto no
    tiene descuento por expiración, descuentos no hace nada.

    Recibe: el producto expirable cuyo stock aumentó.
    Devuelve: nada.
    """
    raise NotImplementedError("Módulo de descuentos no implementado (DEP-07b).")


def descontar_lotes_por_fraccionamiento(paquete, cantidad_a_fraccionar):
    """
    Al fraccionar un empaquetado expirable (DEP-07c; CU-25 paso 6, CU-91, DSD CO-29).

    Si el empaquetado tiene descuento por expiración, descuenta
    `cantidad_a_fraccionar` paquetes de sus lotes, desde el que vence primero.
    Si su fraccionado tiene descuento por expiración, arma la propuesta de lotes
    del fraccionado: un lote por cada lote descontado, con su misma fecha y
    cantidad = paquetes descontados × cant_paquete. La propuesta no se guarda.

    Recibe: el empaquetado y la cantidad de paquetes fraccionados.
    Devuelve:
        None  -> el fraccionado no tiene descuento por expiración (no hay CU-91);
        []    -> el fraccionado tiene descuento pero no hay propuesta
                 (el empaquetado no tenía lotes): carga manual en CU-91;
        lista -> la propuesta de lotes (cada uno con fecha_expiracion y cant_unidades).
    """
    raise NotImplementedError("Módulo de descuentos no implementado (DEP-07c).")


def descontar_unidades_de_lotes(producto, cantidad):
    """
    Descuenta `cantidad` unidades de los lotes del descuento por expiración de un
    producto expirable cuyo stock disminuyó, empezando por el lote que vence
    primero (DEP-07d; CU-91, RNF-07; D-77).

    Lo usa inventario cuando disminuye el stock de un producto expirable, salvo por
    un fraccionamiento (los lotes del paquete los descuenta DEP-07c). Si el
    producto no tiene descuento por expiración, descuentos no hace nada.

    Recibe: el producto y la cantidad en que disminuyó su stock.
    Devuelve: nada.
    """
    raise NotImplementedError("Módulo de descuentos no implementado (DEP-07d).")


def descuentos_del_producto(producto):
    """
    Devuelve los nombres de los descuentos que se aplican a un producto
    (DEP-10).

    Lo usa inventario al pedir la baja de un producto empaquetado, para
    informarle al usuario qué descuentos dejarán de aplicarse (CU-03 paso 2).

    Recibe: el producto empaquetado que se quiere dar de baja.
    Devuelve: una lista con los nombres de sus descuentos (vacía si no tiene).
    """
    raise NotImplementedError("Módulo de descuentos no implementado (DEP-10).")
