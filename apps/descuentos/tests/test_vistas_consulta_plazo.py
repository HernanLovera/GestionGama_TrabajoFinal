"""
Pruebas de la consulta de un descuento por plazo (CU-96): la ventana con sus
productos — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página).

Fuentes: CU-96, su DSS, el contrato CO-109, su DSD, RNF-04 y las decisiones del
autor D-166, D-169, D-182, D-184 y D-211 a D-215.

La URL se llama ver_productos_plazo (D-215).

Los avisos se reconocen por una frase clave (D-83): "no tiene acceso" (falta el
permiso de ver los descuentos) y "no existe" (el descuento no existe, está dado de
baja o no es por plazo).
"""

import re
from unittest.mock import patch

import pytest
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import Descuento
from apps.inventario.models import ProductoEmpaquetado
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import PERMISOS_PROVISORIOS

URL = "descuentos:ver_productos_plazo"
URL_DESCUENTOS = "descuentos:descuentos"


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def consultar(cliente, pk):
    """Presiona "Ver (N)" en la fila del descuento (pedido de HTMX)."""
    return cliente.get(reverse(URL, args=[pk]), HTTP_HX_REQUEST="true")


def fila(contenido, codigo):
    """La fila de la tabla que corresponde al producto con ese código (en minúsculas)."""
    for tr in re.findall(r"<tr[^>]*>.*?</tr>", contenido, re.S):
        if f">{codigo}<" in tr.replace(" ", "").replace("\n", ""):
            return tr
    return None


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene el permiso de ver los descuentos."""
    return Usuario.objects.create(email="empleado@gama.com", rol="empleado", is_active=True)


@pytest.fixture
def cliente(client, usuario):
    """Cliente con una sesión iniciada por un empleado (precondición de CU-96)."""
    client.force_login(usuario)
    return client


@pytest.fixture
def con_un_producto_dado_de_baja(desc_plazo, otro_paquete):
    """ "Verano" sobre TOR001 y TOR002; TOR002 está dado de baja (D-169)."""
    desc_plazo.productos.add(otro_paquete)
    ProductoEmpaquetado.objects.filter(pk=otro_paquete.pk).update(baja=True)
    return desc_plazo


# ############################################################################
# 13. CONSULTA DE DESCUENTO POR PLAZO — CU-96, CO-109, D-169, D-211 a D-215
# ############################################################################


class TestConsultaPlazo:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, desc_plazo):
        """[CP-416]"""
        respuesta = client.get(reverse(URL, args=[desc_plazo.pk]))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso_de_ver_los_descuentos(self, cliente, desc_plazo):
        """[CP-417]"""
        with patch.dict(PERMISOS_PROVISORIOS, {"descuentos.ver_descuentos": set()}):
            contenido = pagina(consultar(cliente, desc_plazo.pk))

        assert "no tiene acceso" in contenido
        assert "tor001" not in contenido

    def test_ver_cuenta_todos_los_productos(self, cliente, con_un_producto_dado_de_baja):
        """[CP-418]"""
        contenido = pagina(cliente.get(reverse(URL_DESCUENTOS), {"pestana": "plazo"}))

        assert reverse(URL, args=[con_un_producto_dado_de_baja.pk]) in contenido
        assert "ver (2)" in re.sub(r"\s+", " ", contenido)  # también el dado de baja

    def test_muestra_el_descuento_y_sus_productos(self, cliente, desc_plazo, otro_paquete):
        """[CP-419]"""
        desc_plazo.productos.add(otro_paquete)

        contenido = pagina(consultar(cliente, desc_plazo.pk))

        for dato in ("verano", "20%", "01/01", "31/03"):
            assert dato in contenido, dato
        for codigo, nombre in (
            ("tor001", "caja de tornillos 6x40"),
            ("tor002", "caja de tornillos 8x60"),
        ):
            datos = fila(contenido, codigo)
            assert datos is not None, codigo
            assert nombre in datos
            assert "$ 2.240,00" in datos  # precio de venta
            assert "$ 1.792,00" in datos  # con el 20 % de este descuento
        # Ordenados por nombre.
        assert contenido.index("caja de tornillos 6x40") < contenido.index("caja de tornillos 8x60")

    def test_un_producto_dado_de_baja_aparece_tachado(self, cliente, con_un_producto_dado_de_baja):
        """[CP-420]"""
        contenido = pagina(consultar(cliente, con_un_producto_dado_de_baja.pk))

        dado_de_baja, activo = fila(contenido, "tor002"), fila(contenido, "tor001")
        assert "tachado" in dado_de_baja and "dado de baja" in dado_de_baja
        assert "$ 2.240,00" in dado_de_baja  # la fila entera, con sus precios
        assert "tachado" not in activo and "dado de baja" not in activo

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja", "por_expiracion"])
    def test_descuento_que_no_se_puede_consultar(self, cliente, desc_plazo, desc_expiracion, caso):
        """[CP-421]"""
        if caso == "dado_de_baja":
            Descuento.objects.filter(pk=desc_plazo.pk).update(baja=True)
            pk = desc_plazo.pk
        elif caso == "por_expiracion":
            pk = desc_expiracion.pk
        else:
            pk = 999999

        contenido = pagina(consultar(cliente, pk))

        assert "no existe" in contenido
        assert "tor001" not in contenido and "lat004" not in contenido

    def test_la_consulta_no_se_anuncia(self, cliente, desc_plazo):
        """[CP-422]"""
        recibidos = []

        def oyente(sender, signal, **datos):
            recibidos.append(datos)

        operacion_realizada.connect(oyente)
        try:
            consultar(cliente, desc_plazo.pk)
        finally:
            operacion_realizada.disconnect(oyente)

        assert recibidos == []
