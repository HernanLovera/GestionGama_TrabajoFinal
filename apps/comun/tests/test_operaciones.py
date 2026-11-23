"""
Pruebas del anuncio de operaciones del sistema — Gestión Gama.

Construidas a partir de RNF-10 (notificar al usuario si su operación se realizó o
no con éxito) y de la decisión del autor D-79. El módulo de
notificaciones todavía no existe: en su lugar, cada prueba anota un oyente propio
en la señal.

Desde el paso 2a de auditoría (D-1144), ejecutar_operacion también guarda el
log de la operación en la base, en la misma transacción: las pruebas usan la
base y, donde la operación se realiza, un usuario real.
"""

import logging
from unittest.mock import Mock

import pytest
from django.core.exceptions import ValidationError

from apps.comun.operaciones import ejecutar_operacion, operacion_realizada
from apps.usuarios.tests.ayudantes import crear_usuario

pytestmark = pytest.mark.django_db


@pytest.fixture
def anuncios():
    """Oyente de prueba: guarda los datos de cada anuncio recibido."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def oyente_que_falla():
    """Simula un módulo de notificaciones que falla al recibir el anuncio."""

    def oyente(sender, **datos):
        raise RuntimeError("falla del módulo de notificaciones")

    operacion_realizada.connect(oyente)
    yield
    operacion_realizada.disconnect(oyente)


class TestEjecutarOperacion:
    def test_exito_devuelve_el_resultado_y_lo_anuncia(self, anuncios):
        """[CP-128]"""
        usuario = crear_usuario()

        resultado = ejecutar_operacion(
            usuario, "Alta de marca", "Bosch", lambda nombre: f"marca {nombre}", nombre="Bosch"
        )

        assert resultado == "marca Bosch"
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de marca",
                "detalle": "Bosch",
                "exito": True,
                "error": None,
            }
        ]

    def test_datos_invalidos_no_se_anuncian(self, anuncios):
        """[CP-129]"""
        rechazo = ValidationError({"nombre": "Ya existe una marca con ese nombre."})

        with pytest.raises(ValidationError) as excinfo:
            ejecutar_operacion(Mock(), "Alta de marca", "Bosch", Mock(side_effect=rechazo))

        assert excinfo.value is rechazo
        assert anuncios == []

    def test_falla_inesperada_se_anuncia_y_se_registra(self, anuncios, caplog):
        """[CP-130]"""
        usuario = Mock(name="usuario")
        falla = RuntimeError("se perdió la conexión con la base de datos")

        with caplog.at_level(logging.ERROR), pytest.raises(RuntimeError) as excinfo:
            ejecutar_operacion(usuario, "Alta de marca", "Bosch", Mock(side_effect=falla))

        assert excinfo.value is falla
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Alta de marca",
                "detalle": "Bosch",
                "exito": False,
                "error": "se perdió la conexión con la base de datos",
            }
        ]
        assert "Alta de marca" in caplog.text

    def test_si_el_oyente_falla_la_operacion_no_se_afecta(self, oyente_que_falla):
        """[CP-131]"""
        assert ejecutar_operacion(crear_usuario(), "Alta de marca", "Bosch", lambda: "ok") == "ok"

        falla = ValueError("falla de la operación")
        with pytest.raises(ValueError) as excinfo:
            ejecutar_operacion(Mock(), "Alta de marca", "Bosch", Mock(side_effect=falla))
        assert excinfo.value is falla  # llega la falla de la operación, no la del oyente
