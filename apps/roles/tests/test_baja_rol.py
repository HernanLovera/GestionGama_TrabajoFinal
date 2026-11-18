"""
Pruebas de la baja de un rol (paso 5 del módulo de roles) — Gestión Gama.

Pruebas de integración: piden la confirmación de la baja y su Aceptar con el
cliente de pruebas de Django, como lo hace HTMX, y verifican lo que recibe el
gerente, el rol dado de baja, los roles de los usuarios y el anuncio. Una prueba
verifica, además, que un usuario que se queda sin roles pierda el acceso en el
momento.

Fuentes: CU-72, CO-79, CO-80, RF-21 y las decisiones del autor D-630 a D-636
(docs/Roles/pruebas/PRUEBAS_roles_pantallas.md), con D-543 a D-547, D-565,
D-566, D-569, D-573, D-574, D-586, D-587 y D-605.

Del código existente se toman solo los nombres de las URL de la pantalla de
roles, de ventas, del inicio de sesión y de la pantalla sin pantallas, la señal
de los anuncios, los modelos de roles y de usuarios y el ayudante de los
usuarios. Los nombres nuevos son los aprobados: las direcciones roles:baja_rol y
roles:aplicar_baja_rol, con el id del rol.
"""

import html
import importlib
import re
from unittest.mock import patch

import pytest
from django.test import Client
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Permiso, Rol
from apps.usuarios.models import Usuario
from apps.usuarios.tests.ayudantes import crear_usuario

# El módulo de las vistas (el nombre roles del paquete es la vista de la pantalla).
vistas = importlib.import_module("apps.roles.views.roles")

URL_ROLES = "roles:roles"
URL_BAJA = "roles:baja_rol"  # el botón Dar de baja rol: pide la confirmación
URL_APLICAR = "roles:aplicar_baja_rol"  # Aceptar de la confirmación
URL_VENTAS = "ventas:ventas"
URL_LOGIN = "usuarios:login"
URL_SIN_ROL = "usuarios:sin_rol"

PREGUNTA = '¿Está seguro de que quiere dar de baja el rol "{}"?'
AVISO = "Se les quitará este rol a los siguientes usuarios:"
NINGUNO = "Ningún usuario tiene este rol."
SIN_ROLES = " — quedará sin roles"
SIN_ACCESO = "No tiene acceso a los roles."
GERENTE = "El rol de gerente no se puede dar de baja."
EMPLEADO = "El rol de empleado no se puede dar de baja."
DADO_DE_BAJA = "El rol ya está dado de baja."
NO_EXISTE = "El rol no existe."
MENSAJE_SIN_ROLES = (
    "Ups, parece que no posee ningún rol asignado por el momento. Comuníquese con el "
    "gerente del sistema para que le asigne uno."
)


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    """Lo que se lee en la respuesta, con los espacios seguidos juntados en uno."""
    return re.sub(r"\s+", " ", html.unescape(respuesta.content.decode()))


def confirmacion(client, rol_pk):
    return client.get(reverse(URL_BAJA, args=[rol_pk]), HTTP_HX_REQUEST="true")


def aceptar(client, rol_pk):
    """Presiona Aceptar en la confirmación de la baja."""
    return client.post(reverse(URL_APLICAR, args=[rol_pk]), HTTP_HX_REQUEST="true")


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def estado(rol):
    rol = Rol.objects.get(pk=rol.pk)
    return (rol.nombre_rol, rol.descripcion, rol.baja, {p.nombre for p in rol.permisos.all()})


def roles_de(usuario):
    return {rol.nombre_rol for rol in Usuario.objects.get(pk=usuario.pk).roles.all()}


def roles_de_todos(usuarios):
    return {usuario.pk: roles_de(usuario) for usuario in usuarios.values()}


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def cajero(db):
    return Rol.crear(
        "Cajero", "Registra y cobra ventas.", [Permiso.objects.get(nombre="ventas.ver_ventas")]
    )


@pytest.fixture
def encargado(db):
    return Rol.crear(
        "Encargado de depósito",
        "Controla el stock.",
        [Permiso.objects.get(nombre="inventario.ver_inventario")],
    )


@pytest.fixture
def repositor(db):
    rol = Rol.crear(
        "Repositor", "Repone la mercadería.", [Permiso.objects.get(nombre="ventas.ver_ventas")]
    )
    Rol.objects.filter(pk=rol.pk).update(baja=True)
    return Rol.objects.get(pk=rol.pk)


