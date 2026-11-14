"""
Pruebas de la pantalla de roles (paso 2 del módulo de roles, hecho junto con el
paso 5 de usuarios) — Gestión Gama.

Pruebas de integración: piden la pantalla con el cliente de pruebas de Django,
como lo haría el navegador (la búsqueda, como la pide HTMX), y verifican lo que
recibe el gerente.

Fuentes: CU-75, RF-21 y las decisiones del autor D-550 a D-558
(docs/Roles/pruebas/PRUEBAS_roles_pantallas.md, revisadas el 10/11/2026), con
D-573, D-575, D-579 y D-609.

Del código existente se toman solo los nombres de las URL del inicio de sesión,
de clientes y de la pantalla de usuarios, la señal de los anuncios, el modelo
de roles y el ayudante de los usuarios. Los nombres nuevos son los aprobados:
la dirección roles:roles, los parámetros q y page, y los datos roles y
total_resultados.
"""

import re

import pytest
from django.urls import reverse

from apps.comun.operaciones import operacion_realizada
from apps.roles.models import Permiso, Rol
from apps.usuarios.tests.ayudantes import crear_usuario

URL_ROLES = "roles:roles"
URL_USUARIOS = "usuarios:usuarios"
URL_LOGIN = "usuarios:login"
URL_CLIENTES = "clientes:clientes"

SIN_ACCESO = "No tiene acceso a los roles."
SIN_RESULTADOS = "No se encontraron roles."
LOS_CUATRO = ["Cajero", "Empleado", "Encargado de depósito", "Gerente"]


# ---------------------------------------------------------------------------- ayudas


def pedir(client, **parametros):
    return client.get(reverse(URL_ROLES), parametros)


def buscar(client, **parametros):
    """Busca desde la pantalla, como lo hace HTMX."""
    return client.get(reverse(URL_ROLES), parametros, HTTP_HX_REQUEST="true")


def texto(respuesta):
    return respuesta.content.decode()


def nombres(respuesta):
    """Los roles de la página, en el orden en que se muestran."""
    return [rol.nombre_rol for rol in respuesta.context["roles"]]


def fila(contenido, nombre):
    """El HTML de la fila del rol en la tabla: desde su nombre hasta el final de la fila."""
    tabla = contenido.index("<tbody")
    inicio = tabla + re.search(rf">\s*{re.escape(nombre)}\s*<", contenido[tabla:]).start()
    return contenido[inicio : contenido.index("</tr>", inicio)]


def sin_menu(contenido):
    """La página sin el menú lateral: lo propio de la pantalla (por ejemplo, las pestañas)."""
    return re.sub(r"<aside\b.*?</aside>", "", contenido, flags=re.S)


def menu(contenido):
    encontrado = re.search(r"<aside\b.*?</aside>", contenido, re.S)
    return encontrado.group(0) if encontrado else ""


def boton_usuarios(contenido):
    """El enlace "Usuarios" del menú lateral, o None si no está."""
    for enlace in re.findall(r"<a\b[^>]*>(?:(?!</a>).)*</a>", menu(contenido), re.S):
        if re.search(r">\s*Usuarios\s*<", enlace):
            return enlace
    return None


def un_permiso():
    return [Permiso.objects.get(nombre="ventas.ver_ventas")]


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
def gerente(db):
    return crear_usuario(roles=Rol.objects.filter(pk=1))


@pytest.fixture
def roles(db):
    """Los roles de prueba, además de Gerente y Empleado (los de la migración)."""
    Rol.crear("Cajero", "Registra y cobra ventas.", un_permiso())
    Rol.crear("Encargado de depósito", "Controla el stock.", un_permiso())
    repositor = Rol.crear("Repositor", "Repone la mercadería.", un_permiso())
    Rol.objects.filter(pk=repositor.pk).update(baja=True)


@pytest.fixture
def cliente(client, gerente, roles):
    """El navegador con la sesión del gerente."""
    client.force_login(gerente)
    return client


