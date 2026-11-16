"""
Pruebas de los puntos de contacto del módulo de Usuarios — Gestión Gama.

RF-20 y RF-21: el acceso se limita por roles con permisos. `tiene_permiso` y
`es_gerente` leen los roles reales del usuario (D-574, D-575); `revocar_rol` le
quita un rol a todos los usuarios que lo tienen (D-569).

Los casos de inventario que consultan los permisos de cada rol (CP-132, CP-133,
CP-153, CP-182, CP-199, CP-234, CP-249 y CP-270) siguen valiendo como están
escritos: un "gerente" es el usuario con el rol de gerente; un "empleado", un
usuario activo con el rol Empleado; el "cajero", un usuario activo con un rol
real, Cajero, sin esos permisos (D-578).
"""

import pytest
from django.contrib.auth.models import AnonymousUser

from apps.roles.models import Permiso
from apps.usuarios.servicios import es_gerente, revocar_rol, tiene_permiso

from .ayudantes import crear_usuario
from .conftest import rol_nuevo

CLASIFICACIONES = ("categoria", "marca", "modelo", "tamano")
PERMISOS_CLASIFICACIONES = [
    f"inventario.{operacion}_{clasificacion}"
    for clasificacion in CLASIFICACIONES
    for operacion in ("alta", "baja")
]


@pytest.fixture
def usuarios(gerente_rol, empleado_rol, cajero_rol):
    """El gerente, un empleado y un cajero (rol Cajero: solo ver las ventas)."""
    return {
        "gerente": crear_usuario(roles=[gerente_rol]),
        "empleado": crear_usuario(roles=[empleado_rol]),
        "cajero": crear_usuario(roles=[cajero_rol]),
    }


# ############################################################################
# Permisos de inventario por rol — CP-132 a CP-270 (D-578)
# ############################################################################


@pytest.mark.django_db
class TestTienePermiso:
    @pytest.mark.parametrize("permiso", PERMISOS_CLASIFICACIONES)
    @pytest.mark.parametrize("rol", ["gerente", "empleado"])
    def test_gerente_y_empleado_gestionan_clasificaciones(self, usuarios, rol, permiso):
        """[CP-132]"""
        assert tiene_permiso(usuarios[rol], permiso) is True

    @pytest.mark.parametrize("caso", ["rol_sin_el_permiso", "permiso_inexistente", "sin_sesion"])
    def test_sin_permiso(self, usuarios, caso):
        """[CP-133]"""
        usuario, permiso = {
            "rol_sin_el_permiso": (usuarios["cajero"], "inventario.alta_marca"),
            "permiso_inexistente": (usuarios["gerente"], "inventario.inexistente"),
            "sin_sesion": (AnonymousUser(), "inventario.alta_marca"),
        }[caso]

        assert tiene_permiso(usuario, permiso) is False

    @pytest.mark.parametrize(
        "permiso, empleado",
        [
            ("inventario.ver_inventario", True),  # CP-153
            ("inventario.alta_producto", True),  # CP-182
            ("inventario.modificar_producto", True),  # CP-199
            ("inventario.modificar_formula", False),  # CP-234
            ("inventario.fraccionar_producto", True),  # CP-249
            ("inventario.baja_producto", True),  # CP-270
        ],
    )
    def test_permisos_de_inventario_por_rol(self, usuarios, permiso, empleado):
        """[CP-153] [CP-182] [CP-199] [CP-234] [CP-249] [CP-270]"""
        assert tiene_permiso(usuarios["gerente"], permiso) is True
        assert tiene_permiso(usuarios["empleado"], permiso) is empleado
        assert tiene_permiso(usuarios["cajero"], permiso) is False


# ############################################################################
# 8. PERMISOS DESDE LA BASE — RF-20, RF-21, D-574, D-575, D-580
# ############################################################################


