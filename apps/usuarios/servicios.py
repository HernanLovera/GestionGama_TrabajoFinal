"""
Puntos de contacto del módulo de usuarios con los demás módulos — Gestión Gama.

Los otros módulos le preguntan a este si un usuario puede realizar una
operación, sin saber cómo se manejan los roles y permisos por dentro.
"""

# Respuesta provisoria hasta que exista la gestión de roles y permisos.
#
# Cada permiso corresponde a una operación del sistema y tiene asociados los
# roles que pueden realizarla. Por ahora solo existen los roles de gerente y
# de empleado. Cuando se implemente la gestión de roles, este diccionario se
# reemplaza por la consulta real, sin cambiar a quienes llaman a
# tiene_permiso().
PERMISOS_PROVISORIOS = {
    # Alta y baja de categorías, marcas, modelos y tamaños: gerente y empleado.
    **{
        f"inventario.{operacion}_{clasificacion}": {"gerente", "empleado"}
        for clasificacion in ("categoria", "marca", "modelo", "tamano")
        for operacion in ("alta", "baja")
    },
    # Ver la pantalla del inventario (su lista, filtros y búsqueda): gerente y empleado.
    "inventario.ver_inventario": {"gerente", "empleado"},
    # Dar de alta productos (y su fraccionado): gerente y empleado.
    "inventario.alta_producto": {"gerente", "empleado"},
    # Modificar productos (empaquetados y fraccionados): gerente y empleado.
    "inventario.modificar_producto": {"gerente", "empleado"},
    # Modificar la fórmula de cálculo de los precios de venta: solo el gerente.
    "inventario.modificar_formula": {"gerente"},
    # Fraccionar paquetes de un producto empaquetado: gerente y empleado.
    "inventario.fraccionar_producto": {"gerente", "empleado"},
    # Dar de baja productos empaquetados (y su fraccionado): gerente y empleado.
    "inventario.baja_producto": {"gerente", "empleado"},
    # Ver la pantalla de descuentos (su lista, filtro por estado y búsqueda): gerente y empleado.
    "descuentos.ver_descuentos": {"gerente", "empleado"},
    # Dar de alta descuentos por plazo: gerente y empleado.
    "descuentos.alta_descuento_plazo": {"gerente", "empleado"},
    # Modificar descuentos por plazo (nombre y porcentaje): gerente y empleado.
    "descuentos.modificar_descuento_plazo": {"gerente", "empleado"},
    "descuentos.modificar_descuento_expiracion": {"gerente", "empleado"},
    # Activar y desactivar descuentos por plazo: gerente y empleado.
    "descuentos.act_desac_descuento": {"gerente", "empleado"},
    # Dar de baja descuentos por plazo: gerente y empleado.
    "descuentos.baja_descuento_plazo": {"gerente", "empleado"},
    "descuentos.baja_descuento_expiracion": {"gerente", "empleado"},
    # Dar de alta descuentos por expiración: gerente y empleado.
    "descuentos.alta_descuento_expiracion": {"gerente", "empleado"},
    # Modificar los lotes de un descuento por expiración: gerente y empleado.
    "descuentos.cargar_lotes": {"gerente", "empleado"},
    # Ver la pantalla de ventas (su lista, filtros, búsqueda, los productos de
    # cada venta y el historial de descuentos): gerente y empleado.
    "ventas.ver_ventas": {"gerente", "empleado"},
    # Registrar ventas: gerente y empleado.
    "ventas.registrar_venta": {"gerente", "empleado"},
    # Anular ventas, también las de otros cajeros: gerente y empleado.
    "ventas.anular_venta": {"gerente", "empleado"},
    # Gestionar las reservas pendientes (confirmarlas y cancelarlas), de
    # cualquier cliente: gerente y empleado.
    "ventas.gestionar_reservas": {"gerente", "empleado"},
    # Ver la pantalla de clientes (su lista y la búsqueda): gerente y empleado.
    "clientes.ver_clientes": {"gerente", "empleado"},
    # Dar de alta, modificar y dar de baja clientes: gerente y empleado.
    "clientes.alta_cliente": {"gerente", "empleado"},
    "clientes.modificar_cliente": {"gerente", "empleado"},
    "clientes.baja_cliente": {"gerente", "empleado"},
}


def tiene_permiso(usuario, permiso):
    """
    Indica si el usuario puede realizar la operación identificada por
    `permiso` (por ejemplo, "inventario.alta_marca").

    Un permiso desconocido o un usuario sin rol (por ejemplo, alguien que no
    inició sesión) no tienen acceso.
    """
    return getattr(usuario, "rol", None) in PERMISOS_PROVISORIOS.get(permiso, set())
