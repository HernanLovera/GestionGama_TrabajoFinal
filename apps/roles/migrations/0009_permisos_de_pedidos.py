"""
Los permisos del módulo de pedidos: ver los pedidos, realizarlos y confirmar su
llegada o su rechazo. Los reciben los roles Gerente y Empleado.
"""

from django.db import migrations

PERMISOS = {
    "pedidos.ver_pedidos": (
        "Permite ingresar a la lista de pedidos, ver los pedidos y su información, y "
        "realizar búsquedas mediante texto o filtros."
    ),
    "pedidos.realizar_pedido": (
        "Permite realizar pedidos de mercancía a los proveedores, también a partir de una "
        "consulta de disponibilidad."
    ),
    "pedidos.confirmar_pedido": (
        "Permite confirmar la llegada o el rechazo de un pedido de mercancía."
    ),
}


def agregar_permisos(apps, schema_editor):
    Permiso = apps.get_model("roles", "Permiso")
    Rol = apps.get_model("roles", "Rol")
    permisos = [
        Permiso.objects.create(nombre=nombre, descripcion=descripcion)
        for nombre, descripcion in PERMISOS.items()
    ]
    for rol in Rol.objects.filter(nombre_rol__in=["Gerente", "Empleado"]):
        rol.permisos.add(*permisos)


def quitar_permisos(apps, schema_editor):
    apps.get_model("roles", "Permiso").objects.filter(nombre__in=PERMISOS).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("roles", "0008_permiso_de_realizar_consultas"),
    ]

    operations = [
        migrations.RunPython(agregar_permisos, quitar_permisos),
    ]