@pytest.mark.django_db
class TestPermisosDesdeLaBase:
    def test_los_permisos_del_gerente_y_del_empleado(self, usuarios):
        """[CP-1126]"""
        nombres = list(Permiso.objects.values_list("nombre", flat=True))
        assert len(nombres) == 37

        assert all(tiene_permiso(usuarios["gerente"], nombre) for nombre in nombres)
        sin_permiso = [n for n in nombres if not tiene_permiso(usuarios["empleado"], n)]
        assert sorted(sin_permiso) == [
            "inventario.modificar_formula",
            "proveedores.alta_proveedor",
            "proveedores.baja_proveedor",
            "proveedores.modificar_proveedor",
            "proveedores.realizar_consulta",
        ]

    def test_sin_el_permiso(self, usuarios):
        """[CP-1127]"""
        sin_roles = crear_usuario()

        assert tiene_permiso(usuarios["cajero"], "inventario.alta_marca") is False
        assert tiene_permiso(sin_roles, "ventas.ver_ventas") is False
        assert tiene_permiso(usuarios["gerente"], "ventas.inexistente") is False
        assert tiene_permiso(AnonymousUser(), "ventas.ver_ventas") is False
        assert tiene_permiso(usuarios["cajero"], "ventas.ver_ventas") is True

    def test_solo_un_usuario_activo_tiene_permisos(self, empleado_rol):
        """[CP-1128]"""
        pendiente = crear_usuario(roles=[empleado_rol], estado="Pendiente")
        dado_de_baja = crear_usuario(roles=[empleado_rol], estado="Inactivo", baja=True)

        assert tiene_permiso(pendiente, "ventas.ver_ventas") is False
        assert tiene_permiso(dado_de_baja, "ventas.ver_ventas") is False

    def test_solo_cuentan_los_roles_activos(self, cajero_rol):
        """[CP-1129]"""
        usuario = crear_usuario(roles=[cajero_rol])
        type(cajero_rol).objects.filter(pk=cajero_rol.pk).update(baja=True)

        assert tiene_permiso(usuario, "ventas.ver_ventas") is False

    def test_varios_roles_suman_sus_permisos(self, cajero_rol):
        """[CP-1130]"""
        repositor = rol_nuevo("Repositor", "inventario.ver_inventario")
        usuario = crear_usuario(roles=[cajero_rol, repositor])

        assert tiene_permiso(usuario, "ventas.ver_ventas") is True
        assert tiene_permiso(usuario, "inventario.ver_inventario") is True
        assert tiene_permiso(usuario, "inventario.alta_producto") is False

    def test_los_cambios_se_aplican_en_el_momento(self, usuarios, cajero_rol):
        """[CP-1131]"""
        cajero = usuarios["cajero"]
        anulador = rol_nuevo("Anulador", "ventas.anular_venta")
        assert tiene_permiso(cajero, "ventas.anular_venta") is False

        cajero.modificar_roles([cajero_rol, anulador])
        assert tiene_permiso(cajero, "ventas.anular_venta") is True

        anulador.dar_baja()
        assert tiene_permiso(cajero, "ventas.anular_venta") is False

        cajero.modificar_roles([])
        assert tiene_permiso(cajero, "ventas.ver_ventas") is False

    def test_quien_es_el_gerente(self, usuarios):
        """[CP-1132]"""
        sin_roles = crear_usuario()

        assert es_gerente(usuarios["gerente"]) is True
        assert es_gerente(usuarios["empleado"]) is False
        assert es_gerente(sin_roles) is False
        assert es_gerente(AnonymousUser()) is False
        # Paso 3 (agregado por la mutación 1): con el rol de gerente, pero pendiente.
        pendiente = crear_usuario(roles=[usuarios["gerente"].roles.get()], estado="Pendiente")
        assert es_gerente(pendiente) is False


# ############################################################################
# 4. ROLES DEL USUARIO — revocar un rol a todos (CU-72 paso 4, CO-80, D-569)
# ############################################################################


@pytest.mark.django_db
def test_revocar_un_rol_a_todos_los_usuarios(empleado_rol, cajero_rol):
    """[CP-1111]"""
    perez = crear_usuario(roles=[empleado_rol, cajero_rol])
    ruiz = crear_usuario(roles=[cajero_rol])
    sosa = crear_usuario(roles=[empleado_rol])

    revocar_rol(cajero_rol)

    assert list(perez.roles.values_list("nombre_rol", flat=True)) == ["Empleado"]
    assert list(ruiz.roles.all()) == []
    assert list(sosa.roles.values_list("nombre_rol", flat=True)) == ["Empleado"]
