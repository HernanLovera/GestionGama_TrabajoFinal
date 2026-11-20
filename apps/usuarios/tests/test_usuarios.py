"""
Pruebas de la pantalla de usuarios (paso 5 del módulo de usuarios) — Gestión
Gama.

Pruebas de integración: piden la pantalla con el cliente de pruebas de Django,
como lo haría el navegador (la búsqueda y la ventana de los roles, como las
pide HTMX), y verifican lo que recibe el gerente.

Fuentes: CU-51, CU-52, CU-53, CO-64, RF-18 y las decisiones del autor D-603 a
D-613 (docs/Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md), con D-561, D-566,
D-575 y D-579.

Del código existente se toman solo los nombres de las URL del inicio de sesión,
del inventario y de la pantalla de roles, la señal de los anuncios y el
ayudante de los usuarios. Los nombres nuevos son los aprobados: las
direcciones usuarios:usuarios y usuarios:roles_usuario, los parámetros q,
campo, estado y page, y los datos usuarios y total_resultados. El estado se
envía con los valores del estado del usuario (Pendiente, Activo, Inactivo).
"""

import re

import pytest
from django.urls import reverse

from apps.roles.models import Permiso, Rol

from .ayudantes import crear_usuario
from .conftest import rol_nuevo

URL_USUARIOS = "usuarios:usuarios"
URL_ROLES_USUARIO = "usuarios:roles_usuario"
URL_ROLES = "roles:roles"
URL_LOGIN = "usuarios:login"
URL_INVENTARIO = "inventario:inventario"

SIN_ACCESO = "No tiene acceso a los usuarios."
SIN_RESULTADOS = "No se encontraron usuarios."
SIN_ROLES = "El usuario no tiene roles asignados."
NO_EXISTE = "El usuario no existe."

LOS_CINCO = ["Carlos Benítez", "María Gómez", "Ana López", "Ricardo Lovera", "Juan Pérez"]


# ---------------------------------------------------------------------------- ayudas


def pedir(client, **parametros):
    return client.get(reverse(URL_USUARIOS), parametros)


def buscar(client, **parametros):
    """Busca o filtra desde la pantalla, como lo hace HTMX."""
    return client.get(reverse(URL_USUARIOS), parametros, HTTP_HX_REQUEST="true")


def ver_roles(client, usuario_pk):
    return client.get(reverse(URL_ROLES_USUARIO, args=[usuario_pk]), HTTP_HX_REQUEST="true")


def texto(respuesta):
    return respuesta.content.decode()


def nombres(respuesta):
    """Los usuarios de la página, en el orden en que se muestran."""
    return [str(usuario) for usuario in respuesta.context["usuarios"]]


def fila(contenido, nombre):
    """El HTML de la fila del usuario en la tabla: desde su nombre hasta el final de la fila."""
    inicio = contenido.index(nombre, contenido.index("<tbody"))
    return contenido[inicio : contenido.index("</tr>", inicio)]


def sin_menu(contenido):
    """La página sin el menú lateral: lo propio de la pantalla (por ejemplo, las pestañas)."""
    return re.sub(r"<aside\b.*?</aside>", "", contenido, flags=re.S)


def menu(contenido):
    """El menú lateral de la página."""
    encontrado = re.search(r"<aside\b.*?</aside>", contenido, re.S)
    return encontrado.group(0) if encontrado else ""


def boton_usuarios(contenido):
    """El enlace "Usuarios" del menú lateral, o None si no está."""
    for enlace in re.findall(r"<a\b[^>]*>(?:(?!</a>).)*</a>", menu(contenido), re.S):
        if re.search(r">\s*Usuarios\s*<", enlace):
            return enlace
    return None


def pide_iniciar_sesion(respuesta):
    return respuesta.status_code == 302 and respuesta.url.startswith(reverse(URL_LOGIN))


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def gerente(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Ricardo",
        apellido_usuario="Lovera",
        dni_usuario="11222333",
    )


