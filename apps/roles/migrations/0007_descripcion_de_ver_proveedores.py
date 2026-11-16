"""
La descripción del permiso de ver los proveedores incluye la pestaña del
gráfico de precios: con ese permiso se compara el precio de compra de un
producto en los catálogos de los proveedores.
"""

from django.db import migrations

NOMBRE = "proveedores.ver_proveedores"
ANTERIOR = (
    "Permite ingresar a la lista de proveedores, ver los proveedores y su información, "
    "realizar búsquedas mediante texto, ver y descargar el catálogo de precios de un "
    "proveedor, ver sus pedidos y consultas pendientes, y acceder a la pestaña de consultas "
    "de disponibilidad."
)
NUEVA = (
    "Permite ingresar a la lista de proveedores, ver los proveedores y su información, "
    "realizar búsquedas mediante texto, ver y descargar el catálogo de precios de un "
    "proveedor, ver sus pedidos y consultas pendientes, y acceder a la pestaña de consultas "
    "de disponibilidad y a la pestaña del gráfico de precios."
)


def cambiar(descripcion):
    def aplicar(apps, schema_editor):
        apps.get_model("roles", "Permiso").objects.filter(nombre=NOMBRE).update(
            descripcion=descripcion
        )

    return aplicar


class Migration(migrations.Migration):

    dependencies = [
        ("roles", "0006_permisos_de_proveedores"),
    ]

    operations = [
        migrations.RunPython(cambiar(NUEVA), cambiar(ANTERIOR)),
    ]
