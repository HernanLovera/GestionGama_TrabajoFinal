"""
Pruebas del inicio y del cierre de sesión (paso 3 del módulo de usuarios) —
Gestión Gama.

Pruebas de integración: usan las pantallas con el cliente de pruebas de Django,
como lo haría el navegador, y verifican lo que recibe el usuario, los avisos al
gerente y la tarea de las sesiones vencidas.

Fuentes: CU-49, CU-50, R-10 y las decisiones del autor D-583 a D-593
(docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), con D-245 y D-246. Los
avisos que llegan en la dirección del inicio de sesión, con D-598 y D-676. El
tiempo del bloqueo, con D-765.

Del código existente se toman solo los nombres de las URL de las pantallas del
menú (inventario, ventas, clientes y descuentos), la del inicio de sesión y la
del cierre, la señal de los anuncios y el ayudante de los usuarios (D-579). Los
nombres nuevos son los aprobados: el formulario con los campos correo y
contrasena, las direcciones usuarios:sin_rol y usuarios:confirmar_cierre y la
tarea avisar_sesiones_vencidas.

El dispositivo se distingue por la dirección del pedido (REMOTE_ADDR); la caché
de las pruebas es en memoria y se vacía antes de cada prueba (D-593).
"""

import re
from datetime import datetime, timedelta

import pytest
from celery.schedules import crontab
from django.contrib.sessions.backends.db import SessionStore
from django.contrib.sessions.models import Session
from django.core.cache import cache
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Rol

from .ayudantes import CONTRASENA, crear_usuario
from .conftest import rol_nuevo

URL_LOGIN = "usuarios:login"
URL_CERRAR = "usuarios:logout"
URL_CONFIRMAR_CIERRE = "usuarios:confirmar_cierre"
URL_SIN_ROL = "usuarios:sin_rol"
URL_INVENTARIO = "inventario:inventario"
URL_VENTAS = "ventas:ventas"
URL_CLIENTES = "clientes:clientes"
URL_DESCUENTOS = "descuentos:descuentos"
URL_PEDIDOS = "pedidos:pedidos"
URL_PROVEEDORES = "proveedores:proveedores"

OBLIGATORIO_CORREO = "El correo es obligatorio."
OBLIGATORIA_CONTRASENA = "La contraseña es obligatoria."
INVALIDAS = "Las credenciales son inválidas."
PENDIENTE = "Su registro todavía no fue aprobado por el gerente."
INACTIVA = "Su cuenta ya no está activa."
BLOQUEO = "Demasiados intentos fallidos. Intente nuevamente en 20 segundos."
SIN_ROL = (
    "Ups, parece que no posee ningún rol asignado por el momento. Comuníquese con el "
    "gerente del sistema para que le asigne uno."
)
SIN_PANTALLA = (
    "Ups, parece que sus roles no le dan acceso a ninguna pantalla por el momento. "
    "Comuníquese con el gerente del sistema para que le asigne uno."
)
CONFIRMA = "¿Está seguro de que quiere cerrar la sesión?"
AVISO_VENCIDA = "Su sesión venció. Inicie sesión nuevamente."
AVISO_REGISTRO = (
    "Su registro quedó pendiente de confirmación. Le avisaremos por correo cuando el "
    "gerente lo apruebe."
)

INICIO = "Inicio de sesión"
CIERRE = "Cierre de sesión"
BLOQUEADO = "Inicio de sesión bloqueado"
VENCIDA = "Sesión vencida"

DISPOSITIVO = "192.168.100.20"
OTRO_DISPOSITIVO = "192.168.100.30"
OTRA = "Otra#2026"


# ---------------------------------------------------------------------------- ayudas


def en_hora(anio, mes, dia, hora, minuto=0, segundo=0):
    return timezone.make_aware(datetime(anio, mes, dia, hora, minuto, segundo))


A_LAS_10 = en_hora(2026, 11, 10, 10)


def entrar(client, correo, contrasena, dispositivo="127.0.0.1"):
    """Envía el formulario del inicio de sesión desde ese dispositivo."""
    return client.post(
        reverse(URL_LOGIN),
        {"correo": correo, "contrasena": contrasena},
        REMOTE_ADDR=dispositivo,
    )


