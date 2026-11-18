"""
Pruebas de las consultas de un rol: sus permisos y sus usuarios (paso 6 del
módulo de roles) — Gestión Gama.

Pruebas de integración: piden las ventanas con el cliente de pruebas de Django,
como lo hace HTMX, y verifican lo que recibe el gerente.

Fuentes: CU-73, CU-74, CO-81, CO-82, RF-20, RF-21 y las decisiones del autor
D-637 a D-642 (docs/Roles/pruebas/PRUEBAS_roles_pantallas.md), con D-211,
D-550, D-552, D-553, D-556, D-565, D-566, D-605 y D-616.

Del código existente se toman solo los nombres de la URL de la pantalla de
roles, la señal de los anuncios, los modelos de roles y de usuarios, el ayudante
de los usuarios y las clases de los estados de la pantalla de usuarios. Los
nombres nuevos son los aprobados: las direcciones roles:ver_permisos y
roles:ver_usuarios, con el id del rol.
"""

import html
import re
import unicodedata

import pytest
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Permiso, Rol
from apps.usuarios.tests.ayudantes import crear_usuario

URL_ROLES = "roles:roles"
URL_PERMISOS = "roles:ver_permisos"
URL_USUARIOS = "roles:ver_usuarios"

SIN_ACCESO = "No tiene acceso a los roles."
NO_EXISTE = "El rol no existe."
NINGUNO = "Ningún usuario tiene este rol."


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    """Lo que se lee en la respuesta, con los espacios seguidos juntados en uno."""
    return re.sub(r"\s+", " ", html.unescape(respuesta.content.decode()))


def ventana(client, url, rol_pk):
    return client.get(reverse(url, args=[rol_pk]), HTTP_HX_REQUEST="true")


def descripcion(nombre):
    return Permiso.objects.get(nombre=nombre).descripcion


def alfabetico(valor):
    sin_tildes = unicodedata.normalize("NFKD", valor)
    return "".join(c for c in sin_tildes if not unicodedata.combining(c)).casefold()


def en_orden(contenido, partes):
    """True si todas las partes están en el contenido, en ese orden."""
    posiciones = [contenido.find(parte) for parte in partes]
    return -1 not in posiciones and posiciones == sorted(posiciones)


def boton(pantalla, url):
    """Lo que muestra el botón de la pantalla que pide esa dirección."""
    encontrado = re.search(
        rf'<button\b[^>]*hx-get="{re.escape(url)}"[^>]*>(.*?)</button>', pantalla, re.S
    )
    return encontrado.group(1) if encontrado else None


def filas(respuesta):
    """Las filas de la tabla de la ventana, como (texto, html)."""
    cuerpo = respuesta.content.decode().split("<tbody", 1)
    if len(cuerpo) < 2:
        return []
    return [
        (re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fila))).strip(), fila)
        for fila in re.findall(r"<tr\b.*?</tr>", cuerpo[1], re.S)
    ]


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
        "Cajero",
        "Registra y cobra ventas.",
        list(
            Permiso.objects.filter(
                nombre__in=[
                    "ventas.ver_ventas",
                    "ventas.registrar_venta",
                    "inventario.ver_inventario",
                ]
            )
        ),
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
        "diaz": crear_usuario(
            roles=[empleado],
            nombre_usuario="Marta",
            apellido_usuario="Díaz",
            dni_usuario="27333444",
        ),
        "ruiz": crear_usuario(
            roles=[empleado],
            nombre_usuario="Sofía",
            apellido_usuario="Ruiz",
            dni_usuario="35555666",
            estado="Pendiente",
        ),
    }


@pytest.fixture
def cliente(client, cajero, encargado, repositor, usuarios):
    """El navegador con la sesión del gerente."""
    client.force_login(crear_usuario(roles=Rol.objects.filter(pk=1)))
    return client


# ############################################################################
# 8. CONSULTAR LOS PERMISOS Y LOS USUARIOS DE UN ROL
# ############################################################################


