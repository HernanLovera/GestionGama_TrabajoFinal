"""
Puntos de contacto del módulo de usuarios con los demás módulos — Gestión Gama.

Los otros módulos le preguntan a este si un usuario puede realizar una
operación o si es el gerente, sin saber cómo se manejan los roles y los permisos
por dentro.
"""

from django.contrib.sessions.models import Session


def tiene_permiso(usuario, permiso):
    """
    Indica si el usuario puede realizar la operación identificada por
    `permiso` (por ejemplo, "inventario.alta_marca"): si está activo y alguno
    de sus roles activos tiene ese permiso. Con varios roles, suma los permisos
    de todos.

    Se consulta en cada pedido, así que un cambio de roles o de permisos se
    aplica en el momento. Sin sesión, sin roles o con un permiso que no existe,
    no tiene acceso.
    """
    if not usuario.is_authenticated or not usuario.is_active:
        return False
    return usuario.roles.filter(baja=False, permisos__nombre=permiso).exists()


def es_gerente(usuario):
    """Indica si el usuario es el gerente: está activo y tiene el rol de gerente."""
    if not usuario.is_authenticated or not usuario.is_active:
        return False
    return any(rol.es_gerente for rol in usuario.roles.filter(baja=False))


def revocar_rol(rol):
    """
    Le quita el rol a todos los usuarios que lo tienen asignado, sin tocar sus
    otros roles. Lo usa la baja del rol, dentro de su transacción.
    """
    rol.usuarios.clear()


def cerrar_sesiones(usuario):
    """
    Cierra todas las sesiones abiertas del usuario, en cualquier navegador: la
    próxima pantalla que pida lo lleva al inicio de sesión.
    """
    for sesion in Session.objects.all():
        if sesion.get_decoded().get("_auth_user_id") == str(usuario.pk):
            sesion.delete()


def primera_pantalla(usuario):
    """
    El nombre de la dirección de la primera pantalla que el usuario puede ver,
    en el orden del menú lateral (inventario, ventas, pedidos, proveedores,
    clientes y descuentos). Si no puede ver ninguna, el de la pantalla sin
    pantallas.
    """
    pantallas = (
        ("inventario.ver_inventario", "inventario:inventario"),
        ("ventas.ver_ventas", "ventas:ventas"),
        ("pedidos.ver_pedidos", "pedidos:pedidos"),
        ("proveedores.ver_proveedores", "proveedores:proveedores"),
        ("clientes.ver_clientes", "clientes:clientes"),
        ("descuentos.ver_descuentos", "descuentos:descuentos"),
    )
    for permiso, pantalla in pantallas:
        if tiene_permiso(usuario, permiso):
            return pantalla
    return "usuarios:sin_rol"
