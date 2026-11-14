"""
Pruebas de la modificación de los roles de un usuario (paso 7 del módulo de
usuarios) — Gestión Gama.

Pruebas de integración: piden la ventana, la búsqueda, la confirmación y su
Aceptar con el cliente de pruebas de Django, como lo hace HTMX, y verifican lo
que recibe el gerente, los roles del usuario y el anuncio.

Fuentes: CU-46, CO-56 a CO-58, RF-18, RF-20 y las decisiones del autor D-650 a
D-657 (docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), con D-554, D-565,
D-571, D-574 y D-609.

Del código existente se toman solo los nombres de la URL de la pantalla de
usuarios, la señal de los anuncios, los modelos de roles y de usuarios y el
ayudante de los usuarios. Los nombres nuevos son los aprobados: las direcciones
usuarios:editar_roles, usuarios:buscar_roles, usuarios:confirmar_roles,
usuarios:volver_roles y usuarios:aplicar_roles, con el id del usuario, y los
datos `q` (la búsqueda) y `roles` (los seleccionados).
"""

import html
import re
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Permiso, Rol
from apps.usuarios.models import Usuario

from .ayudantes import CONTRASENA, crear_usuario

URL_USUARIOS = "usuarios:usuarios"
URL_EDITAR = "usuarios:editar_roles"  # el botón Modificar roles: la ventana
URL_BUSCAR = "usuarios:buscar_roles"  # la búsqueda y el marcar o desmarcar
URL_CONFIRMAR = "usuarios:confirmar_roles"  # Aceptar de la ventana
URL_VOLVER = "usuarios:volver_roles"  # Cancelar de la confirmación
URL_APLICAR = "usuarios:aplicar_roles"  # Aceptar de la confirmación

PREGUNTA = "¿Está seguro de que quiere modificar los roles de Pedro Ruiz?"
SELECCIONADOS = "Roles seleccionados"
NINGUNO = "Ningún rol seleccionado."
SIN_RESULTADOS = "No se encontraron roles."
SIN_ROLES = "El usuario quedará sin roles."
SIN_ACCESO = "No tiene acceso a los usuarios."
NO_EXISTE = "El usuario no existe."
GERENTE = "Los roles del usuario gerente no se pueden modificar."
NO_ACTIVO = "No se pueden modificar los roles: el usuario no está activo."
ROL_NO_EXISTE = "El rol seleccionado no existe."
ROL_GERENTE = "El rol de gerente no se puede asignar."


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    """Lo que se lee en la respuesta, con los espacios seguidos juntados en uno."""
    return re.sub(r"\s+", " ", html.unescape(respuesta.content.decode()))