@pytest.fixture
def usuarios(cajero):
    empleado = Rol.objects.get(pk=2)
    acosta = crear_usuario(
        roles=[cajero], nombre_usuario="Luis", apellido_usuario="Acosta", dni_usuario="25111222"
    )
    acosta.dar_baja()
    return {
        "gomez": crear_usuario(
            roles=[cajero, empleado],
            nombre_usuario="Ana",
            apellido_usuario="Gómez",
            dni_usuario="28456789",
        ),
        "perez": crear_usuario(
            roles=[cajero], nombre_usuario="Juan", apellido_usuario="Pérez", dni_usuario="30123456"
        ),
        "acosta": acosta,
        "diaz": crear_usuario(roles=[empleado], nombre_usuario="Marta", apellido_usuario="Díaz"),
        "ruiz": crear_usuario(
            roles=[empleado],
            nombre_usuario="Sofía",
            apellido_usuario="Ruiz",
            estado="Pendiente",
        ),
    }


@pytest.fixture
def cliente(client, cajero, encargado, repositor, usuarios):
    """El navegador con la sesión del gerente."""
    client.force_login(crear_usuario(roles=Rol.objects.filter(pk=1)))
    return client


# ############################################################################
# 7. LA BAJA DE UN ROL
# ############################################################################


@pytest.mark.django_db
class TestLaConfirmacion:
    def test_la_confirmacion_de_la_baja(self, cliente, cajero, usuarios, anuncios):
        """[CP-1218]"""
        antes = estado(cajero)
        roles_antes = roles_de_todos(usuarios)
        pantalla = cliente.get(reverse(URL_ROLES)).content.decode()
        baja = reverse(URL_BAJA, args=[cajero.pk])
        botones = re.findall(r"<button\b[^>]*>", pantalla)
        assert any(
            'aria-label="Dar de baja rol"' in boton and f'hx-get="{baja}"' in boton
            for boton in botones
        )

        respuesta = confirmacion(cliente, cajero.pk)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert PREGUNTA.format("Cajero") in contenido
        assert AVISO in contenido
        lista = [
            "Luis Acosta (25.111.222)" + SIN_ROLES,
            "Ana Gómez (28.456.789)",
            "Juan Pérez (30.123.456)" + SIN_ROLES,
        ]
        posiciones = [contenido.find(usuario) for usuario in lista]
        assert -1 not in posiciones, posiciones
        assert posiciones == sorted(posiciones)
        assert "Ana Gómez (28.456.789)" + SIN_ROLES not in contenido
        assert contenido.count(SIN_ROLES) == 2
        assert "Marta Díaz" not in contenido
        assert "Sofía Ruiz" not in contenido

        crudo = respuesta.content.decode()
        aplicar = reverse(URL_APLICAR, args=[cajero.pk])
        assert re.search(rf'<form\b[^>]*hx-post="{aplicar}"', crudo)
        cancelar = re.search(r"<button\b([^>]*)>\s*Cancelar", crudo)
        assert cancelar
        assert 'type="button"' in cancelar.group(1)
        assert "hx-" not in cancelar.group(1)
        assert "formaction" not in cancelar.group(1)

        assert estado(cajero) == antes
        assert roles_de_todos(usuarios) == roles_antes
        assert anuncios == []

    def test_un_rol_sin_usuarios(self, cliente, encargado):
        """[CP-1218] paso 3"""
        contenido = texto(confirmacion(cliente, encargado.pk))

        assert PREGUNTA.format("Encargado de depósito") in contenido
        assert NINGUNO in contenido
        assert AVISO not in contenido


@pytest.mark.django_db
class TestAceptarDaDeBaja:
    def test_aceptar_da_de_baja_el_rol(self, cliente, cajero, usuarios, anuncios):
        """[CP-1220]"""
        respuesta = aceptar(cliente, cajero.pk)

        assert recarga(respuesta)
        assert estado(cajero) == (
            "Cajero",
            "Registra y cobra ventas.",
            True,
            {"ventas.ver_ventas"},
        )
        assert roles_de(usuarios["gomez"]) == {"Empleado"}
        assert roles_de(usuarios["perez"]) == set()
        assert roles_de(usuarios["acosta"]) == set()
        assert roles_de(usuarios["diaz"]) == {"Empleado"}
        assert roles_de(usuarios["ruiz"]) == {"Empleado"}
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Baja de rol", "Cajero", True)
        ]

        pantalla = cliente.get(reverse(URL_ROLES))
        assert 'Rol "Cajero" dado de baja con éxito.' in texto(pantalla)
        assert "Cajero" not in [rol.nombre_rol for rol in pantalla.context["roles"]]

    def test_aceptar_vuelve_a_controlar(self, cliente, cajero, encargado, usuarios, anuncios):
        """[CP-1221]"""
        assert PREGUNTA.format("Cajero") in texto(confirmacion(cliente, cajero.pk))
        diaz = Usuario.objects.get(pk=usuarios["diaz"].pk)
        diaz.modificar_roles([Rol.objects.get(pk=2), cajero])

        assert recarga(aceptar(cliente, cajero.pk))
        assert estado(cajero)[2] is True
        assert roles_de(diaz) == {"Empleado"}

        anuncios.clear()
        assert PREGUNTA.format("Encargado de depósito") in texto(
            confirmacion(cliente, encargado.pk)
        )
        Rol.objects.get(pk=encargado.pk).dar_baja()

        respuesta = aceptar(cliente, encargado.pk)

        assert DADO_DE_BAJA in texto(respuesta)
        assert not recarga(respuesta)
        assert anuncios == []

    def test_la_falla_inesperada(self, cliente, cajero, usuarios, anuncios):
        """[CP-1222]"""
        antes = estado(cajero)
        roles_antes = roles_de_todos(usuarios)

        with patch.object(Rol, "dar_baja", side_effect=RuntimeError("La base no responde")):
            aceptar(cliente, cajero.pk)

        assert "No se pudo dar de baja el rol." in texto(cliente.get(reverse(URL_ROLES)))
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [("Baja de rol", False)]
        assert estado(cajero) == antes
        assert roles_de_todos(usuarios) == roles_antes


