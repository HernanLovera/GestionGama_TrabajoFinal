"""
Pruebas de la pantalla de proveedores: la lista, la búsqueda por nombre, las
pestañas y los botones (CU-31, RF-09) — Gestión Gama.

Pruebas de integración: cada una pide la pantalla con el cliente de pruebas de
Django, como lo haría el navegador, y verifica lo que recibe el usuario (la
página) y la lista de proveedores que la pantalla muestra.

Fuentes: CU-31, RF-09, RF-20, RF-21, la imagen de la pantalla aportada por el
autor y las decisiones del autor D-798 a D-808.

Los nombres de la URL (proveedores:proveedores, y las de las otras dos
pestañas), del parámetro de la búsqueda (q) y de la página (page) y de los
datos que la pantalla entrega a la plantilla (proveedores, total_resultados)
son los de D-808. Las pestañas de las consultas de disponibilidad y del gráfico
de precios llevan a pantallas de los pasos 7 y 12: sus casos fallan hasta
entonces (D-799).

Los permisos no se simulan: se usan usuarios con distintos roles. El empleado
tiene el permiso de ver los proveedores; "cajero" representa un rol sin ese
permiso. Los proveedores se crean con las operaciones del modelo.

Las secciones 51 y 53 (CU-37, D-985 a D-987): la ventana de los pendientes
del proveedor y su recorrido completo. Las consultas se guardan directamente
en la base, como en las pruebas del modelo, y los pedidos también: el punto de
contacto con pedidos no se simula (D-1027 a D-1029).
"""

import html
import re
from datetime import timedelta
from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.pedidos.models import Pedido
from apps.pedidos.tests.conftest import RECIBIDO, guardar_pedido
from apps.proveedores.models import Consulta, Proveedor, RespuestaProveedor
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

from .conftest import en_hora
from .test_models import martillo_y_clavos  # noqa: F401 (fixture)

URL = "proveedores:proveedores"
URL_CONSULTAS = "proveedores:consultas"
URL_GRAFICO = "proveedores:grafico"
URL_PENDIENTES = "proveedores:pendientes_proveedor"
URL_VER_CONSULTA = "proveedores:ver_consulta"
URL_VER_PEDIDO = "pedidos:ver_pedido"


# ---------------------------------------------------------------------------- ayudas


def pedir(cliente, **parametros):
    """La pantalla completa, como al entrar desde el menú."""
    return cliente.get(reverse(URL), parametros)


def buscar(cliente, **parametros):
    """Solo la tabla, como al buscar desde la pantalla (pedido de HTMX)."""
    return cliente.get(reverse(URL), parametros, HTTP_HX_REQUEST="true")


