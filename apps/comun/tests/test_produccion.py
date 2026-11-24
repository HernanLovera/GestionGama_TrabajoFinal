"""
Pruebas de la configuración del servidor — Gestión Gama.

Pruebas de integración: piden las pantallas con el cliente de pruebas de Django,
como lo haría el navegador a través de Nginx, con los valores propios de la
configuración del servidor (config/settings/production.py), y verifican lo que
recibe el usuario.

Fuentes: las decisiones del autor D-760 a D-763 y D-765
(docs/general/pruebas/PRUEBAS_general.md y
docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), con D-588 y CU-48.

Los valores del servidor se toman del propio production.py: se lo carga con un
dominio de ejemplo en el entorno (HOSTS_EXTRA) y se aplican solo los ajustes que
ese archivo agrega o cambia respecto de base.py. La base de datos, la caché y el
resto siguen siendo los de las pruebas.

"Por Nginx" significa que el pedido llega como lo pasa Nginx: desde la dirección
127.0.0.1, con el nombre del dominio, con X-Forwarded-Proto: https (llegó
cifrado) y con X-Real-IP (la dirección real de quien se conecta).

Del código existente se toman solo los nombres de las URL del inicio de sesión,
de la pantalla del inventario y del ingreso y la vuelta de Google, los campos del
formulario del inicio de sesión (correo y contrasena), la señal de los anuncios y
el ayudante de los usuarios. Los nombres nuevos son los aprobados: HOSTS_EXTRA y
DETRAS_DE_PROXY.

Con DEBUG = True, Django muestra en la página de una dirección que no existe la
lista de direcciones del sistema ("Using the URLconf defined in ..."); con False,
solo "Not Found" (D-760).

Los mensajes se comparan completos (D-765):
  "Demasiados intentos fallidos. Intente nuevamente en 20 segundos."
"""

import importlib
import logging
import logging.config
import secrets
from io import StringIO
from urllib.parse import parse_qs, urlsplit

import pytest
from django.conf import settings as ajustes_del_sistema
from django.core.cache import cache
from django.core.management import call_command
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import CONTRASENA, crear_usuario

URL_LOGIN = "usuarios:login"
URL_INVENTARIO = "inventario:inventario"
URL_GOOGLE = "usuarios:iniciar_sesion_con_google"
URL_VUELTA_GOOGLE = "usuarios:vuelta_de_google"

DOMINIO = "gestiongama.ejemplo.com"
NGINX = "127.0.0.1"
DISPOSITIVO_A = "181.10.20.30"
DISPOSITIVO_B = "190.5.6.7"

BLOQUEO = "Demasiados intentos fallidos. Intente nuevamente en 20 segundos."
BLOQUEADO = "Inicio de sesión bloqueado"


# ---------------------------------------------------------------------------- ayudas


def pedir(client, url, *, dominio=DOMINIO, cifrado=True, direccion=DISPOSITIVO_A, **extra):
    """Pide una pantalla (GET) como la pasa Nginx."""
    return client.get(url, **encabezados(dominio, cifrado, direccion), **extra)


def entrar(client, correo, contrasena, *, direccion=DISPOSITIVO_A, **extra):
    """Envía el formulario del inicio de sesión como lo pasa Nginx."""
    return client.post(
        reverse(URL_LOGIN),
        {"correo": correo, "contrasena": contrasena, **extra.pop("datos", {})},
        **encabezados(DOMINIO, True, direccion),
        **extra,
    )


def encabezados(dominio, cifrado, direccion):
    """Lo que agrega Nginx al pasar el pedido a Django."""
    datos = {"HTTP_HOST": dominio, "REMOTE_ADDR": NGINX}
    if cifrado:
        datos["HTTP_X_FORWARDED_PROTO"] = "https"
    if direccion is not None:
        datos["HTTP_X_REAL_IP"] = direccion
    return datos


def fallar(client, veces, **datos):
    for _ in range(veces):
        entrar(client, "nadie@gama.com", "Mala#2026", **datos)


def con_sesion(client):
    return "_auth_user_id" in client.session


def texto(respuesta):
    return respuesta.content.decode()