@pytest.mark.django_db
class TestRolesQueNoSeDanDeBaja:
    @pytest.mark.parametrize(
        "cual, mensaje",
        [
            ("gerente", GERENTE),
            ("empleado", EMPLEADO),
            ("repositor", DADO_DE_BAJA),
            ("ninguno", NO_EXISTE),
        ],
    )
    def test_los_roles_que_no_se_dan_de_baja(
        self, cliente, repositor, usuarios, anuncios, cual, mensaje
    ):
        """[CP-1223]"""
        rol_pk = {"gerente": 1, "empleado": 2, "repositor": repositor.pk, "ninguno": 999999}[cual]
        antes = [estado(rol) for rol in Rol.objects.all()]
        roles_antes = roles_de_todos(usuarios)

        respuestas = [confirmacion(cliente, rol_pk), aceptar(cliente, rol_pk)]

        for respuesta in respuestas:
            assert mensaje in texto(respuesta)
            assert not recarga(respuesta)
        assert [estado(rol) for rol in Rol.objects.all()] == antes
        assert roles_de_todos(usuarios) == roles_antes
        assert anuncios == []

    def test_solo_el_gerente(self, client, cajero, usuarios, anuncios):
        """[CP-1224]"""
        client.force_login(usuarios["diaz"])
        antes = estado(cajero)

        respuestas = [confirmacion(client, cajero.pk), aceptar(client, cajero.pk)]

        for respuesta in respuestas:
            assert SIN_ACCESO in texto(respuesta)
        assert estado(cajero) == antes
        assert anuncios == []


@pytest.mark.django_db
class TestElUsuarioQueSeQuedaSinRoles:
    def test_el_usuario_que_se_queda_sin_roles(self, cliente, cajero, usuarios):
        """[CP-1225]"""
        perez = Client()
        perez.force_login(usuarios["perez"])

        ventas = perez.get(reverse(URL_VENTAS))
        assert ventas.status_code == 200
        assert "no tiene acceso" not in texto(ventas).lower()

        assert recarga(aceptar(cliente, cajero.pk))

        assert "no tiene acceso" in texto(perez.get(reverse(URL_VENTAS))).lower()
        inicio = perez.get(reverse(URL_LOGIN))
        assert inicio.status_code == 302
        assert inicio.url == reverse(URL_SIN_ROL)
        assert MENSAJE_SIN_ROLES in texto(perez.get(inicio.url))


# ############################################################################
# 10. CAJA BLANCA DE LAS OPERACIONES — D-927
# ############################################################################


@pytest.mark.django_db
class TestCajaBlancaBaja:
    def test_al_dar_de_baja_otro_ya_lo_habia_dado_de_baja(self, cliente, cajero, anuncios):
        """[CP-1659]"""
        assert PREGUNTA.format("Cajero") in texto(confirmacion(cliente, cajero.pk))
        original = vistas.rol_a_dar_de_baja

        def con_otra_baja_despues(request, pk):
            """Otro da de baja el rol justo después del control de la vista."""
            resultado = original(request, pk)
            Rol.objects.get(pk=pk).dar_baja()
            return resultado

        with patch.object(vistas, "rol_a_dar_de_baja", side_effect=con_otra_baja_despues):
            respuesta = aceptar(cliente, cajero.pk)

        assert not recarga(respuesta)
        assert DADO_DE_BAJA in texto(respuesta)
        assert estado(cajero)[2] is True
        assert anuncios == []