def catorce_roles():
    for letra in "ABCDEFGHIJKLMN":
        Rol.crear(f"Rol {letra}", f"Rol de prueba {letra}.", un_permiso())


# ############################################################################
# 1. ACCESO
# ############################################################################


@pytest.mark.django_db
class TestAcceso:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client):
        """[CP-1069]"""
        respuesta = client.get(reverse(URL_ROLES))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse(URL_LOGIN))

    def test_solo_el_gerente_entra(self, client, roles):
        """[CP-1070]"""
        empleado = crear_usuario(roles=Rol.objects.filter(pk=2))
        todos = Rol.crear("Encargado general", "Tiene todos los permisos.", Permiso.objects.all())
        con_todos = crear_usuario(roles=[todos])

        for usuario in (empleado, con_todos):
            client.force_login(usuario)
            for respuesta in (pedir(client), buscar(client, q="caj")):
                contenido = texto(respuesta)
                assert SIN_ACCESO in contenido
                assert "Cajero" not in contenido
                assert "Encargado de depósito" not in contenido

    def test_la_pestana_usuarios(self, cliente):
        """[CP-1071]"""
        pestanas = sin_menu(texto(pedir(cliente)))
        usuarios = reverse(URL_USUARIOS)
        assert re.search(
            rf'<a\b[^>]*href="{re.escape(usuarios)}"[^>]*>(?:(?!</a>).)*Usuarios', pestanas, re.S
        )

        assert cliente.get(usuarios).status_code == 200

    def test_el_boton_usuarios_del_menu(self, client, gerente):
        """[CP-1072]"""
        client.force_login(gerente)
        boton = boton_usuarios(texto(pedir(client)))
        assert boton is not None
        assert f'href="{reverse(URL_USUARIOS)}"' in boton
        assert re.search(r'class="[^"]*\bactivo\b', boton)

        client.force_login(crear_usuario(roles=Rol.objects.filter(pk=2)))
        assert boton_usuarios(texto(client.get(reverse(URL_CLIENTES)))) is None


# ############################################################################
# 2. LA PANTALLA
# ############################################################################


@pytest.mark.django_db
class TestLaPantalla:
    def test_pestanas_y_titulo(self, cliente):
        """[CP-1073]"""
        respuesta = pedir(cliente)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert "4 roles" in contenido
        pestanas = sin_menu(contenido)
        assert re.search(
            r'class="[^"]*\bactiv[a-z]*\b[^"]*"[^>]*>(?:(?!</a>).)*Roles', pestanas, re.S
        )
        assert re.search(
            rf'<a\b[^>]*href="{re.escape(reverse(URL_USUARIOS))}"[^>]*>(?:(?!</a>).)*Usuarios',
            pestanas,
            re.S,
        )

    def test_muestra_solo_los_roles_activos_ordenados_por_nombre(self, cliente):
        """[CP-1074]"""
        respuesta = pedir(cliente)

        assert nombres(respuesta) == LOS_CUATRO
        assert "Repositor" not in texto(respuesta)

    def test_datos_de_cada_rol(self, cliente):
        """[CP-1075]"""
        larga = ("Supervisa la atención y el stock del local. " * 12)[:500]
        Rol.crear("Supervisor", larga, un_permiso())

        contenido = texto(pedir(cliente))

        assert "Registra y cobra ventas." in fila(contenido, "Cajero")
        assert "Acceso total al sistema." in fila(contenido, "Gerente")
        assert larga.strip() in contenido

    def test_los_botones_de_cada_rol(self, cliente):
        """[CP-1192]"""
        contenido = texto(pedir(cliente))

        assert re.search(r">\s*Agregar rol\s*<", contenido)
        for columna in ("Nombre", "Descripción", "Permisos", "Usuarios", "Acciones"):
            assert columna in contenido, columna
        for rol in LOS_CUATRO:
            assert 'aria-label="Ver permisos"' in fila(contenido, rol), rol
            assert 'aria-label="Ver usuarios"' in fila(contenido, rol), rol
        for rol in ("Cajero", "Encargado de depósito"):
            assert 'aria-label="Modificar rol"' in fila(contenido, rol), rol
            assert 'aria-label="Dar de baja rol"' in fila(contenido, rol), rol
        assert 'aria-label="Modificar rol"' in fila(contenido, "Empleado")
        assert 'aria-label="Dar de baja rol"' not in fila(contenido, "Empleado")
        assert 'aria-label="Modificar rol"' not in fila(contenido, "Gerente")
        assert 'aria-label="Dar de baja rol"' not in fila(contenido, "Gerente")