@pytest.fixture
def usuarios(gerente):
    """Los usuarios de la precondición de los casos, además del gerente."""
    cajero = rol_nuevo("Cajero", "ventas.ver_ventas")
    Rol.objects.filter(pk=cajero.pk).update(descripcion="Registra y cobra ventas.")
    deposito = rol_nuevo("Encargado de depósito", "inventario.ver_inventario")
    Rol.objects.filter(pk=deposito.pk).update(descripcion="Controla el stock.")
    juan = crear_usuario(
        roles=[deposito, cajero],
        nombre_usuario="Juan",
        apellido_usuario="Pérez",
        dni_usuario="30123456",
        telefono_usuario="3874123456",
        direccion_usuario="Av. Belgrano 1250, Salta",
        correo_usuario="juan@gama.com",
    )
    maria = crear_usuario(
        nombre_usuario="María",
        apellido_usuario="Gómez",
        dni_usuario="35987654",
        telefono_usuario="3758456677",
        direccion_usuario="Belgrano 1234",
        correo_usuario="maria.gomez@correo.com",
        estado="Pendiente",
    )
    ana = crear_usuario(
        nombre_usuario="Ana",
        apellido_usuario="López",
        dni_usuario="28111222",
        estado="Inactivo",
        baja=True,
    )
    carlos = crear_usuario(
        nombre_usuario="Carlos", apellido_usuario="Benítez", dni_usuario="31555666"
    )
    return {"juan": juan, "maria": maria, "ana": ana, "carlos": carlos}


@pytest.fixture
def cliente(client, gerente, usuarios):
    """El navegador con la sesión del gerente."""
    client.force_login(gerente)
    return client


# ############################################################################
# 8. LA PANTALLA DE USUARIOS
# ############################################################################


@pytest.mark.django_db
class TestAcceso:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, usuarios):
        """[CP-1176]"""
        assert pide_iniciar_sesion(client.get(reverse(URL_USUARIOS)))
        assert pide_iniciar_sesion(
            client.get(reverse(URL_ROLES_USUARIO, args=[usuarios["juan"].pk]))
        )

    def test_solo_el_gerente_entra(self, client, usuarios):
        """[CP-1177]"""
        todos = rol_nuevo("Encargado general", *Permiso.objects.values_list("nombre", flat=True))
        con_todos = crear_usuario(roles=[todos])

        for usuario in (usuarios["juan"], con_todos):
            client.force_login(usuario)
            for respuesta in (
                pedir(client),
                buscar(client, q="mar"),
                ver_roles(client, usuarios["juan"].pk),
            ):
                contenido = texto(respuesta)
                assert SIN_ACCESO in contenido
                assert "35.987.654" not in contenido
                assert "Registra y cobra ventas." not in contenido

    def test_el_boton_usuarios_del_menu(self, client, gerente, usuarios):
        """[CP-1178]"""
        client.force_login(gerente)
        for url in (URL_USUARIOS, URL_ROLES):
            boton = boton_usuarios(texto(client.get(reverse(url))))
            assert boton is not None, url
            assert f'href="{reverse(URL_USUARIOS)}"' in boton, url
            assert re.search(r'class="[^"]*\bactivo\b', boton), url

        client.force_login(crear_usuario(roles=Rol.objects.filter(pk=2)))
        assert boton_usuarios(texto(client.get(reverse(URL_INVENTARIO)))) is None