def pagina(respuesta):
    """El HTML que recibe el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def sin_menu(contenido):
    """La página sin el menú lateral: lo propio de la pantalla."""
    return re.sub(r"<aside\b.*?</aside>", "", contenido, flags=re.S)


def menu(contenido):
    """El menú lateral de la página."""
    encontrado = re.search(r"<aside\b.*?</aside>", contenido, re.S)
    return encontrado.group(0) if encontrado else ""


def nombres(respuesta):
    """Los nombres de los proveedores que muestra la pantalla (la página actual), en orden."""
    return [proveedor.nombre_proveedor for proveedor in respuesta.context["proveedores"]]


def pestana(contenido, url, rotulo):
    """La pestaña (el enlace) con esa dirección y ese rótulo, o None."""
    encontrada = re.search(
        rf'<a\b[^>]*href="{re.escape(url)}"[^>]*>\s*{re.escape(rotulo)}\s*</a>', contenido
    )
    return encontrada.group(0) if encontrada else None


def fila(contenido, correo):
    """La fila de la tabla del proveedor con ese correo (el correo solo está en su fila)."""
    return next(f for f in re.findall(r"<tr\b.*?</tr>", contenido, re.S) if correo in f)


def visible(fragmento):
    """El texto visible de un pedazo de la página, con los espacios unificados."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def registrar(nombre, correo, direccion="", telefono=""):
    return Proveedor.crear(nombre, correo, direccion, telefono)


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo. Sin contraseña: la sesión se inicia directamente."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    """Cliente de pruebas con una sesión iniciada por un empleado."""
    client.force_login(usuario)
    return client


@pytest.fixture
def cliente_sin_permiso(db):
    """Cliente de pruebas con una sesión iniciada por un rol sin el permiso de ver proveedores."""
    otro = Client()
    otro.force_login(
        crear_usuario(
            roles=[rol_sin_permiso("proveedores.ver_proveedores")],
            correo_usuario="cajero@gama.com",
        )
    )
    return otro


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def proveedores(db):
    """
    Proveedores de prueba:
      Bulonera Norte              bulonera@norte.com   (sin dirección ni teléfono)   activo
      Distribuidora Pérez S.R.L.  ventas@perez.com.ar  Av. San Martín 1234, 3874123456 activo
      Ferretera Gómez             pedidos@gomez.com    Rivadavia 88, 3758498877   dado de baja
      Pinturas del Litoral        info@litoral.com     Belgrano 50, 543758421100123  activo
    """
    gomez = registrar("Ferretera Gómez", "pedidos@gomez.com", "Rivadavia 88", "3758498877")
    registrar("Pinturas del Litoral", "info@litoral.com", "Belgrano 50", "543758421100123")
    registrar("Bulonera Norte", "bulonera@norte.com")
    registrar(
        "Distribuidora Pérez S.R.L.",
        "ventas@perez.com.ar",
        "Av. San Martín 1234",
        "3874123456",
    )
    gomez.dar_baja()


TODOS = [
    "Bulonera Norte",
    "Distribuidora Pérez S.R.L.",
    "Ferretera Gómez",
    "Pinturas del Litoral",
]


# ############################################################################
# 1. ACCESO Y BOTÓN DEL MENÚ — CU-31 (precondición), RF-20, RF-21, D-806, D-807
# ############################################################################


class TestAccesoProveedores:
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, db):
        """[CP-1439]"""
        respuesta = client.get(reverse(URL))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso_de_ver_los_proveedores(self, cliente_sin_permiso, proveedores):
        """[CP-1440]"""
        contenido = pagina(pedir(cliente_sin_permiso))

        assert "no tiene acceso" in contenido
        assert "bulonera" not in contenido and "pérez" not in contenido

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_del_menu_segun_el_permiso(self, cliente, cliente_sin_permiso, con_permiso):
        """[CP-1441] pasos 1 y 2"""
        contenido = menu(pagina(pedir(cliente if con_permiso else cliente_sin_permiso)))

        assert ('data-etiqueta="proveedores"' in contenido) is con_permiso
        if con_permiso:
            boton = re.search(r'<a [^>]*data-etiqueta="proveedores"[^>]*>', contenido).group(0)
            assert f'href="{reverse(URL)}"' in boton
            assert re.search(r'class="[^"]*\bactivo\b', boton)

    def test_el_boton_esta_en_la_seccion_operacion(self, client, db):
        """[CP-1441] paso 3"""
        client.force_login(crear_usuario(roles=Rol.objects.filter(pk=1)))  # el gerente

        contenido = menu(pagina(pedir(client)))

        operacion = contenido.index(">operacion<")
        administracion = contenido.index(">administracion<")
        boton = contenido.index('data-etiqueta="proveedores"')
        assert operacion < boton < administracion


# ############################################################################
# 2. PESTAÑAS, BARRA Y BOTONES — imagen del autor, D-798, D-799, D-803
# ############################################################################


class TestLaPantalla:
    def test_pestana_proveedores_activa(self, cliente, proveedores):
        """[CP-1442]"""
        contenido = sin_menu(pagina(pedir(cliente)))

        actual = pestana(contenido, reverse(URL), "proveedores")
        assert actual is not None
        assert re.search(r'class="[^"]*\bactiva\b', actual)
        assert 'aria-selected="true"' in actual

    def test_pestana_consultas_de_disponibilidad(self, cliente, proveedores):
        """[CP-1443]"""
        contenido = sin_menu(pagina(pedir(cliente)))

        otra = pestana(contenido, reverse(URL_CONSULTAS), "consultas de disponibilidad")
        assert otra is not None
        assert 'aria-selected="false"' in otra

    def test_pestana_grafico_de_precios(self, cliente, proveedores):
        """[CP-1444]"""
        contenido = sin_menu(pagina(pedir(cliente)))

        otra = pestana(contenido, reverse(URL_GRAFICO), "gráfico precios")
        assert otra is not None
        assert 'aria-selected="false"' in otra

    def test_barra_y_columnas(self, cliente, proveedores):
        """[CP-1445]"""
        respuesta = pedir(cliente)
        contenido = pagina(respuesta)
        visible = texto(respuesta)

        assert 'placeholder="buscar proveedor"' in contenido
        # "Consulta de disponibilidad" depende del permiso de realizar consultas (CP-1589, D-888).
        encabezado = re.search(r"<thead>.*?</thead>", contenido, re.S).group(0)
        columnas = re.findall(r"<th[^>]*>\s*(.*?)\s*</th>", encabezado, re.S)
        assert [re.sub(r"<[^>]+>|\s+", " ", c).strip() for c in columnas] == [
            "nombre",
            "correo",
            "catálogo",
            "pedidos/consultas pendientes",
            "estado",
            "acciones",
        ]
        assert "4 proveedores" in visible

    def test_botones_de_cada_proveedor(self, cliente, proveedores):
        """[CP-1446]"""
        contenido = pagina(pedir(cliente))

        activos = {
            "bulonera@norte.com": "bulonera norte",
            "ventas@perez.com.ar": "distribuidora pérez s.r.l.",
            "info@litoral.com": "pinturas del litoral",
        }
        for correo, nombre in activos.items():
            suya = fila(contenido, correo)
            assert re.search(r"<button[^>]*>.*?ver catálogo.*?</button>", suya, re.S), nombre
            # "Ver pendientes" abre la ventana de los pendientes de ese proveedor (D-985).
            boton = re.search(
                r"<button\b[^>]*>(?:(?!</button>).)*ver pendientes\s*</button>", suya, re.S
            )
            assert boton, nombre
            etiqueta = re.match(r"<button\b[^>]*>", boton.group(0)).group(0)
            proveedor = Proveedor.objects.get(correo_proveedor=correo)
            assert f'hx-get="{reverse(URL_PENDIENTES, args=[proveedor.pk])}"' in etiqueta
            assert 'hx-target="#modal-contenedor"' in etiqueta


# ############################################################################
# 3. LISTA DE PROVEEDORES — CU-31, RF-09, D-800, D-801, D-802
# ############################################################################


class TestListaProveedores:
    def test_todos_ordenados_por_nombre(self, cliente, proveedores):
        """[CP-1447]"""
        assert nombres(pedir(cliente)) == TODOS

    def test_datos_de_cada_proveedor(self, cliente, proveedores):
        """[CP-1448]"""
        contenido = pagina(pedir(cliente))

        perez = visible(fila(contenido, "ventas@perez.com.ar"))
        gomez = visible(fila(contenido, "pedidos@gomez.com"))
        assert perez.startswith("distribuidora pérez s.r.l. ventas@perez.com.ar")
        assert re.search(r"\bactivo\b", perez) and "inactivo" not in perez
        assert gomez.startswith("ferretera gómez pedidos@gomez.com")
        assert re.search(r"\binactivo\b", gomez)
        # el detalle que se despliega, con los datos tal como se guardaron
        todo = visible(contenido)
        assert "dirección av. san martín 1234 teléfono 3874123456" in todo
        assert "dirección rivadavia 88 teléfono 3758498877" in todo
        assert "dirección belgrano 50 teléfono 543758421100123" in todo

    def test_detalle_sin_direccion_ni_telefono(self, cliente, db):
        """[CP-1448] paso 2"""
        registrar("Bulonera Norte", "bulonera@norte.com")

        assert "dirección — teléfono —" in texto(pedir(cliente))

    def test_paginacion_y_total(self, cliente, db):
        """[CP-1449]"""
        letras = "ABCDEFGHIJKLMNOP"
        for letra in letras:
            registrar(f"Proveedor {letra}", f"{letra.lower()}@proveedor.com")

        primera, segunda = pedir(cliente), pedir(cliente, page=2)

        assert len(nombres(primera)) == 15
        assert len(nombres(segunda)) == 1
        assert set(nombres(primera)) | set(nombres(segunda)) == {
            f"Proveedor {letra}" for letra in letras
        }
        assert primera.context["total_resultados"] == 16
        assert "16 proveedores" in texto(primera)

    @pytest.mark.parametrize("pedido", [buscar, pedir], ids=["al_buscar", "pantalla_completa"])
    def test_total_en_singular(self, cliente, proveedores, pedido):
        """[CP-1450]"""
        contenido = texto(pedido(cliente, q="bulonera"))

        assert "1 proveedor" in contenido
        assert "1 proveedores" not in contenido

    def test_sin_resultados(self, cliente, proveedores):
        """[CP-1451]"""
        respuesta = buscar(cliente, q="xyz")

        assert nombres(respuesta) == []
        assert respuesta.context["total_resultados"] == 0
        assert "no se encontraron proveedores." in texto(respuesta)


# ############################################################################
# 4. BÚSQUEDA POR NOMBRE — CU-31, RF-09, D-804, D-805
# ############################################################################


class TestBusquedaProveedores:
    @pytest.mark.parametrize(
        "busqueda, esperados",
        [
            ("pérez", ["Distribuidora Pérez S.R.L."]),
            ("PÉREZ", ["Distribuidora Pérez S.R.L."]),  # sin distinguir mayúsculas
            ("era", ["Bulonera Norte", "Ferretera Gómez"]),  # contiene el texto, y los inactivos
            ("perez", []),  # las tildes se distinguen
            ("  pinturas  ", ["Pinturas del Litoral"]),  # sin los espacios de los extremos
            ("", TODOS),  # sin texto no restringe
        ],
    )
    def test_buscar_por_nombre(self, cliente, proveedores, busqueda, esperados):
        """[CP-1452]"""
        assert nombres(buscar(cliente, q=busqueda)) == esperados

    def test_busqueda_sin_boton(self, cliente, proveedores):
        """[CP-1453]"""
        contenido = pagina(pedir(cliente))
        respuesta = buscar(cliente, q="bulonera")

        assert 'name="q"' in contenido  # la barra de búsqueda
        assert not re.search(r"<button[^>]*>\s*buscar\s*</button>", contenido)
        assert 'data-etiqueta="proveedores"' not in pagina(respuesta)  # solo la tabla
        # el contador del encabezado, marcado para reemplazar al de la pantalla
        contador = re.search(
            r'<span [^>]*id="contador-proveedores"[^>]*>(.*?)</span>', pagina(respuesta), re.S
        )
        assert contador, "la respuesta no trae el contador del encabezado"
        assert 'hx-swap-oob="true"' in contador.group(0)
        assert contador.group(1).split() == ["1", "proveedor"]
        assert nombres(respuesta) == ["Bulonera Norte"]

    def test_las_consultas_no_se_anuncian(self, cliente, proveedores, anuncios):
        """[CP-1454]"""
        pedir(cliente)
        buscar(cliente, q="pérez")

        assert anuncios == []


# ############################################################################
# 5. DATOS ENVIADOS CONTROLADOS CON FORMULARIOS — D-805
# ############################################################################


class TestBusquedaAlterada:
    def test_una_busqueda_que_no_se_puede_validar(self, cliente, proveedores):
        """[CP-1455] paso 1"""
        respuesta = buscar(cliente, q="bulo\x00nera")

        assert respuesta.status_code == 200
        assert nombres(respuesta) == TODOS

    def test_los_enlaces_de_las_paginas_llevan_lo_validado(self, cliente, db):
        """[CP-1455] paso 2"""
        for numero in range(16):
            registrar(f"Gómez {numero:02d}", f"gomez{numero}@proveedor.com")

        respuesta = buscar(cliente, q="  gómez  ")

        assert len(nombres(respuesta)) == 15
        enlaces = [
            html.unescape(enlace)
            for enlace in re.findall(r'href="([^"]*page=2[^"]*)"', pagina(respuesta))
        ]
        assert enlaces
        for enlace in enlaces:
            assert "q=g%c3%b3mez" in enlace
            assert "+" not in enlace and "%20" not in enlace


# ############################################################################
# 6. LA DIRECCIÓN DE LA PANTALLA — D-858
# ############################################################################


class TestLaDireccionDeLaPantalla:
    def test_los_botones_de_la_busqueda_no_cambian_la_direccion(self, db):
        """[CP-1535]"""
        gerente = Client()
        gerente.force_login(crear_usuario(roles=Rol.objects.filter(pk=1)))
        contenido = pagina(gerente.get(reverse(URL)))

        formulario = re.search(r'<form\b[^>]*id="form-busqueda".*?</form>', contenido, re.S)
        assert formulario, "la pantalla no tiene el formulario de la búsqueda"
        # El formulario lleva la búsqueda a la dirección (hx-push-url="true"), y lo
        # que está adentro lo hereda: cada elemento que hace un pedido tiene que
        # decir que no cambia la dirección, o la recarga después de una operación
        # abriría su ventana como página suelta.
        adentro = formulario.group(0).split(">", 1)[1]
        pedidos = re.findall(r"<[a-z]+\b[^>]*\bhx-(?:get|post)=[^>]*>", adentro)
        assert any("proveedores/agregar/" in elemento for elemento in pedidos)
        for elemento in pedidos:
            assert 'hx-push-url="false"' in elemento, elemento


# ############################################################################
# 51 y 53. LOS PENDIENTES DEL PROVEEDOR — CU-37, RF-09, RF-10, D-985 a D-987
# ############################################################################

LISTAS = "Respuestas de consulta listas"


def pendientes(cliente, proveedor_pk):
    """El botón "Ver pendientes": la ventana de los pendientes (pedido de HTMX)."""
    return cliente.get(reverse(URL_PENDIENTES, args=[proveedor_pk]), HTTP_HX_REQUEST="true")


def responde_a_las(consulta, proveedor, precios, momento):
    """El proveedor responde por su enlace a esa hora (precio None: no disponible)."""
    from .test_models import codigo_de

    with freeze_time(momento):
        RespuestaProveedor.responder(
            codigo_de(consulta, proveedor),
            {codigo: (precio is not None, precio) for codigo, precio in precios.items()},
        )


def con_fechas(consulta, creada, **cambios):
    """Cambia en la base la creación de la consulta (vence a las 48 horas) y otros datos."""
    Consulta.objects.filter(pk=consulta.pk).update(
        fecha_hora_creacion=creada, fecha_hora_expiracion=creada + timedelta(hours=48), **cambios
    )
    consulta.refresh_from_db()
    return consulta


def en_orden(contenido, *partes):
    """Que cada parte esté en el contenido, después de la anterior."""
    desde = 0
    for parte in partes:
        posicion = contenido.find(parte, desde)
        assert posicion >= 0, f"falta (o no está en su lugar): {parte}"
        desde = posicion + len(parte)


def botones(contenido):
    """Los botones de la ventana."""
    return re.findall(r"<button\b[^>]*>.*?</button>", contenido, re.S)


def filas_de_consultas(contenido):
    """Las filas de las consultas de la ventana (las que tienen un código CON-)."""
    return [f for f in re.findall(r"<tr\b.*?</tr>", contenido, re.S) if "con-0" in f]


def filas_de_pedidos(contenido):
    """Las filas de los pedidos de la ventana (las que tienen un código PED-)."""
    return [f for f in re.findall(r"<tr\b.*?</tr>", contenido, re.S) if "ped-0" in f]


def boton_ver(fila_html):
    """La etiqueta de apertura del botón "Ver" de una fila."""
    boton = re.search(r"<button\b[^>]*>(?:(?!</button>).)*ver\s*</button>", fila_html, re.S)
    assert boton, fila_html
    return re.match(r"<button\b[^>]*>", boton.group(0)).group(0)


def tiene_cerrar(contenido):
    """La X del encabezado y el botón "Cerrar"."""
    return bool(
        re.search(r'<button\b[^>]*class="modal-cerrar"', contenido)
        and re.search(r"<button\b[^>]*>\s*cerrar\s*</button>", contenido)
    )


@pytest.fixture
def gerente_usuario(db):
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def pendientes_de_perez(gerente_usuario, perez, lopez, gomez, martillo_y_clavos):
    """
    CON-00000001 a Pérez y López, Pérez respondió el 19/11 a las 8, Pendiente;
    CON-00000002 del 16/11 a las 9, solo respondió López, Respondida;
    CON-00000003 automática del 19/11 a las 7, a Pérez sin correo y a López,
    Pendiente; CON-00000004 a Pérez, Finalizada; CON-00000005 solo a López,
    Pendiente.
    """
    from .test_models import OFERTA_LOPEZ, OFERTA_PEREZ, consulta_a

    martillo, clavos = martillo_y_clavos
    productos = [(martillo, 20), (clavos, 5)]

    segunda = con_fechas(
        consulta_a(gerente_usuario, [perez, lopez], productos, numero=2), en_hora(16, 9)
    )
    responde_a_las(segunda, lopez, OFERTA_LOPEZ, en_hora(17, 10))
    Consulta.cerrar_vencidas(ahora=en_hora(18, 10))
    segunda.refresh_from_db()
    assert segunda.estado == "Respondida"

    primera = consulta_a(gerente_usuario, [perez, lopez], productos, numero=1)
    responde_a_las(primera, perez, OFERTA_PEREZ, en_hora(19, 8))
    con_fechas(
        consulta_a(
            None, [perez, lopez], [(clavos, 10)], numero=3, sin_correo=[perez], automatica=True
        ),
        en_hora(19, 7),
    )
    finalizada = consulta_a(gerente_usuario, [perez], productos, numero=4)
    Consulta.objects.filter(pk=finalizada.pk).update(estado="Finalizada")
    consulta_a(gerente_usuario, [lopez], productos, numero=5)
    return {c.cod_consulta: c for c in Consulta.objects.all()}


# ---------------------------------------------------------------------------- 51. los pendientes


class TestLosPendientesDelProveedor:
    def test_los_pendientes_del_proveedor(
        self, cliente, usuario, perez, pendientes_de_perez, anuncios
    ):
        """[CP-1814]"""
        with freeze_time(en_hora(19, 9)):
            cliente.force_login(usuario)
            respuesta = pendientes(cliente, perez.pk)

        contenido = pagina(respuesta)
        visto = texto(respuesta)
        assert "pendientes de distribuidora pérez s.r.l." in visto
        en_orden(visto, "consultas de disponibilidad pendientes", "pedidos pendientes")
        encabezado = re.search(r"<thead>.*?</thead>", contenido, re.S).group(0)
        columnas = [visible(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", encabezado, re.S)]
        assert columnas[:4] == ["código", "fecha", "estado", "su respuesta"]
        filas = filas_de_consultas(contenido)
        assert [visible(f) for f in filas] == [
            "con-00000001 18/11/2026 10:30 pendiente respondió el 19/11/2026 a las 08:00 ver",
            "con-00000002 16/11/2026 09:00 respondida sin responder ver",
            "con-00000003 19/11/2026 07:00 pendiente no se le pudo enviar el correo ver",
        ]
        for fila_html, codigo in zip(filas, ["CON-00000001", "CON-00000002", "CON-00000003"]):
            boton = re.search(r"<button\b[^>]*>(?:(?!</button>).)*ver\s*</button>", fila_html, re.S)
            assert boton, codigo
            etiqueta = re.match(r"<button\b[^>]*>", boton.group(0)).group(0)
            consulta = pendientes_de_perez[codigo]
            assert f'hx-get="{reverse(URL_VER_CONSULTA, args=[consulta.pk])}"' in etiqueta
            assert 'hx-target="#modal-contenedor"' in etiqueta
        assert "con-00000004" not in contenido and "con-00000005" not in contenido
        en_orden(visto, "pedidos pendientes", "no hay pedidos pendientes.")
        assert tiene_cerrar(contenido)
        assert anuncios == []

    def test_con_pedidos_pendientes(
        self, cliente, gerente_usuario, perez, lopez, martillo_y_clavos
    ):
        """[CP-1815]"""
        martillo, clavos = martillo_y_clavos
        guardar_pedido(
            perez,
            gerente_usuario,
            [(clavos, 5, Decimal("6000.00"))],
            numero=3,
            fecha_hora_creacion=en_hora(19, 8, 15),
        )
        guardar_pedido(
            perez,
            gerente_usuario,
            [(martillo, 20, Decimal("190000.00"))],
            numero=1,
            fecha_hora_creacion=en_hora(18, 10, 30),
        )
        guardar_pedido(
            perez, gerente_usuario, [(martillo, 20, Decimal("190000.00"))], numero=2, **RECIBIDO
        )
        guardar_pedido(lopez, gerente_usuario, [(martillo, 20, Decimal("190000.00"))], numero=4)

        # Paso 1: la ventana de los pendientes de Pérez.
        respuesta = pendientes(cliente, perez.pk)
        contenido = pagina(respuesta)
        visto = texto(respuesta)
        tabla = contenido[contenido.index("pedidos pendientes</h3>") :]
        encabezado = re.search(r"<thead>.*?</thead>", tabla, re.S).group(0)
        columnas = [visible(c) for c in re.findall(r"<th[^>]*>(.*?)</th>", encabezado, re.S)]
        assert columnas == ["código", "fecha y hora de creación", "estado", ""]
        filas = filas_de_pedidos(contenido)
        assert [visible(f) for f in filas] == [
            "ped-00000001 18/11/2026 10:30 pendiente ver",
            "ped-00000003 19/11/2026 08:15 pendiente ver",
        ]
        for fila_html, codigo in zip(filas, ["PED-00000001", "PED-00000003"]):
            etiqueta = boton_ver(fila_html)
            pedido = Pedido.objects.get(cod_pedido=codigo)
            assert f'hx-get="{reverse(URL_VER_PEDIDO, args=[pedido.pk])}"' in etiqueta, codigo
            assert 'hx-target="#modal-contenedor"' in etiqueta
        assert "ped-00000002" not in contenido and "ped-00000004" not in contenido
        assert "no hay pedidos pendientes." not in visto
        assert "confirmar llegada" not in visto and "rechazar pedido" not in visto
        assert "no hay consultas de disponibilidad pendientes." in visto

        # Paso 2: "Ver" de PED-00000001.
        direccion = re.search(r'hx-get="([^"]+)"', boton_ver(filas[0])).group(1)
        ventana = texto(cliente.get(direccion, HTTP_HX_REQUEST="true"))
        assert "pedido ped-00000001" in ventana
        assert "proveedor: distribuidora pérez s.r.l." in ventana
        assert "martillo carpintero (mar001) 20 " in ventana

    def test_sin_nada_pendiente(
        self, cliente, gerente_usuario, perez, lopez, gomez, martillo_y_clavos
    ):
        """[CP-1816]"""
        from .test_models import consulta_a

        martillo, _ = martillo_y_clavos
        consulta_a(gerente_usuario, [lopez], [(martillo, 20)])

        del_activo = texto(pendientes(cliente, perez.pk))
        del_dado_de_baja = texto(pendientes(cliente, gomez.pk))

        for visto in (del_activo, del_dado_de_baja):
            assert "no hay consultas de disponibilidad pendientes." in visto
            assert "no hay pedidos pendientes." in visto
        assert "pendientes de ferretera gómez" in del_dado_de_baja

    def test_la_ventana_cierra_las_vencidas(
        self, cliente, usuario, gerente_usuario, perez, lopez, martillo_y_clavos, anuncios
    ):
        """[CP-1817]"""
        from .test_models import OFERTA_PEREZ, consulta_a

        martillo, clavos = martillo_y_clavos
        consulta = con_fechas(
            consulta_a(gerente_usuario, [perez, lopez], [(martillo, 20), (clavos, 5)]),
            en_hora(17, 8),
        )
        responde_a_las(consulta, perez, OFERTA_PEREZ, en_hora(18, 10))

        with freeze_time(en_hora(19, 9)):
            cliente.force_login(usuario)
            contenido = pagina(pendientes(cliente, perez.pk))

        assert [visible(f) for f in filas_de_consultas(contenido)] == [
            "con-00000001 17/11/2026 08:00 respondida respondió el 18/11/2026 a las 10:00 ver"
        ]
        assert LISTAS in [a["operacion"] for a in anuncios]

    def test_lo_que_no_se_puede_ver(self, cliente, cliente_sin_permiso, perez):
        """[CP-1818]"""
        sin_permiso = texto(pendientes(cliente_sin_permiso, perez.pk))
        sin_sesion = Client().get(reverse(URL_PENDIENTES, args=[perez.pk]))
        inexistente = texto(pendientes(cliente, 999999))

        assert "no tiene acceso a los proveedores." in sin_permiso
        assert "distribuidora pérez" not in sin_permiso
        assert sin_sesion.url.startswith(reverse("usuarios:login"))
        assert "el proveedor no existe." in inexistente

    def test_ver_un_pedido_sin_el_permiso_de_ver_pedidos(
        self, gerente_usuario, perez, lopez, martillo_y_clavos
    ):
        """[CP-1922]"""
        martillo, _ = martillo_y_clavos
        pedido = guardar_pedido(
            perez,
            gerente_usuario,
            [(martillo, 20, Decimal("190000.00"))],
            numero=1,
            fecha_hora_creacion=en_hora(18, 10, 30),
        )
        cajero = Client()
        cajero.force_login(
            crear_usuario(
                roles=[rol_sin_permiso("pedidos.ver_pedidos")], correo_usuario="cajero@gama.com"
            )
        )

        # Paso 1: el cajero ve la fila del pedido, con "Ver".
        filas = filas_de_pedidos(pagina(pendientes(cajero, perez.pk)))
        assert [visible(f) for f in filas] == ["ped-00000001 18/11/2026 10:30 pendiente ver"]
        etiqueta = boton_ver(filas[0])
        assert f'hx-get="{reverse(URL_VER_PEDIDO, args=[pedido.pk])}"' in etiqueta

        # Paso 2: "Ver" abre la ventana de aviso, sin los datos del pedido.
        visto = texto(cajero.get(reverse(URL_VER_PEDIDO, args=[pedido.pk]), HTTP_HX_REQUEST="true"))
        assert "no tiene acceso a los pedidos." in visto
        assert "martillo carpintero" not in visto


# ---------------------------------------------------------------------------- 53. el recorrido


class TestElRecorridoDeLosPendientes:
    def test_recorrido_completo_de_los_pendientes_de_un_proveedor(
        self,
        cliente,
        usuario,
        gerente_usuario,
        perez,
        lopez,
        martillo_y_clavos,
        settings,
        django_capture_on_commit_callbacks,
    ):
        """[CP-1823]"""
        from django.core import mail

        from .test_vistas_consulta_manual import ENLACE
        from .test_vistas_consulta_manual import URL_CONFIRMAR as URL_CONFIRMAR_CONSULTA
        from .test_vistas_consulta_manual import URL_NUEVA as URL_NUEVA_CONSULTA
        from .test_vistas_consulta_manual import URL_PRODUCTOS
        from .test_vistas_consulta_manual import aplicar as aplicar_consulta
        from .test_vistas_consulta_manual import datos as datos_consulta_manual
        from .test_vistas_consulta_manual import pedido
        from .test_vistas_respuesta import URL_APLICAR as URL_APLICAR_RESPUESTA
        from .test_vistas_respuesta import datos as datos_respuesta

        settings.URL_DEL_SISTEMA = "http://gama.prueba"
        mail.outbox.clear()
        martillo, _ = martillo_y_clavos
        guardar_pedido(
            perez,
            gerente_usuario,
            [(martillo, 20, Decimal("190000.00"))],
            numero=1,
            fecha_hora_creacion=en_hora(18, 11),
        )
        gerente = Client()
        lista = datos_consulta_manual([perez, lopez], [(martillo, 20)])

        # Paso 1: el gerente hace la consulta por sus ventanas.
        with freeze_time(en_hora(18, 10, 30)):
            gerente.force_login(gerente_usuario)
            pedido(gerente, URL_NUEVA_CONSULTA)
            pedido(gerente, URL_PRODUCTOS, datos_consulta_manual([perez, lopez]))
            pedido(gerente, URL_CONFIRMAR_CONSULTA, lista)
            with django_capture_on_commit_callbacks(execute=True):
                aplicar_consulta(gerente, lista)

        # Paso 2: Pérez responde por el enlace de su correo.
        enlace = next(
            ENLACE.search(c.body).group(1)
            for c in mail.outbox
            if c.to == ["ventas@perez.com.ar"]
            and c.subject.startswith("Consulta de disponibilidad")
        )
        with freeze_time(en_hora(19, 9)), django_capture_on_commit_callbacks(execute=True):
            Client().post(
                reverse(URL_APLICAR_RESPUESTA, args=[enlace]),
                datos_respuesta({"MAR001": "si"}, {"MAR001": "1500.00"}),
                HTTP_HX_REQUEST="true",
            )

        # Paso 3: el empleado abre la pantalla de proveedores y toca "Ver pendientes" de Pérez.
        with freeze_time(en_hora(19, 9, 10)):
            cliente.force_login(usuario)
            boton = re.search(
                r"<button\b[^>]*>(?:(?!</button>).)*ver pendientes\s*</button>",
                fila(pagina(pedir(cliente)), "ventas@perez.com.ar"),
                re.S,
            )
            ver_pendientes = re.search(r'hx-get="([^"]+)"', boton.group(0)).group(1)
            ventana = cliente.get(ver_pendientes, HTTP_HX_REQUEST="true")
            filas = filas_de_consultas(pagina(ventana))
            assert [visible(f) for f in filas] == [
                "con-00000001 18/11/2026 10:30 pendiente respondió el 19/11/2026 a las 09:00 ver"
            ]
            assert [visible(f) for f in filas_de_pedidos(pagina(ventana))] == [
                "ped-00000001 18/11/2026 11:00 pendiente ver"
            ]

            # Paso 4: toca "Ver" de la consulta.
            direccion = re.search(r'hx-get="([^"]+)"', filas[0]).group(1)
            consulta = texto(cliente.get(direccion, HTTP_HX_REQUEST="true"))

            # Paso 5: vuelve a tocar "Ver pendientes" de Pérez y toca "Ver" del pedido.
            ventana = cliente.get(ver_pendientes, HTTP_HX_REQUEST="true")
            ver = re.search(r'hx-get="([^"]+)"', boton_ver(filas_de_pedidos(pagina(ventana))[0]))
            del_pedido = texto(cliente.get(ver.group(1), HTTP_HX_REQUEST="true"))

        assert "consulta con-00000001" in consulta
        en_orden(
            consulta,
            "distribuidora pérez s.r.l. respondió el 19/11/2026 a las 09:00",
            "lópez herramientas sin responder",
        )
        assert "pedido ped-00000001" in del_pedido
        assert "martillo carpintero (mar001) 20 " in del_pedido
