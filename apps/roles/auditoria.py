"""
Las instancias de los logs de auditoría de roles — Gestión Gama.

Cómo se ve un rol en el antes y el después de un log, con sus permisos como
renglones, y los usuarios a los que la baja de un rol se lo quita, como
afectados.
"""

from apps.auditoria.servicios import agregar_afectado, instancia
from apps.usuarios.auditoria import datos_del_usuario


def del_rol(rol):
    """El rol, leído de la base, con sus permisos por su nombre."""
    rol = type(rol).objects.get(pk=rol.pk)
    datos = instancia(rol)
    datos["permisos"] = sorted(rol.permisos.values_list("nombre", flat=True))
    return {"rol": datos}


def fotos_de_la_baja(rol, fotos):
    """Antes de la baja: el rol y los usuarios que lo tienen, como estaban."""
    fotos["anterior"] = del_rol(rol)
    fotos["usuarios"] = [
        (usuario, datos_del_usuario(usuario)) for usuario in rol.usuarios.order_by("pk")
    ]
    return fotos["anterior"]


def despues_de_la_baja(rol, fotos):
    """Después de la baja: el rol y los usuarios que lo perdieron, como afectados."""
    posterior = del_rol(rol)
    for numero, (usuario, antes) in enumerate(fotos["usuarios"]):
        agregar_afectado(
            fotos["anterior"],
            posterior,
            "usuario" + ("" if numero == 0 else f" {numero + 1}"),
            antes,
            datos_del_usuario(usuario),
            ("nombre_usuario", "apellido_usuario", "correo_usuario"),
        )
    return posterior