def cerrar(client):
    """Acepta el cierre de la sesión desde la ventana de la confirmación (HTMX)."""
    return client.post(reverse(URL_CERRAR), HTTP_HX_REQUEST="true")


def con_sesion(client):
    """True si el navegador tiene una sesión iniciada."""
    return "_auth_user_id" in client.session


def texto(respuesta):
    return respuesta.content.decode()


def avisos(anuncios, operacion):
    """Los anuncios de esa operación, como (detalle, solo para el gerente, éxito)."""
    return [
        (anuncio["detalle"], anuncio.get("solo_gerente"), anuncio["exito"])
        for anuncio in anuncios
        if anuncio["operacion"] == operacion
    ]


def va_a(respuesta, url):
    return respuesta.status_code == 302 and respuesta.url == reverse(url)


def pide_iniciar_sesion(respuesta):
    return respuesta.status_code == 302 and respuesta.url.startswith(reverse(URL_LOGIN))


# ---------------------------------------------------------------------------- fixtures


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
def maria(db):
    """El usuario pendiente López, María."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="María",
        apellido_usuario="López",
        correo_usuario="maria@gama.com",
        estado="Pendiente",
    )


@pytest.fixture
def ana(db):
    """El usuario dado de baja Gómez, Ana."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Ana",
        apellido_usuario="Gómez",
        correo_usuario="ana@gama.com",
        estado="Inactivo",
        baja=True,
    )


@pytest.fixture
def sin_roles(db):
    """Un usuario activo sin roles."""
    return crear_usuario(correo_usuario="sin@gama.com")


# ############################################################################
# 1. INICIO DE SESIÓN
# ############################################################################


@pytest.mark.django_db
class TestInicioDeSesion:
    def test_iniciar_sesion(self, client, juan, anuncios):
        """[CP-1141]"""
        respuesta = entrar(client, "juan@gama.com", CONTRASENA)

        assert va_a(respuesta, URL_INVENTARIO)
        assert avisos(anuncios, INICIO) == [("Juan Pérez inició sesión.", True, True)]
        assert client.get(reverse(URL_INVENTARIO)).status_code == 200

    @pytest.mark.parametrize(
        "datos, mensajes",
        [
            ({"correo": "", "contrasena": CONTRASENA}, [OBLIGATORIO_CORREO]),
            ({"correo": "juan@gama.com", "contrasena": ""}, [OBLIGATORIA_CONTRASENA]),
            ({"correo": "", "contrasena": ""}, [OBLIGATORIO_CORREO, OBLIGATORIA_CONTRASENA]),
        ],
    )
    def test_datos_obligatorios(self, client, juan, anuncios, datos, mensajes):
        """[CP-1142]"""
        respuesta = client.post(reverse(URL_LOGIN), datos)

        assert respuesta.status_code == 200
        for mensaje in mensajes:
            assert mensaje in texto(respuesta)
        assert INVALIDAS not in texto(respuesta)
        assert not con_sesion(client)
        assert anuncios == []

    @pytest.mark.parametrize(
        "correo, contrasena",
        [("otro@gama.com", CONTRASENA), ("juan@gama.com", OTRA), ("juan", CONTRASENA)],
    )
    def test_credenciales_invalidas(self, client, juan, anuncios, correo, contrasena):
        """[CP-1143]"""
        respuesta = entrar(client, correo, contrasena)

        assert respuesta.status_code == 200
        assert INVALIDAS in texto(respuesta)
        assert not con_sesion(client)
        assert anuncios == []

    def test_una_cuenta_pendiente(self, client, maria, anuncios):
        """[CP-1144]"""
        con_la_correcta = entrar(client, "maria@gama.com", CONTRASENA)
        assert PENDIENTE in texto(con_la_correcta)
        assert not con_sesion(client)

        con_otra = entrar(client, "maria@gama.com", OTRA)
        assert INVALIDAS in texto(con_otra)
        assert PENDIENTE not in texto(con_otra)
        assert not con_sesion(client)
        assert anuncios == []

    def test_una_cuenta_dada_de_baja(self, client, ana, anuncios):
        """[CP-1144] pasos 3 y 4"""
        con_la_correcta = entrar(client, "ana@gama.com", CONTRASENA)
        assert INACTIVA in texto(con_la_correcta)
        assert not con_sesion(client)

        con_otra = entrar(client, "ana@gama.com", OTRA)
        assert INVALIDAS in texto(con_otra)
        assert INACTIVA not in texto(con_otra)
        assert not con_sesion(client)
        assert anuncios == []

    @pytest.mark.parametrize(
        "permisos, destino",
        [
            (None, URL_INVENTARIO),
            (("ventas.ver_ventas",), URL_VENTAS),
            (("clientes.ver_clientes",), URL_CLIENTES),
            (("descuentos.ver_descuentos",), URL_DESCUENTOS),
            (("pedidos.ver_pedidos",), URL_PEDIDOS),
            (("proveedores.ver_proveedores",), URL_PROVEEDORES),
            (("ventas.ver_ventas", "inventario.ver_inventario"), URL_INVENTARIO),
        ],
        ids=[
            "gerente",
            "ventas",
            "clientes",
            "descuentos",
            "pedidos",
            "proveedores",
            "ventas-e-inventario",
        ],
    )
    def test_la_primera_pantalla_que_puede_ver(self, client, db, permisos, destino):
        """[CP-1146]"""
        if permisos is None:
            roles = Rol.objects.filter(pk=1)
        else:
            roles = [rol_nuevo("Puesto", *permisos)]
        usuario = crear_usuario(roles=roles)

        respuesta = entrar(client, usuario.correo_usuario, CONTRASENA)

        assert va_a(respuesta, destino)

    def test_con_la_sesion_iniciada_el_inicio_lleva_a_su_pantalla(self, client, juan, sin_roles):
        """[CP-1147]"""
        client.force_login(juan)
        assert va_a(client.get(reverse(URL_LOGIN)), URL_INVENTARIO)

        client.force_login(sin_roles)
        assert va_a(client.get(reverse(URL_LOGIN)), URL_SIN_ROL)