@pytest.mark.django_db
class TestLaPantalla:
    def test_pestanas_y_titulo(self, cliente):
        """[CP-1179]"""
        respuesta = pedir(cliente)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert "5 usuarios" in contenido
        assert respuesta.context["total_resultados"] == 5
        pestanas = sin_menu(contenido)
        assert re.search(
            r'class="[^"]*\bactiv[a-z]*\b[^"]*"[^>]*>(?:(?!</a>).)*Usuarios', pestanas, re.S
        )
        assert re.search(
            rf'<a\b[^>]*href="{re.escape(reverse(URL_ROLES))}"[^>]*>(?:(?!</a>).)*Roles',
            pestanas,
            re.S,
        )
        assert 'placeholder="Buscar usuario"' in contenido
        for parte in ("Nombre y apellido", "DNI", "Teléfono", "Roles", "Estado", "Acciones"):
            assert parte in contenido, parte

    def test_todos_los_usuarios_por_apellido_y_nombre(self, cliente):
        """[CP-1180]"""
        assert nombres(pedir(cliente)) == LOS_CINCO

    def test_los_datos_de_cada_usuario(self, cliente):
        """[CP-1181]"""
        contenido = texto(pedir(cliente))

        juan = fila(contenido, "Juan Pérez")
        for dato in ("30.123.456", "3874123456", "Activo"):
            assert dato in juan, dato
        assert "Av. Belgrano 1250, Salta" in contenido
        assert "juan@gama.com" in contenido
        assert "Pendiente" in fila(contenido, "María Gómez")
        assert "Inactivo" in fila(contenido, "Ana López")

    def test_paginacion_y_total(self, client, gerente):
        """[CP-1182]"""
        for _ in range(15):
            crear_usuario()
        client.force_login(gerente)

        primera = pedir(client)
        segunda = pedir(client, page=2)

        assert len(primera.context["usuarios"]) == 15
        assert len(segunda.context["usuarios"]) == 1
        mostrados = {u.pk for u in primera.context["usuarios"]} | {
            u.pk for u in segunda.context["usuarios"]
        }
        assert len(mostrados) == 16
        assert primera.context["total_resultados"] == 16
        assert "16 usuarios" in texto(primera)

    def test_total_en_singular_y_sin_resultados(self, cliente):
        """[CP-1182] pasos 3 y 4"""
        uno = pedir(cliente, q="Pérez")
        assert "1 usuario" in texto(uno)
        assert "1 usuarios" not in texto(uno)

        ninguno = pedir(cliente, q="xyz")
        assert nombres(ninguno) == []
        assert ninguno.context["total_resultados"] == 0
        assert SIN_RESULTADOS in texto(ninguno)


@pytest.mark.django_db
class TestBusquedaYFiltro:
    @pytest.mark.parametrize(
        "q, esperados",
        [
            ("juan", ["Juan Pérez"]),
            ("GÓMEZ", ["María Gómez"]),
            ("Juan Pé", ["Juan Pérez"]),
            ("  López  ", ["Ana López"]),
            ("Lopez", []),
            ("ar", ["Carlos Benítez", "María Gómez", "Ricardo Lovera"]),
            ("", LOS_CINCO),
        ],
    )
    def test_buscar_por_nombre(self, cliente, q, esperados):
        """[CP-1184]"""
        assert nombres(buscar(cliente, q=q, campo="nombre")) == esperados

    @pytest.mark.parametrize(
        "q, esperados",
        [
            ("30123", ["Juan Pérez"]),
            ("30.123", ["Juan Pérez"]),
            ("11222", ["Ana López", "Ricardo Lovera"]),
        ],
    )
    def test_buscar_por_dni(self, cliente, q, esperados):
        """[CP-1185]"""
        assert nombres(buscar(cliente, q=q, campo="dni")) == esperados

    @pytest.mark.parametrize(
        "parametros, esperados",
        [
            ({"estado": "Pendiente"}, ["María Gómez"]),
            ({"estado": "Activo"}, ["Carlos Benítez", "Ricardo Lovera", "Juan Pérez"]),
            ({"estado": "Inactivo"}, ["Ana López"]),
            ({"estado": "Activo", "q": "juan"}, ["Juan Pérez"]),
            ({"estado": "Pendiente", "q": "juan"}, []),
        ],
    )
    def test_filtrar_por_estado(self, cliente, parametros, esperados):
        """[CP-1186]"""
        assert nombres(buscar(cliente, **parametros)) == esperados

    def test_busqueda_sin_boton(self, cliente):
        """[CP-1187]"""
        pantalla = texto(pedir(cliente))
        assert 'placeholder="Buscar usuario"' in pantalla
        assert not re.search(r"<button\b[^>]*>\s*Buscar\s*</button>", pantalla)

        respuesta = buscar(cliente, q="juan")
        contenido = texto(respuesta)
        assert nombres(respuesta) == ["Juan Pérez"]
        assert menu(contenido) == ""
        contador = re.search(
            r"<[^>]*hx-swap-oob=\"true\"[^>]*>(?:(?!</).)*1 usuario", contenido, re.S
        )
        assert contador is not None

    def test_busqueda_con_datos_alterados(self, cliente):
        """[CP-1188]"""
        assert nombres(buscar(cliente, q="jua\x00n")) == LOS_CINCO
        assert nombres(buscar(cliente, q="juan", campo="otro")) == ["Juan Pérez"]
        assert nombres(buscar(cliente, estado="Borrado")) == LOS_CINCO

        for _ in range(16):
            crear_usuario(nombre_usuario="Rodolfo")
        respuesta = pedir(cliente, q="rodolfo", campo="nombre", estado="Activo", otro="1")
        assert len(respuesta.context["usuarios"]) == 15
        enlaces = re.findall(r'href="([^"]*page=2[^"]*)"', texto(respuesta))
        assert enlaces
        for enlace in enlaces:
            enlace = enlace.replace("&amp;", "&")
            assert "q=rodolfo" in enlace
            assert "campo=nombre" in enlace
            assert "estado=Activo" in enlace
            assert "otro" not in enlace


