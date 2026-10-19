"""
Pruebas del punto de contacto de permisos (DEP-08) — Gestión Gama.

RF-20 y RF-21: el acceso se limita por roles con permisos; inicialmente solo
existen los roles de gerente y de empleado. Mientras no exista el módulo de roles
(CU-70 a CU-75), tiene_permiso() responde de forma provisoria según los actores
de cada CU (D-80). Un permiso por operación del sistema.
"""

import pytest
from django.contrib.auth.models import AnonymousUser

from apps.usuarios.models import Usuario
from apps.usuarios.servicios import tiene_permiso

CLASIFICACIONES = ("categoria", "marca", "modelo", "tamano")
PERMISOS_CLASIFICACIONES = [
    f"inventario.{operacion}_{clasificacion}"
    for clasificacion in CLASIFICACIONES
    for operacion in ("alta", "baja")
]


class TestTienePermiso:
    @pytest.mark.parametrize("permiso", PERMISOS_CLASIFICACIONES)
    @pytest.mark.parametrize("rol", ["gerente", "empleado"])
    def test_gerente_y_empleado_gestionan_clasificaciones(self, rol, permiso):
        """[CP-132]"""
        usuario = Usuario(email=f"{rol}@gama.com", rol=rol)

        assert tiene_permiso(usuario, permiso) is True

    @pytest.mark.parametrize("caso", ["rol_sin_el_permiso", "permiso_inexistente", "sin_sesion"])
    def test_sin_permiso(self, caso):
        """[CP-133]"""
        usuario, permiso = {
            # Un rol futuro al que no se le asignó el permiso (RF-21).
            "rol_sin_el_permiso": (
                Usuario(email="c@gama.com", rol="cajero"),
                "inventario.alta_marca",
            ),
            "permiso_inexistente": (
                Usuario(email="g@gama.com", rol="gerente"),
                "inventario.inexistente",
            ),
            "sin_sesion": (AnonymousUser(), "inventario.alta_marca"),
        }[caso]

        assert tiene_permiso(usuario, permiso) is False

    @pytest.mark.parametrize(
        "rol, tiene", [("gerente", True), ("empleado", True), ("cajero", False)]
    )
    def test_permiso_de_ver_el_inventario(self, rol, tiene):
        """[CP-153]"""
        usuario = Usuario(email=f"{rol}@gama.com", rol=rol)

        assert tiene_permiso(usuario, "inventario.ver_inventario") is tiene

    @pytest.mark.parametrize(
        "rol, tiene", [("gerente", True), ("empleado", True), ("cajero", False)]
    )
    def test_permiso_de_alta_de_producto(self, rol, tiene):
        """[CP-182]"""
        usuario = Usuario(email=f"{rol}@gama.com", rol=rol)

        assert tiene_permiso(usuario, "inventario.alta_producto") is tiene

    @pytest.mark.parametrize(
        "rol, tiene", [("gerente", True), ("empleado", True), ("cajero", False)]
    )
    def test_permiso_de_modificar_producto(self, rol, tiene):
        """[CP-199]"""
        usuario = Usuario(email=f"{rol}@gama.com", rol=rol)

        assert tiene_permiso(usuario, "inventario.modificar_producto") is tiene

    @pytest.mark.parametrize(
        "rol, tiene", [("gerente", True), ("empleado", False), ("cajero", False)]
    )
    def test_permiso_de_modificar_la_formula(self, rol, tiene):
        """[CP-234]"""
        usuario = Usuario(email=f"{rol}@gama.com", rol=rol)

        assert tiene_permiso(usuario, "inventario.modificar_formula") is tiene

    @pytest.mark.parametrize(
        "rol, tiene", [("gerente", True), ("empleado", True), ("cajero", False)]
    )
    def test_permiso_de_fraccionar_producto(self, rol, tiene):
        """[CP-249]"""
        usuario = Usuario(email=f"{rol}@gama.com", rol=rol)

        assert tiene_permiso(usuario, "inventario.fraccionar_producto") is tiene

    @pytest.mark.parametrize(
        "rol, tiene", [("gerente", True), ("empleado", True), ("cajero", False)]
    )
    def test_permiso_de_baja_de_producto(self, rol, tiene):
        """[CP-270]"""
        usuario = Usuario(email=f"{rol}@gama.com", rol=rol)

        assert tiene_permiso(usuario, "inventario.baja_producto") is tiene