def visible(respuesta):
    """El texto de la respuesta sin las etiquetas."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas)).strip()


def ventana(client, usuario_pk):
    return client.get(reverse(URL_EDITAR, args=[usuario_pk]), HTTP_HX_REQUEST="true")


def buscar(client, usuario_pk, roles, q=""):
    return client.get(
        reverse(URL_BUSCAR, args=[usuario_pk]),
        {"q": q, "roles": [rol.pk for rol in roles]},
        HTTP_HX_REQUEST="true",
    )


def enviar(client, url, usuario_pk, roles):
    return client.post(
        reverse(url, args=[usuario_pk]),
        {"roles": [getattr(rol, "pk", rol) for rol in roles]},
        HTTP_HX_REQUEST="true",
    )


def filas(respuesta):
    """Los nombres de los roles de la tabla, en orden."""
    cuerpo = respuesta.content.decode().split("<tbody", 1)
    if len(cuerpo) < 2:
        return []
    nombres = []
    for fila in re.findall(r"<tr\b.*?</tr>", cuerpo[1].split("</tbody>", 1)[0], re.S):
        celda = re.search(r"<td\b[^>]*>(.*?)</td>", fila, re.S)
        if celda:
            nombres.append(
                re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", "", celda.group(1)))).strip()
            )
    return nombres


def marcados(respuesta):
    """Los id de los roles con la casilla marcada."""
    ids = set()
    for casilla in re.findall(r'<input\b[^>]*type="checkbox"[^>]*>', respuesta.content.decode()):
        if 'name="roles"' in casilla and re.search(r"\bchecked\b", casilla):
            ids.add(int(re.search(r'value="(\d+)"', casilla).group(1)))
    return ids


def ocultos(respuesta):
    """Los id de los roles que viajan ocultos en la ventana."""
    return {
        int(valor)
        for valor in re.findall(
            r'<input\b[^>]*type="hidden"[^>]*name="roles"[^>]*value="(\d+)"',
            respuesta.content.decode(),
        )
    }


def caja(respuesta):
    """El texto de la caja de los roles seleccionados (lo que sigue a su título)."""
    contenido = visible(respuesta)
    return contenido[contenido.index(SELECCIONADOS) + len(SELECCIONADOS) :].strip()


def en_orden(contenido, partes):
    posiciones = [contenido.find(parte) for parte in partes]
    return -1 not in posiciones and posiciones == sorted(posiciones)


def roles_de(usuario):
    return {rol.nombre_rol for rol in Usuario.objects.get(pk=usuario.pk).roles.all()}


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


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
def empleado(db):
    return Rol.objects.get(pk=2)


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
def gerente(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=1), nombre_usuario="Ricardo", apellido_usuario="Lovera"
    )


@pytest.fixture
def pedro(cajero, empleado):
    return crear_usuario(roles=[cajero, empleado], nombre_usuario="Pedro", apellido_usuario="Ruiz")


@pytest.fixture
def juan(empleado):
    return crear_usuario(roles=[empleado], nombre_usuario="Juan", apellido_usuario="Pérez")


@pytest.fixture
def maria(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="María",
        apellido_usuario="Gómez",
        dni_usuario="35987654",
        correo_usuario="maria.gomez@correo.com",
        telefono_usuario="3758456677",
        direccion_usuario="Belgrano 1234",
        estado="Pendiente",
    )


@pytest.fixture
def ana(empleado):
    ana = crear_usuario(roles=[empleado], nombre_usuario="Ana", apellido_usuario="López")
    ana.dar_baja()
    return ana


@pytest.fixture
def cliente(client, gerente, pedro, juan, maria, ana, encargado, repositor):
    """El navegador con la sesión del gerente."""
    client.force_login(gerente)
    return client


# ############################################################################
# 10. MODIFICAR LOS ROLES DE UN USUARIO
# ############################################################################


@pytest.mark.django_db
class TestLaVentana:
    def test_el_boton_modificar_roles(self, cliente, pedro, juan):
        """[CP-1242]"""
        contenido = cliente.get(reverse(URL_USUARIOS)).content.decode()
        tabla = contenido[contenido.index("<tbody") :]

        for usuario in (pedro, juan):
            nombre = f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
            inicio = tabla.index(nombre)
            fila = tabla[inicio : tabla.index("</tr>", inicio)]
            boton = re.search(
                r'<button\b[^>]*aria-label="Modificar roles"[^>]*>.*?</button>', fila, re.S
            )
            assert boton, nombre
            assert f'hx-get="{reverse(URL_EDITAR, args=[usuario.pk])}"' in boton.group(0)
            assert "<svg" in boton.group(0)
        for nombre in ("Ricardo Lovera", "María Gómez", "Ana López"):
            inicio = tabla.index(nombre)
            assert "Modificar roles" not in tabla[inicio : tabla.index("</tr>", inicio)], nombre
        assert "Modificar usuario" not in contenido

    def test_la_ventana(self, cliente, pedro, cajero, empleado):
        """[CP-1243]"""
        respuesta = ventana(cliente, pedro.pk)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert "Modificar roles de Pedro Ruiz" in contenido
        crudo = respuesta.content.decode()
        buscar_url = reverse(URL_BUSCAR, args=[pedro.pk])
        busqueda = re.search(r'<input\b[^>]*name="q"[^>]*>', crudo)
        assert busqueda and 'placeholder="Buscar rol"' in busqueda.group(0)
        assert f'hx-get="{buscar_url}"' in busqueda.group(0)
        assert en_orden(contenido, ["Nombre rol", "Descripción"])
        assert filas(respuesta) == ["Cajero", "Empleado", "Encargado de depósito"]
        assert marcados(respuesta) == {cajero.pk, empleado.pk}
        for casilla in re.findall(r'<input\b[^>]*type="checkbox"[^>]*>', crudo):
            assert f'hx-get="{buscar_url}"' in casilla
        assert caja(respuesta).startswith("Cajero Empleado")
        assert re.search(rf'<form\b[^>]*hx-post="{reverse(URL_CONFIRMAR, args=[pedro.pk])}"', crudo)
        cancelar = re.search(r"<button\b([^>]*)>\s*Cancelar", crudo)
        assert cancelar and 'type="button"' in cancelar.group(1)
        assert "hx-" not in cancelar.group(1)


@pytest.mark.django_db
class TestLaBusquedaYLaCaja:
    def test_la_busqueda(self, cliente, pedro, cajero, empleado, encargado):
        """[CP-1244]"""
        seleccion = [cajero, empleado]
        for q, esperadas in (
            ("caj", ["Cajero"]),
            ("DEP", ["Encargado de depósito"]),
            ("  emp  ", ["Empleado"]),
        ):
            respuesta = buscar(cliente, pedro.pk, seleccion, q)
            assert filas(respuesta) == esperadas, q
            # Solo la tabla y la caja: la ventana no se vuelve a armar adentro.
            assert "Modificar roles de" not in texto(respuesta), q
            assert 'name="q"' not in respuesta.content.decode(), q
            assert "Aceptar" not in texto(respuesta), q
            assert caja(respuesta).startswith("Cajero Empleado"), q
        assert marcados(buscar(cliente, pedro.pk, seleccion, "caj")) == {cajero.pk}
        assert marcados(buscar(cliente, pedro.pk, seleccion, "DEP")) == set()

        vacia = buscar(cliente, pedro.pk, seleccion, "xyz")
        assert SIN_RESULTADOS in texto(vacia)
        assert filas(vacia) == [] or filas(vacia) == [SIN_RESULTADOS]
        assert caja(vacia).startswith("Cajero Empleado")

    def test_marcar_y_desmarcar(self, cliente, pedro, cajero, empleado, encargado):
        """[CP-1245]"""
        tres = buscar(cliente, pedro.pk, [cajero, empleado, encargado])
        assert caja(tres).startswith("Cajero Empleado Encargado de depósito")

        dos = buscar(cliente, pedro.pk, [empleado, encargado])
        assert caja(dos).startswith("Empleado Encargado de depósito")
        assert "Cajero" not in caja(dos)

        ninguno = buscar(cliente, pedro.pk, [])
        assert caja(ninguno).startswith(NINGUNO)

    def test_lo_seleccionado_fuera_de_la_busqueda(
        self, cliente, pedro, cajero, empleado, encargado
    ):
        """[CP-1246]"""
        respuesta = buscar(cliente, pedro.pk, [cajero, empleado, encargado], "dep")

        assert filas(respuesta) == ["Encargado de depósito"]
        assert marcados(respuesta) == {encargado.pk}
        assert caja(respuesta).startswith("Cajero Empleado Encargado de depósito")
        assert ocultos(respuesta) == {cajero.pk, empleado.pk}

        confirmacion = enviar(cliente, URL_CONFIRMAR, pedro.pk, [cajero, empleado, encargado])
        assert en_orden(
            texto(confirmacion), [PREGUNTA, "Cajero", "Empleado", "Encargado de depósito"]
        )


@pytest.mark.django_db
class TestLaConfirmacionYAceptar:
    def test_la_confirmacion(self, cliente, pedro, empleado, encargado, anuncios):
        """[CP-1247]"""
        confirmacion = enviar(cliente, URL_CONFIRMAR, pedro.pk, [empleado, encargado])

        contenido = texto(confirmacion)
        assert en_orden(contenido, [PREGUNTA, "Empleado", "Encargado de depósito"])
        assert "Cajero" not in contenido
        crudo = confirmacion.content.decode()
        assert re.search(rf'<form\b[^>]*hx-post="{reverse(URL_APLICAR, args=[pedro.pk])}"', crudo)
        volver = re.escape(reverse(URL_VOLVER, args=[pedro.pk]))
        assert re.search(rf'<button\b[^>]*(hx-post|formaction)="{volver}"[^>]*>\s*Cancelar', crudo)
        assert ocultos(confirmacion) == {empleado.pk, encargado.pk}

        vuelta = enviar(cliente, URL_VOLVER, pedro.pk, [empleado, encargado])
        assert "Modificar roles de Pedro Ruiz" in texto(vuelta)
        assert marcados(vuelta) == {empleado.pk, encargado.pk}
        assert caja(vuelta).startswith("Empleado Encargado de depósito")

        assert roles_de(pedro) == {"Cajero", "Empleado"}
        assert anuncios == []

    def test_aceptar_modifica_los_roles(self, cliente, pedro, empleado, encargado, anuncios):
        """[CP-1248]"""
        respuesta = enviar(cliente, URL_APLICAR, pedro.pk, [empleado, encargado])

        assert recarga(respuesta)
        assert roles_de(pedro) == {"Empleado", "Encargado de depósito"}
        assert [(a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            ("Modificación de roles", "Pedro Ruiz", True)
        ]
        pantalla = texto(cliente.get(reverse(URL_USUARIOS)))
        assert 'Roles de "Pedro Ruiz" modificados con éxito.' in pantalla

    def test_quitar_todos_los_roles(self, cliente, pedro):
        """[CP-1249]"""
        assert SIN_ROLES in texto(enviar(cliente, URL_CONFIRMAR, pedro.pk, []))

        assert recarga(enviar(cliente, URL_APLICAR, pedro.pk, []))
        assert roles_de(pedro) == set()

    def test_la_falla_inesperada(self, cliente, pedro, empleado, anuncios):
        """[CP-1251]"""
        with patch.object(
            Usuario, "modificar_roles", side_effect=DatabaseError("la base no responde")
        ):
            enviar(cliente, URL_APLICAR, pedro.pk, [empleado])

        assert "No se pudieron modificar los roles." in texto(cliente.get(reverse(URL_USUARIOS)))
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [
            ("Modificación de roles", False)
        ]
        assert roles_de(pedro) == {"Cajero", "Empleado"}


@pytest.mark.django_db
class TestLoQueNoSePuede:
    def test_los_roles_que_no_se_pueden_asignar(
        self, cliente, pedro, empleado, encargado, repositor, anuncios
    ):
        """[CP-1250]"""
        for rol, mensaje in (
            (999999, ROL_NO_EXISTE),
            (1, ROL_GERENTE),
            (repositor.pk, "No se puede asignar el rol Repositor: está dado de baja."),
        ):
            respuesta = cliente.get(
                reverse(URL_BUSCAR, args=[pedro.pk]),
                {"q": "", "roles": [empleado.pk, rol]},
                HTTP_HX_REQUEST="true",
            )
            assert mensaje in texto(respuesta), (rol, "buscar")
            for url in (URL_CONFIRMAR, URL_APLICAR):
                respuesta = enviar(cliente, url, pedro.pk, [empleado.pk, rol])
                assert mensaje in texto(respuesta), (rol, url)
                assert PREGUNTA not in texto(respuesta)
                assert not recarga(respuesta)

        assert PREGUNTA in texto(enviar(cliente, URL_CONFIRMAR, pedro.pk, [empleado, encargado]))
        Rol.objects.filter(pk=encargado.pk).update(baja=True)
        respuesta = enviar(cliente, URL_APLICAR, pedro.pk, [empleado, encargado])
        assert "No se puede asignar el rol Encargado de depósito: está dado de baja." in texto(
            respuesta
        )
        assert "Modificar roles de Pedro Ruiz" in texto(respuesta)
        assert not recarga(respuesta)

        assert roles_de(pedro) == {"Cajero", "Empleado"}
        assert anuncios == []

    @pytest.mark.parametrize(
        "quien, mensaje",
        [("gerente", GERENTE), ("maria", NO_ACTIVO), ("ana", NO_ACTIVO), ("nadie", NO_EXISTE)],
    )
    def test_los_usuarios_cuyos_roles_no_se_modifican(
        self, cliente, gerente, maria, ana, empleado, anuncios, quien, mensaje
    ):
        """[CP-1252]"""
        usuario_pk = {"gerente": gerente.pk, "maria": maria.pk, "ana": ana.pk, "nadie": 999999}[
            quien
        ]
        antes = {u.pk: roles_de(u) for u in Usuario.objects.all()}

        respuestas = [
            ventana(cliente, usuario_pk),
            buscar(cliente, usuario_pk, [empleado]),
            enviar(cliente, URL_CONFIRMAR, usuario_pk, [empleado]),
            enviar(cliente, URL_VOLVER, usuario_pk, [empleado]),
            enviar(cliente, URL_APLICAR, usuario_pk, [empleado]),
        ]

        for respuesta in respuestas:
            assert mensaje in texto(respuesta)
        assert {u.pk: roles_de(u) for u in Usuario.objects.all()} == antes
        assert anuncios == []

    def test_solo_el_gerente(self, client, juan, pedro, empleado, anuncios):
        """[CP-1253]"""
        client.force_login(juan)

        respuestas = [
            ventana(client, pedro.pk),
            buscar(client, pedro.pk, [empleado]),
            enviar(client, URL_CONFIRMAR, pedro.pk, [empleado]),
            enviar(client, URL_VOLVER, pedro.pk, [empleado]),
            enviar(client, URL_APLICAR, pedro.pk, [empleado]),
        ]

        for respuesta in respuestas:
            assert SIN_ACCESO in texto(respuesta)
        assert roles_de(pedro) == {"Cajero", "Empleado"}
        assert anuncios == []
