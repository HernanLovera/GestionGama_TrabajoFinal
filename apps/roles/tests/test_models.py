"""
Pruebas del modelo del módulo de Roles — Gestión Gama.

Pruebas unitarias del modelo (paso 1 del plan, D-536): los permisos y los roles
iniciales que carga la migración, el rol de gerente, las reglas de los datos
del rol, el nombre único, el alta, la modificación y la baja lógica con la
revocación a los usuarios, y las operaciones simultáneas.

Fuentes: CU-70, CU-71, CU-72, CO-74 a CO-80, los DSD de CO-76, CO-78 y CO-80,
RF-20, RF-21, el modelo relacional y las decisiones del autor D-536 a D-549.

Los nombres de los atributos (nombre, descripcion; nombre_rol, descripcion,
baja, permisos), de las operaciones (crear, modificar, dar_baja), de la
propiedad es_gerente y del punto de contacto revocar_rol son los de las
decisiones D-537, D-540, D-543 y D-546.
"""

import threading
from unittest.mock import patch

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, connection, transaction

from apps.roles.models import Permiso, Rol

from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import REVOCAR_ROL, guardar_rol, nombres_de, permiso, permisos

# Los permisos del sistema, con su descripción (D-538, sección 2.1).
PERMISOS_DEL_SISTEMA = {
    "inventario.alta_categoria": "Permite crear categorías nuevas.",
    "inventario.baja_categoria": "Permite dar de baja categorías.",
    "inventario.alta_marca": "Permite crear marcas nuevas.",
    "inventario.baja_marca": "Permite dar de baja marcas.",
    "inventario.alta_modelo": "Permite crear modelos nuevos.",
    "inventario.baja_modelo": "Permite dar de baja modelos.",
    "inventario.alta_tamano": "Permite crear tamaños nuevos.",
    "inventario.baja_tamano": "Permite dar de baja tamaños.",
    "inventario.ver_inventario": (
        "Permite ingresar al inventario del sistema, ver los productos y su información, y "
        "realizar búsquedas mediante texto o filtros."
    ),
    "inventario.alta_producto": "Permite ingresar un nuevo producto al inventario.",
    "inventario.modificar_producto": (
        "Permite modificar los parámetros de un producto ya existente en el inventario "
        "(incluyendo su umbral mínimo)."
    ),
    "inventario.modificar_formula": (
        "Permite modificar los valores de la fórmula de cálculo (lo cual modifica el precio "
        "de venta de todos los productos existentes en el inventario)."
    ),
    "inventario.modificar_precio_en_masa": (
        "Permite modificar en un porcentaje el precio de compra de los productos que "
        "cumplen los filtros elegidos (lo cual modifica también su precio de venta)."
    ),
    "inventario.fraccionar_producto": "Permite fraccionar un producto empaquetado.",
    "inventario.baja_producto": "Permite dar de baja un producto del inventario.",
    "descuentos.ver_descuentos": (
        "Permite ingresar a la lista de descuentos del sistema (pestaña de descuentos por "
        "plazo y pestaña de descuentos por expiración), ver los descuentos y su información, "
        "ver los productos de un descuento por plazo y los lotes de un descuento por "
        "expiración, y realizar búsquedas mediante texto o filtros."
    ),
    "descuentos.alta_descuento_plazo": "Permite crear un descuento por plazo.",
    "descuentos.modificar_descuento_plazo": (
        "Permite modificar los valores de un descuento por plazo."
    ),
    "descuentos.act_desac_descuento": (
        "Permite activar o desactivar un descuento por plazo existente."
    ),
    "descuentos.baja_descuento_plazo": "Permite dar de baja un descuento por plazo existente.",
    "descuentos.alta_descuento_expiracion": (
        "Permite crear un descuento por expiración (para poder crear un descuento por "
        "expiración de forma automática al crear un producto expirable, se debe tener este "
        "permiso)."
    ),
    "descuentos.modificar_descuento_expiracion": (
        "Permite modificar los valores de un descuento por expiración."
    ),
    "descuentos.baja_descuento_expiracion": "Permite dar de baja un descuento por expiración.",
    "inventario.cargar_lotes": (
        "Permite modificar los lotes de un producto expirable (para que el sistema pida la "
        "carga de lotes al fraccionar, al aceptar el ingreso de un pedido de mercancía o "
        "durante la creación de un producto, se debe tener este permiso)."
    ),
    "ventas.ver_ventas": (
        "Permite ingresar al registro de ventas (pestaña de ventas y pestaña de reservas), "
        "ver las ventas y su información (detalles de venta o detalles de reserva), y "
        "realizar búsquedas mediante texto o filtros. Además, permite ver el historial de "
        "descuentos."
    ),
    "ventas.registrar_venta": "Permite registrar y cobrar una venta.",
    "ventas.anular_venta": "Permite anular una venta registrada.",
    "ventas.gestionar_reservas": "Permite confirmar o cancelar una reserva pendiente.",
    "clientes.ver_clientes": (
        "Permite ingresar a la lista de clientes, ver los clientes y su información, y "
        "realizar búsquedas mediante texto o filtros."
    ),
    "clientes.alta_cliente": "Permite registrar un cliente en el sistema.",
    "clientes.modificar_cliente": "Permite modificar los valores de un cliente.",
    "clientes.baja_cliente": "Permite dar de baja un cliente.",
    "clientes.reactivar_cliente": "Permite reactivar un cliente dado de baja.",
    "proveedores.ver_proveedores": (
        "Permite ingresar a la lista de proveedores, ver los proveedores y su "
        "información, realizar búsquedas mediante texto, ver y descargar el catálogo de "
        "precios de un proveedor, ver sus pedidos y consultas pendientes, y acceder a la "
        "pestaña de consultas de disponibilidad y a la pestaña del gráfico de precios."
    ),
    "proveedores.alta_proveedor": "Permite registrar un proveedor en el sistema.",
    "proveedores.modificar_proveedor": "Permite modificar los datos de un proveedor.",
    "proveedores.baja_proveedor": "Permite dar de baja un proveedor.",
    "proveedores.realizar_consulta": (
        "Permite realizar consultas de disponibilidad a los proveedores."
    ),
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

# Los permisos que el Empleado no tiene: solo los tiene el Gerente (D-539, D-817, D-1284).
SOLO_DEL_GERENTE = {
    "inventario.modificar_formula",
    "inventario.modificar_precio_en_masa",
    "proveedores.alta_proveedor",
    "proveedores.modificar_proveedor",
    "proveedores.baja_proveedor",
    "proveedores.realizar_consulta",
}

NOMBRE_OBLIGATORIO = "El nombre es obligatorio."
DESCRIPCION_OBLIGATORIA = "La descripción es obligatoria."
NOMBRE_LARGO = "El nombre no puede superar los 50 caracteres."
DESCRIPCION_LARGA = "La descripción no puede superar los 500 caracteres."
NOMBRE_REPETIDO = "Ya existe un rol con ese nombre."
SIN_PERMISOS = "El rol debe tener al menos un permiso."
DADO_DE_BAJA = "El rol ya está dado de baja."
NO_SE_MODIFICA_DADO_DE_BAJA = "No se puede modificar: el rol está dado de baja."


# ---------------------------------------------------------------------------- ayudas


def crear(nombre="Cajero", descripcion="Registra y cobra ventas.", nombres=None):
    """Da de alta un rol; por defecto, Cajero con el permiso de registrar ventas."""
    if nombres is None:
        nombres = ("ventas.registrar_venta",)
    return Rol.crear(nombre, descripcion, permisos(*nombres))


def errores_del_alta(*argumentos, **cambios):
    """Los errores, por atributo, del alta (que debe rechazarse)."""
    with pytest.raises(ValidationError) as rechazo:
        crear(*argumentos, **cambios)
    return rechazo.value.message_dict


def errores_de_la_modificacion(rol, nombre, descripcion, permisos_nuevos=None):
    """Los errores de la modificación; sin permisos nuevos, con los que el rol ya tiene."""
    if permisos_nuevos is None:
        permisos_nuevos = list(rol.permisos.all())
    with pytest.raises(ValidationError) as rechazo:
        rol.modificar(nombre, descripcion, permisos_nuevos)
    return rechazo.value.message_dict


def datos_de(rol):
    rol.refresh_from_db()
    return (rol.nombre_rol, rol.descripcion, rol.baja, nombres_de(rol))


def roles():
    """Los nombres de todos los roles, con su baja."""
    return sorted(Rol.objects.values_list("nombre_rol", "baja"))


def en_otra_conexion(funcion):
    """
    Ejecuta la función en otro hilo, con su propia conexión a la base. Devuelve
    el hilo y un diccionario donde queda lo que devolvió ("resultado") o el
    error ("error").
    """
    salida = {}

    def correr():
        try:
            salida["resultado"] = funcion()
        except Exception as error:  # noqa: BLE001
            salida["error"] = error
        finally:
            connection.close()

    hilo = threading.Thread(target=correr)
    hilo.start()
    return hilo, salida


INICIALES = [("Empleado", False), ("Gerente", False)]


# ############################################################################
# 1. PERMISOS Y ROLES INICIALES — RF-20, RF-21, D-537 a D-540
# ############################################################################


@pytest.mark.django_db
class TestPermisosYRolesIniciales:
    def test_los_permisos_del_sistema(self):
        """[CP-1032]"""
        assert dict(Permiso.objects.values_list("nombre", "descripcion")) == PERMISOS_DEL_SISTEMA
        assert Permiso.objects.count() == 41

    def test_los_roles_iniciales(self):
        """[CP-1033]"""
        gerente = Rol.objects.get(pk=1)
        assert (gerente.nombre_rol, gerente.descripcion, gerente.baja) == (
            "Gerente",
            "Acceso total al sistema.",
            False,
        )

        empleado = Rol.objects.get(pk=2)
        assert datos_de(empleado) == (
            "Empleado",
            "Gestión de productos, descuentos, ventas, reservas y clientes.",
            False,
            set(PERMISOS_DEL_SISTEMA) - SOLO_DEL_GERENTE,
        )

        assert Rol.objects.count() == 2

    def test_los_roles_nuevos_no_toman_los_id_de_los_iniciales(self):
        """[CP-1035]"""
        rol = crear()

        assert rol.pk > 2
        assert Rol.objects.get(pk=1).nombre_rol == "Gerente"
        assert Rol.objects.get(pk=2).nombre_rol == "Empleado"

    def test_reconocer_el_rol_de_gerente(self, gerente_rol, cajero):
        """[CP-1036]"""
        assert gerente_rol.es_gerente is True
        assert Rol.objects.get(pk=2).es_gerente is False
        assert cajero.es_gerente is False


# ############################################################################
# 2. ALTA DE ROL — CU-70, CO-74 a CO-76, D-541 a D-543, D-547
# ############################################################################


@pytest.mark.django_db
class TestAltaDeRol:
    def test_alta_con_datos_validos(self):
        """[CP-1037]"""
        rol = crear(nombres=("ventas.ver_ventas", "ventas.registrar_venta"))

        assert rol == Rol.objects.get(nombre_rol="Cajero")
        assert datos_de(rol) == (
            "Cajero",
            "Registra y cobra ventas.",
            False,
            {"ventas.ver_ventas", "ventas.registrar_venta"},
        )

    def test_se_quitan_los_espacios_de_los_extremos(self):
        """[CP-1038]"""
        rol = crear("  Cajero  ", "  Registra y cobra ventas.  ")

        assert datos_de(rol)[:2] == ("Cajero", "Registra y cobra ventas.")

    @pytest.mark.parametrize(
        "nombre, descripcion, esperado",
        [
            ("", "Registra y cobra ventas.", {"nombre_rol": [NOMBRE_OBLIGATORIO]}),
            ("   ", "Registra y cobra ventas.", {"nombre_rol": [NOMBRE_OBLIGATORIO]}),
            ("Cajero", "", {"descripcion": [DESCRIPCION_OBLIGATORIA]}),
            ("Cajero", "   ", {"descripcion": [DESCRIPCION_OBLIGATORIA]}),
        ],
        ids=["sin-nombre", "nombre-con-espacios", "sin-descripcion", "descripcion-con-espacios"],
    )
    def test_datos_obligatorios(self, nombre, descripcion, esperado):
        """[CP-1039]"""
        assert errores_del_alta(nombre, descripcion) == esperado
        assert roles() == INICIALES

    def test_largo_del_nombre_y_de_la_descripcion(self):
        """[CP-1040]"""
        rol = crear("a" * 50, "b" * 500)
        assert datos_de(rol)[:2] == ("a" * 50, "b" * 500)

        assert errores_del_alta("c" * 51) == {"nombre_rol": [NOMBRE_LARGO]}
        assert errores_del_alta("Cajero", "d" * 501) == {"descripcion": [DESCRIPCION_LARGA]}
        assert Rol.objects.count() == 3

    def test_el_nombre_admite_cualquier_caracter(self):
        """[CP-1041]"""
        rol = crear(
            "Encargado de depósito Nº 2 (turno mañana)",
            "Controla el stock: altas, bajas y fraccionamiento.",
            ("inventario.ver_inventario",),
        )

        assert datos_de(rol)[:2] == (
            "Encargado de depósito Nº 2 (turno mañana)",
            "Controla el stock: altas, bajas y fraccionamiento.",
        )

    def test_el_rol_debe_tener_al_menos_un_permiso(self):
        """[CP-1042]"""
        assert errores_del_alta(nombres=()) == {"permisos": [SIN_PERMISOS]}
        assert roles() == INICIALES

    def test_varios_errores_a_la_vez(self):
        """[CP-1043]"""
        assert errores_del_alta("", "e" * 501, ()) == {
            "nombre_rol": [NOMBRE_OBLIGATORIO],
            "descripcion": [DESCRIPCION_LARGA],
            "permisos": [SIN_PERMISOS],
        }
        assert roles() == INICIALES

    @pytest.mark.parametrize("nombre", ["cajero", " CAJERO ", "gerente"])
    def test_nombre_repetido(self, cajero, repositor, nombre):
        """[CP-1044] pasos 1 a 3"""
        assert errores_del_alta(nombre) == {"nombre_rol": [NOMBRE_REPETIDO]}
        assert roles() == sorted(INICIALES + [("Cajero", False), ("Repositor", True)])

    def test_se_usa_el_nombre_de_un_rol_dado_de_baja(self, cajero, repositor):
        """[CP-1044] paso 4"""
        nuevo = crear("Repositor", "Repone la mercadería.", ("inventario.ver_inventario",))

        assert nuevo.pk != repositor.pk
        assert datos_de(nuevo)[2] is False
        assert datos_de(repositor) == (
            "Repositor",
            "Repone la mercadería.",
            True,
            {"inventario.ver_inventario"},
        )

    def test_las_tildes_se_distinguen(self, cajero):
        """[CP-1044] paso 5"""
        rol = crear("Cajéro")

        assert datos_de(rol)[0] == "Cajéro"


@pytest.mark.django_db(transaction=True)
class TestAltasSimultaneas:
    def test_dos_altas_con_el_mismo_nombre(self):
        """[CP-1045]"""
        registrar = permiso("ventas.registrar_venta")

        with transaction.atomic():
            Rol.crear("Cajero", "Registra y cobra ventas.", [registrar])
            hilo, segunda = en_otra_conexion(
                lambda: Rol.crear("CAJERO", "Cobra ventas.", [registrar])
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].message_dict == {"nombre_rol": [NOMBRE_REPETIDO]}
        assert list(
            Rol.objects.filter(nombre_rol__iexact="cajero").values_list("nombre_rol", flat=True)
        ) == ["Cajero"]


# ############################################################################
# 3. MODIFICACIÓN DE ROL — CU-71, CO-77, CO-78, D-541 a D-545, D-547
# ############################################################################


@pytest.mark.django_db
class TestModificacionDeRol:
    def test_modificar_con_datos_validos(self, cajero):
        """[CP-1046]"""
        devuelto = cajero.modificar(
            " Cajero principal ", "Registra, cobra y anula ventas.", list(cajero.permisos.all())
        )

        assert devuelto == cajero
        assert datos_de(cajero) == (
            "Cajero principal",
            "Registra, cobra y anula ventas.",
            False,
            {"ventas.ver_ventas", "ventas.registrar_venta"},
        )

        cajero.modificar(
            "CAJERO PRINCIPAL", "Registra, cobra y anula ventas.", list(cajero.permisos.all())
        )
        assert datos_de(cajero)[0] == "CAJERO PRINCIPAL"

    @pytest.mark.parametrize(
        "nombre, descripcion, esperado",
        [
            (
                "",
                "   ",
                {"nombre_rol": [NOMBRE_OBLIGATORIO], "descripcion": [DESCRIPCION_OBLIGATORIA]},
            ),
            (
                "f" * 51,
                "g" * 501,
                {"nombre_rol": [NOMBRE_LARGO], "descripcion": [DESCRIPCION_LARGA]},
            ),
        ],
        ids=["obligatorios", "largos"],
    )
    def test_modificar_con_datos_invalidos(self, cajero, nombre, descripcion, esperado):
        """[CP-1047]"""
        antes = datos_de(cajero)

        assert errores_de_la_modificacion(cajero, nombre, descripcion) == esperado
        assert datos_de(Rol.objects.get(pk=cajero.pk)) == antes

    def test_modificar_al_nombre_de_otro_rol(self, cajero, repositor):
        """[CP-1048]"""
        antes = datos_de(cajero)
        assert errores_de_la_modificacion(cajero, "empleado", "Registra y cobra ventas.") == {
            "nombre_rol": [NOMBRE_REPETIDO]
        }
        assert datos_de(Rol.objects.get(pk=cajero.pk)) == antes

        cajero.modificar("Repositor", "Registra y cobra ventas.", list(cajero.permisos.all()))
        assert datos_de(cajero)[0] == "Repositor"
        assert datos_de(repositor) == (
            "Repositor",
            "Repone la mercadería.",
            True,
            {"inventario.ver_inventario"},
        )

    def test_no_se_modifica_el_rol_de_gerente(self, gerente_rol):
        """[CP-1049]"""
        antes = datos_de(gerente_rol)

        with pytest.raises(ValidationError) as rechazo:
            gerente_rol.modificar("Dueño", "Acceso total.", list(gerente_rol.permisos.all()))

        assert rechazo.value.messages == ["El rol de gerente no se puede modificar."]
        assert datos_de(Rol.objects.get(pk=1)) == antes

    def test_no_se_modifica_un_rol_dado_de_baja(self, repositor):
        """[CP-1050]"""
        antes = datos_de(repositor)

        with pytest.raises(ValidationError) as rechazo:
            repositor.modificar(
                "Repositor nocturno", "Repone de noche.", list(repositor.permisos.all())
            )

        assert rechazo.value.messages == [NO_SE_MODIFICA_DADO_DE_BAJA]
        assert datos_de(Rol.objects.get(pk=repositor.pk)) == antes


@pytest.mark.django_db(transaction=True)
class TestModificacionesSimultaneas:
    def test_dos_modificaciones_al_mismo_nombre(self):
        """[CP-1066]"""
        registrar = [permiso("ventas.registrar_venta")]
        cajero = Rol.crear("Cajero", "Registra y cobra ventas.", registrar)
        repositor = Rol.crear("Repositor", "Repone la mercadería.", registrar)

        with transaction.atomic():
            Rol.objects.get(pk=cajero.pk).modificar(
                "Vendedor", "Registra y cobra ventas.", registrar
            )
            hilo, segunda = en_otra_conexion(
                lambda: Rol.objects.get(pk=repositor.pk).modificar(
                    "VENDEDOR", "Repone la mercadería.", registrar
                )
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(segunda.get("error"), ValidationError)
        assert segunda["error"].message_dict == {"nombre_rol": [NOMBRE_REPETIDO]}
        assert list(
            Rol.objects.filter(nombre_rol__iexact="vendedor").values_list("pk", flat=True)
        ) == [cajero.pk]
        repositor.refresh_from_db()
        assert repositor.nombre_rol == "Repositor"


# ############################################################################
# 4. BAJA Y ELIMINACIÓN DE ROL — CU-72, CO-79, CO-80, D-543 a D-547
# ############################################################################


@pytest.mark.django_db
class TestBajaDeRol:
    def test_dar_de_baja_un_rol(self, cajero, revocar):
        """[CP-1051]"""
        cajero.dar_baja()

        assert datos_de(Rol.objects.get(pk=cajero.pk)) == (
            "Cajero",
            "Registra y cobra ventas.",
            True,
            {"ventas.ver_ventas", "ventas.registrar_venta"},
        )
        revocar.assert_called_once_with(cajero)

    def test_la_baja_se_deshace_si_falla_la_revocacion(self, cajero, revocar):
        """[CP-1052]"""
        revocar.side_effect = RuntimeError("Falla al revocar el rol.")

        with pytest.raises(RuntimeError):
            cajero.dar_baja()

        assert datos_de(Rol.objects.get(pk=cajero.pk))[2] is False
        # Paso 2 (agregado por la mutación 1): el rol con el que se pidió la baja.
        assert cajero.baja is False

    def test_no_se_da_de_baja_el_rol_de_gerente(self, gerente_rol, revocar):
        """[CP-1053]"""
        with pytest.raises(ValidationError) as rechazo:
            gerente_rol.dar_baja()

        assert rechazo.value.messages == ["El rol de gerente no se puede dar de baja."]
        assert Rol.objects.get(pk=1).baja is False
        revocar.assert_not_called()

    def test_dar_de_baja_un_rol_ya_dado_de_baja(self, repositor, revocar):
        """[CP-1054]"""
        with pytest.raises(ValidationError) as rechazo:
            repositor.dar_baja()

        assert rechazo.value.messages == [DADO_DE_BAJA]
        revocar.assert_not_called()

    def test_el_rol_de_gerente_no_se_elimina(self, gerente_rol):
        """[CP-1055]"""
        with pytest.raises(ValidationError) as rechazo:
            gerente_rol.delete()

        assert rechazo.value.messages == ["El rol de gerente no se puede eliminar."]
        gerente = Rol.objects.get(pk=1)
        assert gerente.baja is False
        assert set(gerente.permisos.all()) == set(Permiso.objects.all())

    def test_un_rol_que_no_es_el_de_gerente_se_borra_por_codigo(self, cajero):
        """[CP-1067]"""
        cajero.delete()

        assert not Rol.objects.filter(nombre_rol="Cajero").exists()
        assert Permiso.objects.count() == 41
        assert roles() == INICIALES
        assert Rol.objects.get(pk=1).permisos.count() == 41
        assert Rol.objects.get(pk=2).permisos.count() == 35


@pytest.mark.django_db(transaction=True)
class TestOperacionesSimultaneas:
    @pytest.mark.parametrize(
        "segunda, mensaje",
        [
            (lambda rol: rol.dar_baja(), DADO_DE_BAJA),
            (
                lambda rol: rol.modificar(
                    "Cajero principal", "Registra y cobra ventas.", list(rol.permisos.all())
                ),
                NO_SE_MODIFICA_DADO_DE_BAJA,
            ),
        ],
        ids=["baja", "modificacion"],
    )
    def test_la_segunda_operacion_espera_y_ve_la_baja(self, segunda, mensaje):
        """[CP-1056]"""
        cajero = Rol.crear(
            "Cajero", "Registra y cobra ventas.", [permiso("ventas.registrar_venta")]
        )

        with patch(REVOCAR_ROL) as revocar:
            with transaction.atomic():
                Rol.objects.get(pk=cajero.pk).dar_baja()
                hilo, salida = en_otra_conexion(lambda: segunda(Rol.objects.get(pk=cajero.pk)))
                hilo.join(timeout=2)
                esperaba = hilo.is_alive()
            hilo.join(timeout=30)

        assert esperaba
        assert isinstance(salida.get("error"), ValidationError)
        assert salida["error"].messages == [mensaje]
        cajero.refresh_from_db()
        assert (cajero.nombre_rol, cajero.baja) == ("Cajero", True)
        assert revocar.call_count == 1


# ############################################################################
# 5. INTEGRIDAD EN LA BASE — modelo relacional, D-80, D-537, D-542
# ############################################################################


@pytest.mark.django_db
class TestIntegridad:
    def test_el_nombre_del_rol_es_unico_en_la_base(self, cajero):
        """[CP-1059] paso 1"""
        with pytest.raises(IntegrityError), transaction.atomic():
            guardar_rol("CAJERO", "Cobra ventas.")

    def test_la_base_admite_el_nombre_de_un_rol_dado_de_baja(self, cajero):
        """[CP-1059] paso 2"""
        guardar_rol("Cajero", "Cobraba ventas.", baja=True)

        assert Rol.objects.filter(nombre_rol="Cajero").count() == 2

    def test_el_nombre_del_permiso_es_unico_en_la_base(self):
        """[CP-1060]"""
        with pytest.raises(IntegrityError), transaction.atomic():
            Permiso.objects.bulk_create(
                [Permiso(nombre="ventas.ver_ventas", descripcion="Otra descripción.")]
            )


# ############################################################################
# 7. EL ROL DE EMPLEADO — D-573
# ############################################################################


@pytest.mark.django_db
class TestRolDeEmpleado:
    def test_reconocer_el_rol_de_empleado(self, gerente_rol, cajero):
        """[CP-1036] paso 2"""
        assert Rol.objects.get(pk=2).es_empleado is True
        assert gerente_rol.es_empleado is False
        assert cajero.es_empleado is False

    def test_no_se_da_de_baja_el_rol_de_empleado(self, revocar):
        """[CP-1053] paso 2"""
        empleado = Rol.objects.get(pk=2)

        with pytest.raises(ValidationError) as rechazo:
            empleado.dar_baja()

        assert rechazo.value.messages == ["El rol de empleado no se puede dar de baja."]
        assert Rol.objects.get(pk=2).baja is False
        revocar.assert_not_called()

    def test_el_rol_de_empleado_no_se_elimina(self):
        """[CP-1055] paso 2"""
        empleado = Rol.objects.get(pk=2)

        with pytest.raises(ValidationError) as rechazo:
            empleado.delete()

        assert rechazo.value.messages == ["El rol de empleado no se puede eliminar."]
        empleado = Rol.objects.get(pk=2)
        assert empleado.baja is False
        assert empleado.permisos.count() == 35

    def test_el_rol_de_empleado_se_modifica(self):
        """[CP-1124]"""
        empleado = Rol.objects.get(pk=2)
        empleado.modificar("Vendedor", "Atiende el mostrador.", list(empleado.permisos.all()))

        empleado = Rol.objects.get(pk=2)
        assert datos_de(empleado)[:3] == ("Vendedor", "Atiende el mostrador.", False)
        assert empleado.permisos.count() == 35
        assert empleado.es_empleado is True


# ############################################################################
# 8. LA MODIFICACIÓN DE LOS PERMISOS — RF-21, D-622
# ############################################################################


@pytest.mark.django_db
class TestModificacionDeLosPermisos:
    def test_modificar_los_permisos(self, cajero):
        """[CP-1204]"""
        devuelto = cajero.modificar(
            "Cajero", "Registra y cobra ventas.", permisos("inventario.ver_inventario")
        )

        assert devuelto == cajero
        assert datos_de(cajero) == (
            "Cajero",
            "Registra y cobra ventas.",
            False,
            {"inventario.ver_inventario"},
        )

        cajero.modificar(
            "Cajero",
            "Registra y cobra ventas.",
            permisos("ventas.ver_ventas", "ventas.anular_venta", "inventario.ver_inventario"),
        )
        assert datos_de(cajero)[3] == {
            "ventas.ver_ventas",
            "ventas.anular_venta",
            "inventario.ver_inventario",
        }

    def test_modificar_sin_permisos(self, cajero):
        """[CP-1205]"""
        antes = datos_de(cajero)

        assert errores_de_la_modificacion(cajero, "Cajero", "Registra y cobra ventas.", []) == {
            "permisos": [SIN_PERMISOS]
        }
        assert datos_de(Rol.objects.get(pk=cajero.pk)) == antes

        assert errores_de_la_modificacion(cajero, "", "Registra y cobra ventas.", []) == {
            "nombre_rol": [NOMBRE_OBLIGATORIO],
            "permisos": [SIN_PERMISOS],
        }
        assert datos_de(Rol.objects.get(pk=cajero.pk)) == antes

    def test_el_cambio_de_permisos_se_aplica_en_el_momento(self, cajero):
        """[CP-1206]"""
        from apps.usuarios.servicios import tiene_permiso

        usuario = crear_usuario(roles=[cajero])
        assert tiene_permiso(usuario, "ventas.registrar_venta") is True
        assert tiene_permiso(usuario, "inventario.ver_inventario") is False

        cajero.modificar(
            "Cajero",
            "Registra y cobra ventas.",
            permisos("ventas.ver_ventas", "inventario.ver_inventario"),
        )

        assert tiene_permiso(usuario, "ventas.registrar_venta") is False
        assert tiene_permiso(usuario, "inventario.ver_inventario") is True


# ############################################################################
# EL PERMISO DE CARGAR LOTES PASA A INVENTARIO — D-733 (pantallas de inventario)
# ############################################################################


@pytest.mark.django_db(transaction=True)
class TestMigracionDelPermisoDeCargarLotes:
    def test_el_permiso_cambia_de_nombre_y_los_roles_lo_conservan(self):
        """[CP-1332]"""
        from django.db.migrations.executor import MigrationExecutor

        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        try:
            antes = [("roles", "0002_datos_iniciales")]
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            # El permiso como estaba, asignado a Gerente y Empleado. Las pruebas con
            # transacciones reales vacían la base al terminar: si los datos
            # iniciales no están, se cargan acá.
            viejos = ejecutor.loader.project_state(antes).apps
            PermisoViejo = viejos.get_model("roles", "Permiso")
            RolViejo = viejos.get_model("roles", "Rol")
            viejo, _ = PermisoViejo.objects.get_or_create(
                nombre="descuentos.cargar_lotes",
                defaults={"descripcion": "Permite modificar los lotes de un descuento."},
            )
            for pk, nombre in ((1, "Gerente"), (2, "Empleado")):
                rol, _ = RolViejo.objects.get_or_create(
                    pk=pk, defaults={"nombre_rol": nombre, "descripcion": nombre}
                )
                rol.permisos.add(viejo)
            con_el_permiso = set(viejo.roles.values_list("pk", flat=True))
            assert con_el_permiso == {1, 2}  # Gerente y Empleado

            MigrationExecutor(connection).migrate(despues)

            assert not Permiso.objects.filter(nombre="descuentos.cargar_lotes").exists()
            nuevo = Permiso.objects.get(nombre="inventario.cargar_lotes")
            assert nuevo.pk == viejo.pk  # el mismo permiso, renombrado
            assert nuevo.descripcion == (
                "Permite modificar los lotes de un producto expirable (para que el sistema pida "
                "la carga de lotes al fraccionar, al aceptar el ingreso de un pedido de mercancía "
                "o durante la creación de un producto, se debe tener este permiso)."
            )
            assert set(nuevo.roles.values_list("pk", flat=True)) == con_el_permiso

            # Paso 2: deshacer la migración devuelve el permiso como estaba.
            MigrationExecutor(connection).migrate(antes)
            assert not PermisoViejo.objects.filter(nombre="inventario.cargar_lotes").exists()
            devuelto = PermisoViejo.objects.get(nombre="descuentos.cargar_lotes")
            assert devuelto.pk == viejo.pk
            assert devuelto.descripcion == (
                "Permite modificar los lotes de un descuento por expiración (para que el sistema "
                "pida la carga de lotes al aceptar el ingreso de un pedido de mercancía o durante "
                "la creación de un producto, se debe tener este permiso)."
            )
            assert set(devuelto.roles.values_list("pk", flat=True)) == con_el_permiso
        finally:
            MigrationExecutor(connection).migrate(despues)


# ############################################################################
# 9. EL PERMISO DE REACTIVAR CLIENTES — D-752
# ############################################################################


@pytest.mark.django_db(transaction=True)
class TestMigracionDelPermisoDeReactivarClientes:
    def test_el_permiso_nuevo_lo_tienen_los_que_dan_de_baja_clientes(self):
        """[CP-1361]"""
        from django.db.migrations.executor import MigrationExecutor

        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        antes = [("roles", "0003_permiso_de_cargar_lotes")]
        try:
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            # Los roles como estaban. Las pruebas con transacciones reales vacían la
            # base al terminar: si los datos iniciales no están, se cargan acá.
            viejos = ejecutor.loader.project_state(antes).apps
            PermisoViejo = viejos.get_model("roles", "Permiso")
            RolViejo = viejos.get_model("roles", "Rol")
            assert not PermisoViejo.objects.filter(nombre="clientes.reactivar_cliente").exists()
            baja_cliente, _ = PermisoViejo.objects.get_or_create(
                nombre="clientes.baja_cliente",
                defaults={"descripcion": "Permite dar de baja un cliente."},
            )
            ver_ventas, _ = PermisoViejo.objects.get_or_create(
                nombre="ventas.ver_ventas", defaults={"descripcion": "Permite ver las ventas."}
            )
            for pk, nombre in ((1, "Gerente"), (2, "Empleado")):
                rol, _ = RolViejo.objects.get_or_create(
                    pk=pk, defaults={"nombre_rol": nombre, "descripcion": nombre}
                )
                rol.permisos.add(baja_cliente)
            cajero = RolViejo.objects.create(nombre_rol="Cajero", descripcion="Cajero.")
            cajero.permisos.set([baja_cliente, ver_ventas])
            repositor = RolViejo.objects.create(nombre_rol="Repositor", descripcion="Repositor.")
            repositor.permisos.set([ver_ventas])

            # Paso 1: aplicar la migración.
            MigrationExecutor(connection).migrate(despues)

            nuevo = Permiso.objects.get(nombre="clientes.reactivar_cliente")
            assert nuevo.descripcion == "Permite reactivar un cliente dado de baja."
            assert set(nuevo.roles.values_list("nombre_rol", flat=True)) == {
                "Gerente",
                "Empleado",
                "Cajero",
            }

            # Paso 2: deshacerla.
            MigrationExecutor(connection).migrate(antes)
            assert not PermisoViejo.objects.filter(nombre="clientes.reactivar_cliente").exists()
            assert set(
                PermisoViejo.objects.get(nombre="clientes.baja_cliente").roles.values_list(
                    "nombre_rol", flat=True
                )
            ) >= {"Gerente", "Empleado", "Cajero"}
            assert list(
                RolViejo.objects.get(nombre_rol="Repositor").permisos.values_list(
                    "nombre", flat=True
                )
            ) == ["ventas.ver_ventas"]
        finally:
            MigrationExecutor(connection).migrate(despues)


# ############################################################################
# 10. EL PERMISO DE VER LOS PROVEEDORES — D-806
# ############################################################################


@pytest.mark.django_db(transaction=True)
class TestMigracionDelPermisoDeVerProveedores:
    def test_el_permiso_nuevo_lo_tienen_el_gerente_y_el_empleado(self):
        """[CP-1456]"""
        from django.db.migrations.executor import MigrationExecutor

        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        antes = [("roles", "0004_permiso_de_reactivar_clientes")]
        try:
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            # Los roles como estaban. Las pruebas con transacciones reales vacían la
            # base al terminar: si los roles iniciales no están, se cargan acá.
            viejos = ejecutor.loader.project_state(antes).apps
            PermisoViejo = viejos.get_model("roles", "Permiso")
            RolViejo = viejos.get_model("roles", "Rol")
            assert not PermisoViejo.objects.filter(nombre="proveedores.ver_proveedores").exists()
            for pk, nombre in ((1, "Gerente"), (2, "Empleado")):
                RolViejo.objects.get_or_create(
                    pk=pk, defaults={"nombre_rol": nombre, "descripcion": nombre}
                )
            RolViejo.objects.create(nombre_rol="Cajero", descripcion="Cajero.")

            # Paso 1: aplicar la migración.
            MigrationExecutor(connection).migrate(despues)

            nuevo = Permiso.objects.get(nombre="proveedores.ver_proveedores")
            assert nuevo.descripcion == PERMISOS_DEL_SISTEMA["proveedores.ver_proveedores"]
            assert set(nuevo.roles.values_list("nombre_rol", flat=True)) == {
                "Gerente",
                "Empleado",
            }

            # Paso 2: deshacerla.
            MigrationExecutor(connection).migrate(antes)
            assert not PermisoViejo.objects.filter(nombre="proveedores.ver_proveedores").exists()
        finally:
            MigrationExecutor(connection).migrate(despues)


# ############################################################################
# 11. LOS PERMISOS DE LAS OPERACIONES DE PROVEEDORES — D-817
# ############################################################################


@pytest.mark.django_db(transaction=True)
class TestMigracionDeLosPermisosDeProveedores:
    def test_los_permisos_nuevos_los_tiene_solo_el_gerente(self):
        """[CP-1484]"""
        from django.db.migrations.executor import MigrationExecutor

        nuevos = [
            "proveedores.alta_proveedor",
            "proveedores.modificar_proveedor",
            "proveedores.baja_proveedor",
        ]
        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        antes = [("roles", "0005_permiso_de_ver_proveedores")]
        try:
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            # Los roles como estaban. Las pruebas con transacciones reales vacían la
            # base al terminar: si los roles iniciales no están, se cargan acá.
            viejos = ejecutor.loader.project_state(antes).apps
            PermisoViejo = viejos.get_model("roles", "Permiso")
            RolViejo = viejos.get_model("roles", "Rol")
            assert not PermisoViejo.objects.filter(nombre__in=nuevos).exists()
            for pk, nombre in ((1, "Gerente"), (2, "Empleado")):
                RolViejo.objects.get_or_create(
                    pk=pk, defaults={"nombre_rol": nombre, "descripcion": nombre}
                )
            RolViejo.objects.create(nombre_rol="Cajero", descripcion="Cajero.")

            # Paso 1: aplicar la migración.
            MigrationExecutor(connection).migrate(despues)

            for nombre in nuevos:
                permiso = Permiso.objects.get(nombre=nombre)
                assert permiso.descripcion == PERMISOS_DEL_SISTEMA[nombre], nombre
                assert list(permiso.roles.values_list("nombre_rol", flat=True)) == [
                    "Gerente"
                ], nombre

            # Paso 2: deshacerla.
            MigrationExecutor(connection).migrate(antes)
            assert not PermisoViejo.objects.filter(nombre__in=nuevos).exists()
        finally:
            MigrationExecutor(connection).migrate(despues)


# ############################################################################
# 12. LA DESCRIPCIÓN DEL PERMISO DE VER LOS PROVEEDORES — D-870
# ############################################################################

DESCRIPCION_ANTERIOR = (
    "Permite ingresar a la lista de proveedores, ver los proveedores y su información, "
    "realizar búsquedas mediante texto, ver y descargar el catálogo de precios de un "
    "proveedor, ver sus pedidos y consultas pendientes, y acceder a la pestaña de consultas "
    "de disponibilidad."
)


@pytest.mark.django_db(transaction=True)
class TestMigracionDeLaDescripcionDeVerProveedores:
    def test_la_descripcion_incluye_el_grafico_de_precios(self):
        """[CP-1553]"""
        from django.db.migrations.executor import MigrationExecutor

        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        antes = [("roles", "0006_permisos_de_proveedores")]
        try:
            # Paso 1: antes de la migración, la descripción anterior.
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            PermisoViejo = ejecutor.loader.project_state(antes).apps.get_model("roles", "Permiso")
            # Las pruebas con transacciones reales vacían la base al terminar: si el
            # permiso no está, se carga como lo dejó la migración 0005.
            viejo, _ = PermisoViejo.objects.get_or_create(
                nombre="proveedores.ver_proveedores",
                defaults={"descripcion": DESCRIPCION_ANTERIOR},
            )
            assert viejo.descripcion == DESCRIPCION_ANTERIOR

            # Paso 2: aplicarla.
            MigrationExecutor(connection).migrate(despues)
            nuevo = Permiso.objects.get(nombre="proveedores.ver_proveedores")
            assert nuevo.descripcion == PERMISOS_DEL_SISTEMA["proveedores.ver_proveedores"]

            # Paso 3: deshacerla.
            MigrationExecutor(connection).migrate(antes)
            viejo.refresh_from_db()
            assert viejo.descripcion == DESCRIPCION_ANTERIOR
        finally:
            MigrationExecutor(connection).migrate(despues)


# ############################################################################
# 13. EL PERMISO DE REALIZAR CONSULTAS DE DISPONIBILIDAD — D-888
# ############################################################################


@pytest.mark.django_db(transaction=True)
class TestMigracionDelPermisoDeRealizarConsultas:
    def test_el_permiso_nuevo_lo_tiene_solo_el_gerente(self):
        """[CP-1621]"""
        from django.db.migrations.executor import MigrationExecutor

        nombre = "proveedores.realizar_consulta"
        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        antes = [("roles", "0007_descripcion_de_ver_proveedores")]
        try:
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            # Los roles como estaban. Las pruebas con transacciones reales vacían la
            # base al terminar: si los roles iniciales no están, se cargan acá.
            viejos = ejecutor.loader.project_state(antes).apps
            PermisoViejo = viejos.get_model("roles", "Permiso")
            RolViejo = viejos.get_model("roles", "Rol")
            assert not PermisoViejo.objects.filter(nombre=nombre).exists()
            for pk, rol in ((1, "Gerente"), (2, "Empleado")):
                RolViejo.objects.get_or_create(
                    pk=pk, defaults={"nombre_rol": rol, "descripcion": rol}
                )
            RolViejo.objects.create(nombre_rol="Cajero", descripcion="Cajero.")

            # Paso 1: aplicar la migración.
            MigrationExecutor(connection).migrate(despues)

            permiso = Permiso.objects.get(nombre=nombre)
            assert permiso.descripcion == PERMISOS_DEL_SISTEMA[nombre]
            assert list(permiso.roles.values_list("nombre_rol", flat=True)) == ["Gerente"]

            # Paso 2: deshacerla.
            MigrationExecutor(connection).migrate(antes)
            assert not PermisoViejo.objects.filter(nombre=nombre).exists()
        finally:
            MigrationExecutor(connection).migrate(despues)


# ############################################################################
# 15. LOS PERMISOS DE PEDIDOS — D-1004
# ############################################################################


@pytest.mark.django_db(transaction=True)
class TestMigracionDeLosPermisosDePedidos:
    def test_los_permisos_nuevos_los_tienen_el_gerente_y_el_empleado(self):
        """[CP-1868]"""
        from django.db.migrations.executor import MigrationExecutor

        nombres = ["pedidos.ver_pedidos", "pedidos.realizar_pedido", "pedidos.confirmar_pedido"]
        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        antes = [("roles", "0008_permiso_de_realizar_consultas")]
        try:
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            # Los roles como estaban. Las pruebas con transacciones reales vacían la
            # base al terminar: si los roles iniciales no están, se cargan acá.
            viejos = ejecutor.loader.project_state(antes).apps
            PermisoViejo = viejos.get_model("roles", "Permiso")
            RolViejo = viejos.get_model("roles", "Rol")
            assert not PermisoViejo.objects.filter(nombre__in=nombres).exists()
            for pk, rol in ((1, "Gerente"), (2, "Empleado")):
                RolViejo.objects.get_or_create(
                    pk=pk, defaults={"nombre_rol": rol, "descripcion": rol}
                )
            RolViejo.objects.create(nombre_rol="Cajero", descripcion="Cajero.")

            # Paso 1: aplicar la migración.
            MigrationExecutor(connection).migrate(despues)

            for nombre in nombres:
                permiso = Permiso.objects.get(nombre=nombre)
                assert permiso.descripcion == PERMISOS_DEL_SISTEMA[nombre]
                assert sorted(permiso.roles.values_list("nombre_rol", flat=True)) == [
                    "Empleado",
                    "Gerente",
                ]

            # Paso 2: deshacerla.
            MigrationExecutor(connection).migrate(antes)
            assert not PermisoViejo.objects.filter(nombre__in=nombres).exists()
        finally:
            MigrationExecutor(connection).migrate(despues)