@pytest.mark.django_db
class TestRolesYAcciones:
    def test_ver_los_roles_del_usuario(self, cliente, usuarios):
        """[CP-1190]"""
        juan = texto(ver_roles(cliente, usuarios["juan"].pk))
        orden = [
            juan.index(parte)
            for parte in (
                "Cajero",
                "Registra y cobra ventas.",
                "Encargado de depósito",
                "Controla el stock.",
            )
        ]
        assert orden == sorted(orden)
        assert "Cerrar" in juan

        assert SIN_ROLES in texto(ver_roles(cliente, usuarios["carlos"].pk))
        assert NO_EXISTE in texto(ver_roles(cliente, 999999))


def botones_del_estado(contenido):
    """Los botones de opción del estado: (valor, rótulo, marcado), en orden."""
    return [
        (valor, rotulo.strip(), "checked" in etiqueta)
        for etiqueta, valor, rotulo in re.findall(
            r'(<input\b[^>]*type="radio"[^>]*name="estado"[^>]*value="([^"]*)"[^>]*>).*?'
            r'<span class="texto">(.*?)</span>',
            contenido,
            re.S,
        )
    ]


# ############################################################################
# 21. EL FILTRO DE ESTADO CON BOTONES — D-1007
# ############################################################################


@pytest.mark.django_db
class TestElFiltroDeEstadoConBotones:
    def test_los_botones_del_filtro_de_estado(self, cliente):
        """[CP-1870]"""
        contenido = texto(pedir(cliente))

        assert not re.search(r'<select\b[^>]*name="estado"', contenido)
        assert re.search(r'<select\b[^>]*name="campo"', contenido)
        assert re.search(r"<button\b[^>]*>\s*Limpiar filtros\s*</button>", contenido)
        assert botones_del_estado(contenido) == [
            ("", "Todos", True),
            ("Pendiente", "Pendientes", False),
            ("Activo", "Activos", False),
            ("Inactivo", "Inactivos", False),
        ]
        assert contenido.index('name="campo"') < contenido.index('type="radio"')

        filtrada = pedir(cliente, estado="Pendiente")
        marcados = [v for v, _, marcado in botones_del_estado(texto(filtrada)) if marcado]
        assert marcados == ["Pendiente"]
        assert nombres(filtrada) == ["María Gómez"]