# ############################################################################
# 2. LA PANTALLA SIN PANTALLAS
# ############################################################################


def menu_sin_pantallas(contenido):
    """El menú de la pantalla sin pantallas: solo Cambiar tema y Cerrar sesión."""
    assert "Cambiar tema" in contenido
    assert re.search(r"Cerrar sesi[oó]n", contenido)
    for boton in ("Inventario", "Ventas", "Pedidos", "Clientes", "Descuentos"):
        assert boton not in contenido, boton
    assert not re.search(r"Administraci[oó]n", contenido)


@pytest.mark.django_db
class TestPantallaSinPantallas:
    def test_un_usuario_sin_roles(self, client, sin_roles):
        """[CP-1148]"""
        assert va_a(entrar(client, "sin@gama.com", CONTRASENA), URL_SIN_ROL)

        respuesta = client.get(reverse(URL_SIN_ROL))

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert SIN_ROL in contenido
        assert SIN_PANTALLA not in contenido
        menu_sin_pantallas(contenido)

    def test_un_usuario_con_roles_sin_pantallas(self, client, db):
        """[CP-1149]"""
        usuario = crear_usuario(roles=[rol_nuevo("Cargador", "clientes.alta_cliente")])

        assert va_a(entrar(client, usuario.correo_usuario, CONTRASENA), URL_SIN_ROL)

        respuesta = client.get(reverse(URL_SIN_ROL))

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert SIN_PANTALLA in contenido
        assert SIN_ROL not in contenido
        menu_sin_pantallas(contenido)

    def test_la_pantalla_sin_pantallas_pedida_por_otros(self, client, juan):
        """[CP-1150]"""
        assert pide_iniciar_sesion(client.get(reverse(URL_SIN_ROL)))

        client.force_login(juan)
        assert va_a(client.get(reverse(URL_SIN_ROL)), URL_INVENTARIO)


# ############################################################################
# 3. EL BLOQUEO POR INTENTOS FALLIDOS
# ############################################################################


