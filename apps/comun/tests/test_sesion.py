"""
Pruebas de la sesión del usuario: cuánto dura y qué pasa si un pedido de HTMX
llega sin sesión — Gestión Gama.

Pruebas de integración: usan las pantallas con el cliente de pruebas de Django,
como lo haría el navegador, y verifican lo que recibe el usuario.

Fuentes: las decisiones del autor D-245 a D-247 (docs/general/pruebas/
PRUEBAS_general.md).

Del código existente se toman solo los nombres de las URL de algunas pantallas,
que sirven de ejemplo de una pantalla protegida (la del inventario, y la ventana
del alta manual del descuento por expiración y su "Confirmar") y la del inicio de
sesión.

Los mensajes se reconocen por una frase clave (D-83):
  "su sesión venció"   el aviso de la pantalla de inicio de sesión (D-246)
"""

import pytest
from django.urls import reverse

from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

URL_LOGIN = "usuarios:login"
URL_PANTALLA = "inventario:inventario"  # una pantalla que exige la sesión
URL_VENTANA = "descuentos:agregar_expiracion"  # una ventana que se pide con HTMX
URL_BOTON = "descuentos:aplicar_expiracion"  # un botón de una ventana (POST de HTMX)

DOS_HORAS = 2 * 60 * 60


@pytest.fixture
def usuario(db):
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    client.force_login(usuario)
    return client


class TestDuracionDeLaSesion:
    def test_la_sesion_dura_dos_horas_sin_actividad(self, cliente):
        """[CP-467]"""
        primera = cliente.get(reverse(URL_PANTALLA))
        segunda = cliente.get(reverse(URL_PANTALLA))

        # Cada pedido renueva el plazo: la cookie de la sesión vuelve a durar dos
        # horas, aunque la sesión no haya cambiado.
        for respuesta in (primera, segunda):
            cookie = respuesta.cookies["sessionid"]
            assert int(cookie["max-age"]) == DOS_HORAS
        # Cerrar el navegador no la cierra: la cookie tiene vencimiento propio.
        assert cliente.session.get_expire_at_browser_close() is False
        assert cliente.session.get_expiry_age() == DOS_HORAS


class TestPedidoSinSesion:
    @pytest.mark.parametrize("url, metodo", [(URL_VENTANA, "get"), (URL_BOTON, "post")])
    def test_un_pedido_de_htmx_lleva_la_pagina_al_inicio_de_sesion(self, client, db, url, metodo):
        """[CP-468]"""
        respuesta = getattr(client, metodo)(
            reverse(url),
            HTTP_HX_REQUEST="true",
            HTTP_HX_CURRENT_URL="http://testserver/descuentos/?pestana=expiracion",
        )

        # HTMX lleva la página entera al inicio de sesión, con el aviso, en lugar
        # de mostrar esa página dentro de la ventana.
        destino = reverse(URL_LOGIN) + "?sesion_vencida=1"
        assert respuesta.headers.get("HX-Redirect") == destino
        assert "login-form" not in respuesta.content.decode()

    def test_un_pedido_normal_sigue_redirigiendo(self, client, db):
        """[CP-469]"""
        respuesta = client.get(reverse(URL_PANTALLA))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse(URL_LOGIN))
        assert "HX-Redirect" not in respuesta.headers

    def test_con_sesion_los_pedidos_de_htmx_no_cambian(self, cliente):
        """[CP-469]"""
        respuesta = cliente.get(reverse(URL_VENTANA), HTTP_HX_REQUEST="true")

        assert respuesta.status_code == 200
        assert "HX-Redirect" not in respuesta.headers


class TestAvisoDeSesionVencida:
    def test_el_inicio_de_sesion_avisa_que_la_sesion_vencio(self, client, db):
        """[CP-470]"""
        contenido = client.get(reverse(URL_LOGIN), {"sesion_vencida": "1"}).content.decode().lower()

        assert "su sesión venció. inicie sesión nuevamente." in contenido

    def test_sin_la_marca_no_hay_aviso(self, client, db):
        """[CP-470]"""
        contenido = client.get(reverse(URL_LOGIN)).content.decode().lower()

        assert "su sesión venció" not in contenido

    def test_despues_de_iniciar_sesion_va_al_inventario(self, client, usuario):
        """[CP-471]"""
        usuario.set_password("Clave-segura-1")
        usuario.save()

        respuesta = client.post(
            reverse(URL_LOGIN) + "?sesion_vencida=1",
            {"correo": "empleado@gama.com", "contrasena": "Clave-segura-1"},
        )

        assert respuesta.status_code == 302
        assert respuesta.url == reverse(URL_PANTALLA)