@pytest.mark.django_db
class TestLosPermisos:
    def test_la_ventana_de_los_permisos(self, cliente, cajero, anuncios):
        """[CP-1226]"""
        pantalla = cliente.get(reverse(URL_ROLES)).content.decode()
        contenido_boton = boton(pantalla, reverse(URL_PERMISOS, args=[cajero.pk]))
        assert contenido_boton is not None
        assert "<svg" not in contenido_boton
        assert re.sub(r"\s+", " ", contenido_boton).strip() == "Ver permisos"

        respuesta = ventana(cliente, URL_PERMISOS, cajero.pk)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert "Cajero" in contenido
        assert "Registra y cobra ventas." in contenido
        assert 'aria-label="Cerrar"' in respuesta.content.decode()
        ventas = sorted(
            [descripcion("ventas.ver_ventas"), descripcion("ventas.registrar_venta")],
            key=alfabetico,
        )
        assert en_orden(
            contenido, ["Inventario", descripcion("inventario.ver_inventario"), "Ventas", *ventas]
        )
        propios = {"ventas.ver_ventas", "ventas.registrar_venta", "inventario.ver_inventario"}
        for permiso in Permiso.objects.exclude(nombre__in=propios):
            assert permiso.descripcion not in contenido, permiso.nombre
        assert 'type="checkbox"' not in respuesta.content.decode()
        assert anuncios == []

    def test_los_permisos_del_rol_de_gerente(self, cliente):
        """[CP-1226] paso 3"""
        contenido = texto(ventana(cliente, URL_PERMISOS, 1))

        assert "Gerente" in contenido
        assert en_orden(contenido, ["Clientes", "Descuentos", "Inventario", "Ventas"])
        for permiso in Permiso.objects.all():
            assert permiso.descripcion in contenido, permiso.nombre


@pytest.mark.django_db
class TestLosUsuarios:
    def test_la_ventana_de_los_usuarios(self, cliente, cajero, anuncios):
        """[CP-1228]"""
        pantalla = cliente.get(reverse(URL_ROLES)).content.decode()
        contenido_boton = boton(pantalla, reverse(URL_USUARIOS, args=[cajero.pk]))
        assert contenido_boton is not None
        assert "<svg" not in contenido_boton
        assert re.sub(r"\s+", " ", contenido_boton).strip() == "Ver usuarios"

        respuesta = ventana(cliente, URL_USUARIOS, cajero.pk)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert "Cajero" in contenido
        assert "Registra y cobra ventas." in contenido
        assert 'aria-label="Cerrar"' in respuesta.content.decode()
        assert en_orden(contenido, ["Nombre", "DNI", "Estado"])
        obtenidas = filas(respuesta)
        assert [fila for fila, _ in obtenidas] == [
            "Luis Acosta 25.111.222 Inactivo",
            "Ana Gómez 28.456.789 Activo",
            "Juan Pérez 30.123.456 Activo",
        ]
        assert [
            re.search(r"tag-(activo|pendiente|inactivo)", crudo).group(1) for _, crudo in obtenidas
        ] == ["inactivo", "activo", "activo"]
        assert "Marta Díaz" not in contenido
        assert "Sofía Ruiz" not in contenido
        assert anuncios == []

    def test_los_usuarios_pendientes(self, cliente):
        """[CP-1228] paso 3"""
        obtenidas = filas(ventana(cliente, URL_USUARIOS, 2))

        assert [fila for fila, _ in obtenidas] == [
            "Marta Díaz 27.333.444 Activo",
            "Ana Gómez 28.456.789 Activo",
            "Sofía Ruiz 35.555.666 Pendiente",
        ]
        assert "tag-pendiente" in obtenidas[2][1]

    def test_un_rol_sin_usuarios(self, cliente, encargado):
        """[CP-1228] paso 4"""
        respuesta = ventana(cliente, URL_USUARIOS, encargado.pk)

        assert "Encargado de depósito" in texto(respuesta)
        assert NINGUNO in texto(respuesta)
        assert not any("." in fila for fila, _ in filas(respuesta))


@pytest.mark.django_db
class TestAcceso:
    def test_los_roles_que_no_se_consultan(self, cliente, repositor):
        """[CP-1231]"""
        for rol_pk in (repositor.pk, 999999):
            for url in (URL_PERMISOS, URL_USUARIOS):
                assert NO_EXISTE in texto(ventana(cliente, url, rol_pk)), (rol_pk, url)

    def test_solo_el_gerente(self, client, cajero, usuarios):
        """[CP-1232]"""
        client.force_login(usuarios["diaz"])

        permisos = texto(ventana(client, URL_PERMISOS, cajero.pk))
        usuarios_del_rol = texto(ventana(client, URL_USUARIOS, cajero.pk))

        assert SIN_ACCESO in permisos
        assert descripcion("ventas.registrar_venta") not in permisos
        assert SIN_ACCESO in usuarios_del_rol
        assert "Juan Pérez" not in usuarios_del_rol