def fallar(client, veces, dispositivo=DISPOSITIVO, ultimo="juan@gama.com"):
    """Intenta `veces` veces con credenciales inválidas, con correos distintos."""
    correos = [f"otro{numero}@gama.com" for numero in range(1, veces)] + [ultimo]
    respuestas = [entrar(client, correo, OTRA, dispositivo) for correo in correos]
    for respuesta in respuestas:
        assert INVALIDAS in texto(respuesta)
    return respuestas


@pytest.mark.django_db
class TestBloqueo:
    def test_cinco_intentos_fallidos_bloquean_el_dispositivo(self, client, juan, anuncios):
        """[CP-1151]"""
        with freeze_time(A_LAS_10) as reloj:
            fallar(client, 5)
            assert avisos(anuncios, BLOQUEADO) == [
                (
                    "5 intentos fallidos desde el dispositivo 192.168.100.20, "
                    "con el correo juan@gama.com.",
                    True,
                    True,
                )
            ]
            assert not con_sesion(client)

            anunciados = len(anuncios)
            reloj.move_to(en_hora(2026, 11, 10, 10, 0, 15))
            respuesta = entrar(client, "juan@gama.com", CONTRASENA, DISPOSITIVO)
            assert BLOQUEO in texto(respuesta)
            assert not con_sesion(client)
            assert len(anuncios) == anunciados

            respuesta = entrar(client, "juan@gama.com", CONTRASENA, OTRO_DISPOSITIVO)
            assert va_a(respuesta, URL_INVENTARIO)
            assert con_sesion(client)

    def test_el_fin_del_bloqueo(self, client, juan):
        """[CP-1152]"""
        with freeze_time(A_LAS_10) as reloj:
            fallar(client, 5)

            reloj.move_to(en_hora(2026, 11, 10, 10, 0, 19))
            respuesta = entrar(client, "juan@gama.com", CONTRASENA, DISPOSITIVO)
            assert BLOQUEO in texto(respuesta)
            assert not con_sesion(client)

            reloj.move_to(en_hora(2026, 11, 10, 10, 0, 20))
            fallar(client, 4)
            assert va_a(entrar(client, "juan@gama.com", CONTRASENA, DISPOSITIVO), URL_INVENTARIO)

            cerrar(client)
            assert not con_sesion(client)
            fallar(client, 5)
            respuesta = entrar(client, "juan@gama.com", CONTRASENA, DISPOSITIVO)
            assert BLOQUEO in texto(respuesta)
            assert not con_sesion(client)

    def test_iniciar_sesion_vuelve_a_cero_los_intentos(self, client, juan):
        """[CP-1153]"""
        fallar(client, 4)
        assert va_a(entrar(client, "juan@gama.com", CONTRASENA, DISPOSITIVO), URL_INVENTARIO)

        cerrar(client)
        assert not con_sesion(client)
        fallar(client, 4)
        assert va_a(entrar(client, "juan@gama.com", CONTRASENA, DISPOSITIVO), URL_INVENTARIO)

    def test_lo_que_no_cuenta_como_intento_fallido(self, client, juan, maria, ana):
        """[CP-1154]"""
        for _ in range(5):
            sin_correo = entrar(client, "", CONTRASENA, DISPOSITIVO)
            assert OBLIGATORIO_CORREO in texto(sin_correo)
        for _ in range(5):
            assert PENDIENTE in texto(entrar(client, "maria@gama.com", CONTRASENA, DISPOSITIVO))
        for _ in range(5):
            assert INACTIVA in texto(entrar(client, "ana@gama.com", CONTRASENA, DISPOSITIVO))

        assert va_a(entrar(client, "juan@gama.com", CONTRASENA, DISPOSITIVO), URL_INVENTARIO)

    def test_los_fallos_de_cada_dispositivo_se_cuentan_aparte(self, client, juan):
        """[CP-1161]"""
        fallar(client, 3, DISPOSITIVO)
        fallar(client, 2, OTRO_DISPOSITIVO)

        for dispositivo in (DISPOSITIVO, OTRO_DISPOSITIVO):
            assert va_a(entrar(client, "juan@gama.com", CONTRASENA, dispositivo), URL_INVENTARIO)
            cerrar(client)
            assert not con_sesion(client)

        fallar(client, 4, DISPOSITIVO)
        fallar(client, 1, OTRO_DISPOSITIVO)
        assert va_a(entrar(client, "juan@gama.com", CONTRASENA, DISPOSITIVO), URL_INVENTARIO)

    def test_los_fallos_se_cuentan_seguidos_sin_importar_el_tiempo(self, client, juan):
        """[CP-1162]"""
        with freeze_time(A_LAS_10) as reloj:
            fallar(client, 4)

            reloj.move_to(en_hora(2026, 11, 10, 11))
            fallar(client, 1)

            respuesta = entrar(client, "juan@gama.com", CONTRASENA, DISPOSITIVO)
            assert BLOQUEO in texto(respuesta)
            assert not con_sesion(client)