def avisos(anuncios, operacion):
    return [anuncio["detalle"] for anuncio in anuncios if anuncio["operacion"] == operacion]


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def servidor(monkeypatch):
    """
    El módulo production.py cargado con el dominio de ejemplo. Se vuelve a cargar
    en cada prueba para que tome el HOSTS_EXTRA del entorno.
    """
    monkeypatch.setenv("HOSTS_EXTRA", DOMINIO)
    return importlib.reload(importlib.import_module("config.settings.production"))


@pytest.fixture
def produccion(servidor, settings):
    """
    Aplica los ajustes que production.py agrega o cambia respecto de base.py.
    DEBUG se aplica siempre: base.py también lo tiene en True, así que un
    production.py con DEBUG = True (o sin esa línea) no se notaría.
    """
    base = importlib.import_module("config.settings.base")
    for nombre, valor in vars(servidor).items():
        if nombre.isupper() and (not hasattr(base, nombre) or getattr(base, nombre) != valor):
            setattr(settings, nombre, valor)
    settings.DEBUG = servidor.DEBUG
    return settings


@pytest.fixture(autouse=True)
def cache_vacia():
    cache.clear()
    yield
    cache.clear()


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def juan(db):
    """El usuario activo Pérez, Juan, con el rol Empleado."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Juan",
        apellido_usuario="Pérez",
        correo_usuario="juan@gama.com",
    )


@pytest.fixture
def registro_original():
    """Restaura el registro de mensajes de las pruebas al terminar."""
    raiz = logging.getLogger()
    manejadores, nivel = list(raiz.handlers), raiz.level
    yield
    raiz.handlers[:] = manejadores
    raiz.setLevel(nivel)


# ############################################################################
# 4. CONFIGURACIÓN DEL SERVIDOR
# ############################################################################


@pytest.mark.django_db
class TestConfiguracionDelServidor:
    def test_solo_se_aceptan_los_dominios_del_sistema(self, client, produccion):
        """[CP-1377]"""
        assert pedir(client, reverse(URL_LOGIN)).status_code == 200

        for nombre in ("otro.com", "localhost", "20.1.2.3"):
            assert pedir(client, reverse(URL_LOGIN), dominio=nombre).status_code == 400

        # Un error no muestra su detalle: sin la lista de direcciones del sistema.
        respuesta = pedir(client, "/no-existe/")
        assert respuesta.status_code == 404
        assert "URLconf" not in texto(respuesta)

    def test_un_pedido_por_http_se_redirige_a_https(self, client, produccion):
        """[CP-1378]"""
        direccion = reverse(URL_LOGIN) + "?sesion_vencida=1"

        respuesta = pedir(client, direccion, cifrado=False)

        assert respuesta.status_code == 301
        assert respuesta.headers["Location"] == f"https://{DOMINIO}{direccion}"

    def test_un_pedido_por_https_pide_recordar_https(self, client, produccion):
        """[CP-1379]"""
        respuesta = pedir(client, reverse(URL_LOGIN))

        assert respuesta.status_code == 200
        assert respuesta.headers["Strict-Transport-Security"] == "max-age=3600; includeSubDomains"

    def test_las_cookies_solo_viajan_por_https(self, client, produccion, juan):
        """[CP-1380]"""
        respuesta = pedir(client, reverse(URL_LOGIN))
        assert respuesta.cookies[ajustes_del_sistema.CSRF_COOKIE_NAME]["secure"] is True

        respuesta = entrar(client, "juan@gama.com", CONTRASENA)
        assert con_sesion(client)
        assert respuesta.cookies[ajustes_del_sistema.SESSION_COOKIE_NAME]["secure"] is True

    def test_los_formularios_del_dominio_se_aceptan_los_de_otro_origen_no(self, produccion, juan):
        """[CP-1381]"""
        for origen, se_acepta in ((f"https://{DOMINIO}", True), ("https://otro.com", False)):
            navegador = Client(enforce_csrf_checks=True)
            pedir(navegador, reverse(URL_LOGIN))
            token = navegador.cookies[ajustes_del_sistema.CSRF_COOKIE_NAME].value

            respuesta = entrar(
                navegador,
                "juan@gama.com",
                CONTRASENA,
                datos={"csrfmiddlewaretoken": token},
                HTTP_ORIGIN=origen,
            )

            if se_acepta:
                assert con_sesion(navegador)
            else:
                assert respuesta.status_code == 403
                assert not con_sesion(navegador)

    def test_la_vuelta_de_google_usa_https_y_el_dominio(self, client, produccion):
        """[CP-1382]"""
        respuesta = pedir(client, reverse(URL_GOOGLE))

        assert respuesta.status_code == 302
        parametros = parse_qs(urlsplit(respuesta.headers["Location"]).query)
        assert parametros["redirect_uri"] == [f"https://{DOMINIO}{reverse(URL_VUELTA_GOOGLE)}"]

    def test_detras_de_nginx_los_intentos_se_cuentan_por_dispositivo_real(
        self, client, produccion, juan, anuncios
    ):
        """[CP-1383]"""
        fallar(client, 5, direccion=DISPOSITIVO_A)

        respuesta = entrar(client, "juan@gama.com", CONTRASENA, direccion=DISPOSITIVO_A)
        assert BLOQUEO in texto(respuesta)
        assert not con_sesion(client)

        respuesta = entrar(client, "juan@gama.com", CONTRASENA, direccion=DISPOSITIVO_B)
        assert respuesta.status_code == 302
        assert respuesta.url == reverse(URL_INVENTARIO)
        assert con_sesion(client)

        # Sin X-Real-IP cuenta la dirección de la conexión (la de Nginx).
        otro = Client()
        fallar(otro, 5, direccion=None)
        assert avisos(anuncios, BLOQUEADO)[-1] == (
            f"5 intentos fallidos desde el dispositivo {NGINX}, con el correo nadie@gama.com."
        )

    def test_en_la_pc_el_encabezado_no_esquiva_el_bloqueo(self, client, juan):
        """[CP-1384]"""
        for numero in range(5):
            client.post(
                reverse(URL_LOGIN),
                {"correo": "nadie@gama.com", "contrasena": "Mala#2026"},
                REMOTE_ADDR="192.168.100.20",
                HTTP_X_REAL_IP=f"10.0.0.{numero}",
            )

        respuesta = client.post(
            reverse(URL_LOGIN),
            {"correo": "juan@gama.com", "contrasena": CONTRASENA},
            REMOTE_ADDR="192.168.100.20",
            HTTP_X_REAL_IP="10.0.0.99",
        )
        assert BLOQUEO in texto(respuesta)
        assert not con_sesion(client)


class TestRegistroDeErrores:
    def test_los_errores_y_advertencias_quedan_registrados(
        self, servidor, registro_original, capsys
    ):
        """[CP-1385]"""
        logging.config.dictConfig(servidor.LOGGING)

        logging.getLogger("django.request").error("Error de prueba")
        logging.getLogger("django.request").warning("Advertencia de prueba")
        logging.getLogger("django").info("Mensaje informativo de prueba")

        salida = capsys.readouterr().err
        assert "Error de prueba" in salida
        assert "Advertencia de prueba" in salida
        assert "Mensaje informativo de prueba" not in salida


# ############################################################################
# 5. LA REVISIÓN DE SEGURIDAD DE DJANGO — D-1299
# ############################################################################


class TestLaRevisionDeSeguridad:
    def test_check_deploy_no_avisa_nada(self, produccion):
        """[CP-2275]"""
        # La clave de la PC es la de desarrollo: para esta revisión se usa una
        # larga y aleatoria, como la del servidor. La real se revisa en el
        # servidor, con el script de verificación.
        produccion.SECRET_KEY = secrets.token_urlsafe(50)
        salida = StringIO()

        # Con fail_level WARNING, cualquier advertencia corta la revisión con
        # un error que la nombra.
        call_command("check", deploy=True, fail_level="WARNING", stdout=salida, stderr=salida)

        # Sin advertencias, y con un solo aviso silenciado: el de la lista
        # "preload" (W021), que production.py silencia a propósito.
        assert "System check identified no issues (1 silenced)." in salida.getvalue()
