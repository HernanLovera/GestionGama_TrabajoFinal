"""
Pruebas del comando que carga los clientes de ejemplo — Gestión Gama.

Prueba de integración: ejecuta el comando sobre la base de prueba y verifica
los clientes cargados.

Fuente: la decisión del autor D-1090 (docs/general/pruebas/PRUEBAS_datos_de_ventas.md).
"""

from io import StringIO

import pytest
from django.core import mail
from django.core.management import call_command

from apps.clientes.models import Cliente


def datos(cliente):
    return (
        cliente.nombre_cliente,
        cliente.apellido_cliente,
        cliente.dni_cliente,
        cliente.correo_cliente,
        cliente.telefono_cliente,
        cliente.baja,
    )


@pytest.mark.django_db
class TestPoblarClientes:
    def test_cargar_los_clientes_de_ejemplo(self):
        """[CP-2003]"""
        call_command("poblar_clientes", stdout=StringIO())

        assert [datos(c) for c in Cliente.objects.order_by("dni_cliente")] == [
            (
                "Maria Graciela",
                "Fernandez",
                "41137975",
                "emailplaceholder@gmail.com",
                "3764111222",
                False,
            ),
            (
                "Ricardo Hernan",
                "Lovera",
                "42365000",
                "pruebasgama64@gmail.com",
                "3764333444",
                False,
            ),
        ]
        assert mail.outbox == []

        call_command("poblar_clientes", stdout=StringIO())
        assert Cliente.objects.count() == 2