# ############################################################################
# 4. EL CIERRE DE SESIÓN
# ############################################################################


@pytest.mark.django_db
class TestCierreDeSesion:
    def test_la_confirmacion_del_cierre(self, client, juan, anuncios):
        """[CP-1155]"""
        client.force_login(juan)

        pantalla = client.get(reverse(URL_INVENTARIO))
        assert reverse(URL_CONFIRMAR_CIERRE) in texto(pantalla)

        ventana = client.get(reverse(URL_CONFIRMAR_CIERRE), HTTP_HX_REQUEST="true")
        assert ventana.status_code == 200
        contenido = texto(ventana)
        assert CONFIRMA in contenido
        assert re.search(rf'(hx-post|action)="{re.escape(reverse(URL_CERRAR))}"', contenido)
        assert "Aceptar" in contenido
        assert "Cancelar" in contenido

        assert client.get(reverse(URL_INVENTARIO)).status_code == 200
        assert con_sesion(client)
        assert anuncios == []

    def test_cerrar_la_sesion(self, client, juan, anuncios):
        """[CP-1156]"""
        client.force_login(juan)

        respuesta = cerrar(client)

        # La ventana lleva la página entera al inicio de sesión, sin el aviso de
        # la sesión vencida.
        assert respuesta.headers.get("HX-Redirect") == reverse(URL_LOGIN)
        assert not con_sesion(client)
        assert avisos(anuncios, CIERRE) == [("Juan Pérez cerró la sesión.", True, True)]
        assert pide_iniciar_sesion(client.get(reverse(URL_INVENTARIO)))

    def test_el_cierre_solo_por_post(self, client, juan, anuncios):
        """[CP-1157]"""
        client.force_login(juan)

        assert client.get(reverse(URL_CERRAR)).status_code == 405
        assert client.get(reverse(URL_INVENTARIO)).status_code == 200
        assert con_sesion(client)

        client.logout()
        assert pide_iniciar_sesion(client.post(reverse(URL_CERRAR)))
        assert pide_iniciar_sesion(client.get(reverse(URL_CONFIRMAR_CIERRE)))
        assert anuncios == []


# ############################################################################
# 5. LA SESIÓN VENCIDA
# ############################################################################


def guardar_sesion(usuario, vence):
    """Guarda en la base una sesión (de ese usuario, o sin usuario) que vence a esa hora."""
    sesion = SessionStore()
    if usuario is not None:
        sesion["_auth_user_id"] = str(usuario.pk)
        sesion["_auth_user_backend"] = "django.contrib.auth.backends.ModelBackend"
        sesion["_auth_user_hash"] = usuario.get_session_auth_hash()
    sesion.create()
    Session.objects.filter(session_key=sesion.session_key).update(expire_date=vence)
    return sesion.session_key


