"""
Datos iniciales de la gestión de roles: los permisos del sistema y los roles de
gerente (id 1, con todos los permisos) y de empleado (id 2, con todos menos el
de modificar la fórmula de cálculo).

Cada módulo que agregue permisos más adelante lo hace con su propia migración,
y se los asigna también al rol de gerente.
"""

from django.core.management.color import no_style
from django.db import migrations

PERMISOS = [
    ("inventario.alta_categoria", "Permite crear categorías nuevas."),
    ("inventario.baja_categoria", "Permite dar de baja categorías."),
    ("inventario.alta_marca", "Permite crear marcas nuevas."),
    ("inventario.baja_marca", "Permite dar de baja marcas."),
    ("inventario.alta_modelo", "Permite crear modelos nuevos."),
    ("inventario.baja_modelo", "Permite dar de baja modelos."),
    ("inventario.alta_tamano", "Permite crear tamaños nuevos."),
    ("inventario.baja_tamano", "Permite dar de baja tamaños."),
    (
        "inventario.ver_inventario",
        "Permite ingresar al inventario del sistema, ver los productos y su información, y "
        "realizar búsquedas mediante texto o filtros.",
    ),
    ("inventario.alta_producto", "Permite ingresar un nuevo producto al inventario."),
    (
        "inventario.modificar_producto",
        "Permite modificar los parámetros de un producto ya existente en el inventario "
        "(incluyendo su umbral mínimo).",
    ),
    (
        "inventario.modificar_formula",
        "Permite modificar los valores de la fórmula de cálculo (lo cual modifica el precio "
        "de venta de todos los productos existentes en el inventario).",
    ),
    ("inventario.fraccionar_producto", "Permite fraccionar un producto empaquetado."),
    ("inventario.baja_producto", "Permite dar de baja un producto del inventario."),
    (
        "descuentos.ver_descuentos",
        "Permite ingresar a la lista de descuentos del sistema (pestaña de descuentos por "
        "plazo y pestaña de descuentos por expiración), ver los descuentos y su información, "
        "ver los productos de un descuento por plazo y los lotes de un descuento por "
        "expiración, y realizar búsquedas mediante texto o filtros.",
    ),
    ("descuentos.alta_descuento_plazo", "Permite crear un descuento por plazo."),
    (
        "descuentos.modificar_descuento_plazo",
        "Permite modificar los valores de un descuento por plazo.",
    ),
    (
        "descuentos.act_desac_descuento",
        "Permite activar o desactivar un descuento por plazo existente.",
    ),
    (
        "descuentos.baja_descuento_plazo",
        "Permite dar de baja un descuento por plazo existente.",
    ),
    (
        "descuentos.alta_descuento_expiracion",
        "Permite crear un descuento por expiración (para poder crear un descuento por "
        "expiración de forma automática al crear un producto expirable, se debe tener este "
        "permiso).",
    ),
    (
        "descuentos.modificar_descuento_expiracion",
        "Permite modificar los valores de un descuento por expiración.",
    ),
    (
        "descuentos.baja_descuento_expiracion",
        "Permite dar de baja un descuento por expiración.",
    ),
    (
        "descuentos.cargar_lotes",
        "Permite modificar los lotes de un descuento por expiración (para que el sistema "
        "pida la carga de lotes al aceptar el ingreso de un pedido de mercancía o durante la "
        "creación de un producto, se debe tener este permiso).",
    ),
    (
        "ventas.ver_ventas",
        "Permite ingresar al registro de ventas (pestaña de ventas y pestaña de reservas), "
        "ver las ventas y su información (detalles de venta o detalles de reserva), y "
        "realizar búsquedas mediante texto o filtros. Además, permite ver el historial de "
        "descuentos.",
    ),
    ("ventas.registrar_venta", "Permite registrar y cobrar una venta."),
    ("ventas.anular_venta", "Permite anular una venta registrada."),
    ("ventas.gestionar_reservas", "Permite confirmar o cancelar una reserva pendiente."),
    (
        "clientes.ver_clientes",
        "Permite ingresar a la lista de clientes, ver los clientes y su información, y "
        "realizar búsquedas mediante texto o filtros.",
    ),
    ("clientes.alta_cliente", "Permite registrar un cliente en el sistema."),
    ("clientes.modificar_cliente", "Permite modificar los valores de un cliente."),
    ("clientes.baja_cliente", "Permite dar de baja un cliente."),
]


def cargar(apps, schema_editor):
    Permiso = apps.get_model("roles", "Permiso")
    Rol = apps.get_model("roles", "Rol")
    permisos = Permiso.objects.bulk_create(
        [Permiso(nombre=nombre, descripcion=descripcion) for nombre, descripcion in PERMISOS]
    )

    gerente = Rol.objects.create(id=1, nombre_rol="Gerente", descripcion="Acceso total al sistema.")
    gerente.permisos.set(permisos)
    empleado = Rol.objects.create(
        id=2,
        nombre_rol="Empleado",
        descripcion="Gestión de productos, descuentos, ventas, reservas y clientes.",
    )
    empleado.permisos.set([p for p in permisos if p.nombre != "inventario.modificar_formula"])

    # Los id 1 y 2 se dieron a mano: el contador sigue desde el mayor, para que
    # los roles nuevos empiecen en el 3.
    conexion = schema_editor.connection
    with conexion.cursor() as cursor:
        for sentencia in conexion.ops.sequence_reset_sql(no_style(), [Rol]):
            cursor.execute(sentencia)


def borrar(apps, schema_editor):
    apps.get_model("roles", "Rol").objects.all().delete()
    apps.get_model("roles", "Permiso").objects.all().delete()


class Migration(migrations.Migration):

    dependencies = [
        ("roles", "0001_initial"),
    ]

    operations = [
        migrations.RunPython(cargar, borrar),
    ]