# ############################################################################
# 3. PAGINACIÓN Y TOTAL
# ############################################################################


@pytest.mark.django_db
class TestPaginacionYTotal:
    def test_paginacion_y_total(self, client, gerente):
        """[CP-1076]"""
        catorce_roles()
        client.force_login(gerente)

        primera = pedir(client)
        segunda = pedir(client, page=2)

        assert len(primera.context["roles"]) == 15
        assert len(segunda.context["roles"]) == 1
        assert len(set(nombres(primera)) | set(nombres(segunda))) == 16
        assert primera.context["total_resultados"] == 16
        assert "16 roles" in texto(primera)

    def test_total_en_singular(self, cliente):
        """[CP-1077]"""
        for respuesta in (buscar(cliente, q="geren"), pedir(cliente, q="geren")):
            assert "1 rol" in texto(respuesta)
            assert "1 roles" not in texto(respuesta)

    def test_sin_resultados(self, cliente):
        """[CP-1078]"""
        respuesta = buscar(cliente, q="xyz")

        assert nombres(respuesta) == []
        assert respuesta.context["total_resultados"] == 0
        assert SIN_RESULTADOS in texto(respuesta)


# ############################################################################
# 4. BÚSQUEDA
# ############################################################################


@pytest.mark.django_db
class TestBusqueda:
    @pytest.mark.parametrize(
        "q, esperados",
        [
            ("caj", ["Cajero"]),
            ("ENCARGADO", ["Encargado de depósito"]),
            ("ado", ["Empleado", "Encargado de depósito"]),
            ("  geren  ", ["Gerente"]),
            ("deposito", []),
            ("depó", ["Encargado de depósito"]),
            ("repo", []),
            ("", LOS_CUATRO),
        ],
    )
    def test_buscar_por_nombre(self, cliente, q, esperados):
        """[CP-1079]"""
        assert nombres(buscar(cliente, q=q)) == esperados

    def test_busqueda_sin_boton(self, cliente):
        """[CP-1080]"""
        pantalla = texto(pedir(cliente))
        assert re.search(r"<input\b[^>]*name=\"q\"", pantalla)
        assert not re.search(r"<button\b[^>]*>\s*Buscar\s*</button>", pantalla)

        respuesta = buscar(cliente, q="caj")
        contenido = texto(respuesta)
        assert nombres(respuesta) == ["Cajero"]
        assert menu(contenido) == ""
        assert re.search(r"<[^>]*hx-swap-oob=\"true\"[^>]*>(?:(?!</).)*1 rol", contenido, re.S)

    def test_las_consultas_no_se_anuncian(self, cliente, anuncios):
        """[CP-1081]"""
        pedir(cliente)
        buscar(cliente, q="caj")

        assert anuncios == []

    def test_busqueda_con_datos_alterados(self, client, gerente, roles):
        """[CP-1082]"""
        client.force_login(gerente)
        assert nombres(buscar(client, q="caj\x00ero")) == LOS_CUATRO

        for letra in "ABCDEFGHIJKLMNOP":
            Rol.crear(f"Rol {letra}", f"Rol de prueba {letra}.", un_permiso())
        respuesta = pedir(client, q="rol", otro="1")

        assert len(respuesta.context["roles"]) == 15
        enlaces = re.findall(r'href="([^"]*page=2[^"]*)"', texto(respuesta))
        assert enlaces
        for enlace in enlaces:
            enlace = enlace.replace("&amp;", "&")
            assert "q=rol" in enlace
            assert "otro" not in enlace