@pytest.mark.django_db
class TestSesionVencida:
    def test_el_aviso_de_la_sesion_vencida(self, juan, anuncios):
        """[CP-1158]"""
        from apps.usuarios.tasks import avisar_sesiones_vencidas

        otro = crear_usuario(roles=Rol.objects.filter(pk=2))
        vencida = guardar_sesion(juan, en_hora(2026, 11, 10, 14, 32))
        anonima = guardar_sesion(None, en_hora(2026, 11, 10, 14, 0))
        vigente = guardar_sesion(otro, en_hora(2026, 11, 10, 14, 35) + timedelta(hours=1))

        with freeze_time(en_hora(2026, 11, 10, 14, 35)):
            avisar_sesiones_vencidas()

        assert avisos(anuncios, VENCIDA) == [
            (
                "Juan Pérez: la sesión venció por inactividad a las 14:32 "
                "(última actividad: 12:32).",
                True,
                True,
            )
        ]
        assert len(anuncios) == 1
        assert not Session.objects.filter(session_key__in=[vencida, anonima]).exists()
        assert Session.objects.filter(session_key=vigente).exists()

    def test_la_tarea_corre_cada_5_minutos(self, settings):
        """[CP-1158] paso 2"""
        programadas = [
            tarea
            for tarea in settings.CELERY_BEAT_SCHEDULE.values()
            if tarea["task"] == "apps.usuarios.tasks.avisar_sesiones_vencidas"
        ]

        assert len(programadas) == 1
        assert programadas[0]["schedule"] == crontab(minute="*/5")


# ############################################################################
# 6. LAS PANTALLAS NO SE GUARDAN EN EL NAVEGADOR
# ############################################################################


@pytest.mark.django_db
def test_las_pantallas_no_se_guardan_en_el_navegador(client, juan):
    """[CP-1160]"""
    respuestas = [client.get(reverse(URL_LOGIN))]
    client.force_login(juan)
    respuestas.append(client.get(reverse(URL_INVENTARIO)))
    respuestas.append(client.get(reverse(URL_CONFIRMAR_CIERRE), HTTP_HX_REQUEST="true"))

    for respuesta in respuestas:
        assert respuesta.status_code == 200
        assert "no-store" in respuesta.headers.get("Cache-Control", "")


# ############################################################################
# 7. LOS AVISOS DEL INICIO DE SESIÓN
# ############################################################################


@pytest.mark.django_db
class TestLosAvisosDelInicioDeSesion:
    @pytest.mark.parametrize(
        "marcas, con_vencida, con_registro",
        [
            ({"sesion_vencida": "1"}, True, False),
            ({"registro": "pendiente"}, False, True),
            ({"sesion_vencida": "1", "registro": "pendiente"}, True, True),
            ({}, False, False),
            ({"sesion_vencida": ""}, False, False),
            ({"sesion_vencida": "hola"}, False, False),
            ({"registro": "otro"}, False, False),
            ({"sesion_vencida": " 1"}, False, False),
            ({"registro": " pendiente "}, False, False),
            ({"sesion_vencida": "\x00"}, False, False),
            ({"sesion_vencida": "1", "registro": "\x00"}, False, False),
        ],
        ids=[
            "vencida",
            "registro",
            "los-dos",
            "sin-marcas",
            "vencida-vacia",
            "vencida-hola",
            "registro-otro",
            "vencida-con-espacio",
            "registro-con-espacios",
            "vencida-nulo",
            "registro-nulo",
        ],
    )
    def test_los_avisos_de_la_direccion(self, client, db, marcas, con_vencida, con_registro):
        """[CP-1277] Pasos 1 a 6."""
        respuesta = client.get(reverse(URL_LOGIN), marcas)

        assert respuesta.status_code == 200
        assert 'name="correo"' in texto(respuesta)
        assert (AVISO_VENCIDA in texto(respuesta)) == con_vencida
        assert (AVISO_REGISTRO in texto(respuesta)) == con_registro

    def test_al_enviar_el_formulario_no_hay_avisos(self, client, db):
        """[CP-1277] Paso 7."""
        crear_usuario(
            roles=Rol.objects.filter(pk=1),
            nombre_usuario="Ricardo",
            apellido_usuario="Lovera",
            correo_usuario="ricardo@gama.com",
        )

        respuesta = client.post(
            reverse(URL_LOGIN) + "?sesion_vencida=1&registro=pendiente",
            {"correo": "ricardo@gama.com", "contrasena": OTRA},
        )

        assert respuesta.status_code == 200
        assert INVALIDAS in texto(respuesta)
        assert AVISO_VENCIDA not in texto(respuesta)
        assert AVISO_REGISTRO not in texto(respuesta)
        assert not con_sesion(client)
