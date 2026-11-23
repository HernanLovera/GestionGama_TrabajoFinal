"""
Pruebas de los logs de auditoría de roles (paso 2d de auditoría) — Gestión Gama.

Cada operación de roles se hace por su pantalla, como en las pruebas de cada
pantalla, y se verifica su log: el tipo, la operación, el módulo, el usuario y
las instancias anterior y posterior. Usan las mismas ayudas que las pruebas de
cada pantalla. El reloj, fijo.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1159 a D-1166
(docs/Auditoria/pruebas/PRUEBAS_auditoria_usuarios_roles.md), con D-1136 a
D-1158.
"""

import pytest
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.roles.models import Permiso, Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from . import test_alta_rol as alta
from . import test_baja_rol as baja
from . import test_modificar_rol as modificar

pytestmark = pytest.mark.django_db

AHORA = "2026-11-22 10:00:00-03:00"
DE_CAJERO = ["ventas.registrar_venta", "ventas.ver_ventas"]


# ---------------------------------------------------------------------------- ayudas


def el_log(operacion):
    """El único log de la operación."""
    [log] = LogAuditoria.objects.filter(operacion=operacion)
    return log


def de_la_gerente(log, gerente, tipo):
    return (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
        tipo,
        "Roles",
        gerente,
        "Gabriela Gómez",
    )


def permisos(*nombres):
    return list(Permiso.objects.filter(nombre__in=nombres))


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def reloj():
    with freeze_time(AHORA) as congelado:
        yield congelado


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def navegador(client, gerente, reloj):
    """El navegador con la sesión de la gerente, iniciada a la hora del reloj."""
    client.force_login(gerente)
    return client


@pytest.fixture
def cajero(db):
    """El rol activo Cajero, con los permisos de ver y registrar ventas."""
    return Rol.crear("Cajero", "Registra y cobra ventas.", permisos(*DE_CAJERO))


# ############################################################################
# 3. LOS ROLES — D-1159, D-1163
# ############################################################################


class TestLosRoles:
    def test_el_alta_de_un_rol(self, navegador, gerente):
        """[CP-2111]"""
        valores = alta.datos("Cajero", "Registra y cobra ventas.", permisos(*DE_CAJERO))
        alta.enviar(navegador, alta.URL_APLICAR, alta.copia(alta.aceptar(navegador, valores)))

        log = el_log("Alta de rol")
        assert de_la_gerente(log, gerente, "Alta")
        assert log.instancia_anterior is None
        rol = log.instancia_posterior["rol"]
        assert (rol["nombre_rol"], rol["descripcion"], rol["baja"]) == (
            "Cajero",
            "Registra y cobra ventas.",
            False,
        )
        assert rol["permisos"] == DE_CAJERO

    def test_la_modificacion_de_un_rol(self, navegador, gerente, cajero):
        """[CP-2112]"""
        valores = modificar.datos(
            "Cajero", "Registra y cobra ventas.", permisos(*DE_CAJERO, "ventas.anular_venta")
        )
        modificar.enviar(
            navegador,
            modificar.URL_APLICAR,
            cajero.pk,
            modificar.copia(modificar.aceptar(navegador, cajero.pk, valores)),
        )

        log = el_log("Modificación de rol")
        assert de_la_gerente(log, gerente, "Modificación")
        assert log.instancia_anterior["rol"]["permisos"] == DE_CAJERO
        assert log.instancia_posterior["rol"]["permisos"] == [
            "ventas.anular_venta",
            "ventas.registrar_venta",
            "ventas.ver_ventas",
        ]

    def test_la_baja_de_un_rol(self, navegador, gerente, cajero):
        """[CP-2113]"""
        empleado = Rol.objects.get(pk=2)
        crear_usuario(
            roles=[empleado, cajero],
            nombre_usuario="Martín",
            apellido_usuario="Sosa",
            correo_usuario="martin@gama.com",
        )
        crear_usuario(
            roles=[empleado, cajero],
            nombre_usuario="Ana",
            apellido_usuario="Ruiz",
            correo_usuario="ana@gama.com",
        )
        crear_usuario(
            roles=[empleado],
            nombre_usuario="Pablo",
            apellido_usuario="Díaz",
            correo_usuario="pablo@gama.com",
        )

        baja.aceptar(navegador, cajero.pk)

        log = el_log("Baja de rol")
        assert de_la_gerente(log, gerente, "Baja")
        antes, despues = log.instancia_anterior, log.instancia_posterior
        assert (antes["rol"]["baja"], despues["rol"]["baja"]) == (False, True)
        assert set(antes) == set(despues) == {"rol", "usuario", "usuario 2"}
        afectados = sorted(
            (antes[parte]["nombre_usuario"], antes[parte]["apellido_usuario"], parte)
            for parte in ("usuario", "usuario 2")
        )
        assert [(nombre, apellido) for nombre, apellido, _ in afectados] == [
            ("Ana", "Ruiz"),
            ("Martín", "Sosa"),
        ]
        for _, _, parte in afectados:
            assert antes[parte]["roles"] == ["Cajero", "Empleado"]
            assert despues[parte]["roles"] == ["Empleado"]
            assert set(despues[parte]) == {
                "nombre_usuario",
                "apellido_usuario",
                "correo_usuario",
                "roles",
            }
