"""
Pruebas del pedido desde una consulta de disponibilidad: el botón "Realizar
pedido" del análisis, la ventana con los productos de la consulta fijos y el
buscador del catálogo, la confirmación, cancelar, el registro con el correo y
sus fallas, y el pedido que se muestra en la consulta (CU-34 secuencia
alternativa 3, CU-101, CU-41, RF-22, RF-23) — Gestión Gama.

Pruebas de integración: cada una usa las ventanas con el cliente de pruebas de
Django, como lo haría el navegador (pedidos de HTMX), y verifica lo que recibe
el usuario, lo que queda registrado, el correo que sale y lo que se anuncia,
como las de crear un pedido a mano.

Fuentes: CU-34, CU-101, CU-41, RF-20, RF-22, RF-23 y las decisiones del autor
D-1030 a D-1035. Los permisos no se simulan: el empleado tiene los permisos de
pedidos y de proveedores; el "Cajero", los del empleado menos el de realizar
pedidos. Los catálogos y las consultas se guardan directamente en la base. Son
las 10:00 del 20/11/2026: las sesiones se inician a esa hora.
"""

import html
import re
from decimal import Decimal

import pytest
from django.core import mail
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.comun.operaciones import operacion_realizada
from apps.pedidos.models import ItemPedido, Pedido
from apps.proveedores.models import ItemCatalogoPrecios
from apps.proveedores.tests.test_vistas_consulta_manual import EnvioQueFallaPara
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

from .conftest import en_hora

URL_VENTANA = "pedidos:pedido_desde_consulta"  # "Realizar pedido" del análisis
URL_BUSCAR = "pedidos:buscar_producto_pedido_consulta"  # las sugerencias
URL_AGREGAR = "pedidos:agregar_producto_pedido_consulta"  # elegir una sugerencia
URL_CONFIRMAR = "pedidos:confirmar_pedido_consulta"  # "Aceptar" de la ventana
URL_VOLVER = "pedidos:volver_pedido_consulta"  # volver a la ventana con todo lo cargado
URL_CANCELAR = "pedidos:cancelar_pedido_consulta"  # "Cancelar" de la ventana: la pregunta
URL_APLICAR = "pedidos:aplicar_pedido_consulta"  # "Confirmar"
URL_PEDIDOS = "pedidos:pedidos"
URL_VER_PEDIDO = "pedidos:ver_pedido"
URL_CONSULTAS = "proveedores:consultas"
URL_RESPUESTAS = "proveedores:respuestas_consulta"  # el análisis
URL_VER_CONSULTA = "proveedores:ver_consulta"

AHORA = en_hora(20, 10)
SIN_ACCESO = "no tiene acceso para realizar pedidos."
NO_RESPONDIDA = "ya no se puede realizar un pedido de esta consulta: su estado ya no es respondida."
SIN_OFERTA = "ese proveedor no tiene productos disponibles en esta consulta."
CATALOGO_CAMBIO = "el catálogo del proveedor cambió: revise el pedido."
EXITO = "pedido ped-00000001 realizado con éxito."
FALLA_CORREO = "no se pudo enviar el correo al proveedor. intente nuevamente."
PREGUNTA_CANCELAR = (
    "¿está seguro de que quiere cancelar el pedido? se perderán los productos cargados."
)
PEDIDO_REALIZADO = "pedido realizado: ped-00000001"

TODAS = [URL_VENTANA, URL_BUSCAR, URL_AGREGAR, URL_CONFIRMAR, URL_VOLVER, URL_CANCELAR]
TODAS += [URL_APLICAR]

MARTILLO = ("martillo carpintero", "mar001", "stanley", "stht", "mediano", "$ 1.400,00")
PINTURA = ("pintura látex interior 4 l", "pin001", "stanley", "stht", "mediano", "$ 2.000,00")
CLAVOS = ("caja de clavos 2 pulgadas", "clv001", "stanley", "stht", "mediano", "$ 1.200,00")
# Las dos filas de la consulta: la cantidad consultada, fija y sin quitar.
DE_LA_CONSULTA = [MARTILLO + ("20", False, False), PINTURA + ("3", False, False)]


# ---------------------------------------------------------------------------- ayudas


def pagina(respuesta):
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def visible(fragmento):
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def texto(respuesta):
    return visible(pagina(respuesta))


def pedido(cliente, url, respuesta, datos=None):
    """
    Un pedido de HTMX a una ventana del paso, de la respuesta del proveedor
    (o de su número): GET para abrir la ventana o buscar, POST para lo demás.
    """
    destino = reverse(url, args=[getattr(respuesta, "pk", respuesta)])
    if url in (URL_VENTANA, URL_BUSCAR):
        return cliente.get(destino, datos or {}, HTTP_HX_REQUEST="true")
    return cliente.post(destino, datos or {}, HTTP_HX_REQUEST="true")


def datos(agregados=(), precios=False, **extra):
    """
    Lo que envía la ventana: las filas del catálogo agregadas, con sus
    cantidades (en el orden de la tabla) y, desde la confirmación, el precio
    mostrado de cada una. Los productos de la consulta no viajan: salen de la
    respuesta.
    """
    enviados = {
        "filas": [fila.pk for fila, _ in agregados],
        "cantidades": [cantidad for _, cantidad in agregados],
    }
    if precios:
        enviados["precios"] = [str(fila.precio_compra) for fila, _ in agregados]
    enviados.update(extra)
    return enviados


def ocultos(respuesta):
    """Los campos ocultos de la respuesta (sin el CSRF), como listas por nombre."""
    encontrados = {}
    for nombre, valor in re.findall(
        r'<input type="hidden" name="([^"]+)" value="([^"]*)"', respuesta.content.decode()
    ):
        if nombre != "csrfmiddlewaretoken":
            encontrados.setdefault(nombre, []).append(html.unescape(valor))
    return encontrados


def tabla(respuesta):
    """
    Las filas de la tabla de productos: nombre, código, marca, modelo, tamaño,
    precio, la cantidad (la escrita o la fija), si se puede escribir y si se
    puede quitar.
    """
    resultado = []
    for fila in re.findall(r"<tr\b.*?</tr>", pagina(respuesta), re.S):
        if "<td" not in fila or "$ " not in fila:
            continue
        celdas = [visible(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S)]
        campo = re.search(r'name="cantidades"[^>]*value="([^"]*)"', fila)
        cantidad = html.unescape(campo.group(1)) if campo else celdas[6]
        quitar = 'aria-label="quitar ' in fila
        resultado.append(tuple(celdas[:6]) + (cantidad, campo is not None, quitar))
    return resultado


def fila_de(respuesta, codigo):
    """La fila de la tabla del producto con ese código del sistema."""
    return next(
        f
        for f in re.findall(r"<tr\b.*?</tr>", pagina(respuesta), re.S)
        if f">{codigo.lower()}<" in f.replace(" ", "")
    )


def sugeridos(respuesta):
    return [
        visible(boton)
        for boton in re.findall(
            r'<button\b[^>]*class="sugerencia-item".*?</button>', pagina(respuesta), re.S
        )
    ]


def boton(fragmento, rotulo):
    """La etiqueta de apertura del botón con ese rótulo, o None."""
    for encontrado in re.finditer(r"(<button\b[^>]*>)(.*?)</button>", fragmento, re.S):
        if visible(encontrado.group(2)) == rotulo:
            return encontrado.group(1)
    return None


def direccion(etiqueta):
    """La dirección que pide un botón (hx-get o hx-post)."""
    return html.unescape(re.search(r'hx-(?:get|post)="([^"]+)"', etiqueta).group(1))


def ofertas(respuesta):
    """Las filas de las ofertas del análisis, en su orden."""
    return re.findall(r'<tr\b[^>]*class="[^"]*fila-oferta[^"]*".*?</tr>', pagina(respuesta), re.S)


def en_orden(contenido, *partes):
    """Que cada parte esté en el contenido, después de la anterior."""
    desde = 0
    for parte in partes:
        posicion = contenido.find(parte, desde)
        assert posicion >= 0, f"falta (o no está en su lugar): {parte}"
        desde = posicion + len(parte)


def es_aviso(respuesta, mensaje):
    """La ventana de aviso, que solo informa y se cierra."""
    return mensaje in texto(respuesta) and "<form" not in pagina(respuesta)


def nada_registrado():
    return Pedido.objects.count() == 0 and ItemPedido.objects.count() == 0


def estado_de(consulta):
    consulta.refresh_from_db()
    return consulta.estado


def sesion(usuario):
    navegador = Client()
    navegador.force_login(usuario)
    return navegador


def analisis(cliente, consulta):
    """El botón "Ver" de la respuesta de la consulta: la ventana del análisis."""
    return cliente.get(reverse(URL_RESPUESTAS, args=[consulta.pk]), HTTP_HX_REQUEST="true")


def ver_consulta(cliente, consulta):
    """El botón "Ver consulta": la ventana de la consulta."""
    return cliente.get(reverse(URL_VER_CONSULTA, args=[consulta.pk]), HTTP_HX_REQUEST="true")


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def a_las_diez():
    """
    Las 10:00 del 20/11/2026, antes de que venza CON-00000001 (a las 10:30):
    las sesiones se inician a esa hora (con la hora real, vencerían por
    inactividad).
    """
    with freeze_time(AHORA):
        yield


@pytest.fixture
def usuario_empleado(db):
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def empleado(usuario_empleado):
    """El empleado: tiene los permisos de pedidos y de proveedores."""
    return sesion(usuario_empleado)


@pytest.fixture
def cajero(db):
    """Un rol con los permisos del empleado, menos el de realizar pedidos."""
    rol = rol_sin_permiso("pedidos.realizar_pedido")
    return sesion(crear_usuario(roles=[rol], correo_usuario="cajero@gama.com"))


@pytest.fixture
def envio(settings):
    """El correo de las pruebas: en memoria, con las fallas que se le pidan."""
    EnvioQueFallaPara.FALLAN = set()
    settings.EMAIL_BACKEND = f"{EnvioQueFallaPara.__module__}.EnvioQueFallaPara"
    return EnvioQueFallaPara


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def de_perez(consultas):
    """La respuesta de Pérez a CON-00000001."""
    return consultas["respuestas"]["perez"]


@pytest.fixture
def clavos(consultas):
    """LT-02 (CLV001) del catálogo de Pérez, agregada con 10."""
    return [(consultas["filas"]["LT-02"], "10")]


# ############################################################################
# 13. REALIZAR UN PEDIDO DESDE UNA CONSULTA — CU-34 secuencia alternativa 3,
#     D-1030 a D-1035
# ############################################################################


class TestElBotonDelAnalisis:
    def test_el_boton_de_cada_oferta(self, empleado, cajero, consultas):
        """[CP-1930]"""
        respuestas = consultas["respuestas"]

        # Paso 1: Pérez (mejor oferta) y López, cada uno con su botón.
        respuesta = analisis(empleado, consultas["primera"])
        filas = ofertas(respuesta)
        assert [
            [visible(c) for c in re.findall(r"<td\b[^>]*>(.*?)</td>", f, re.S)][:3] for f in filas
        ] == [
            ["distribuidora pérez s.r.l. mejor oferta", "2 de 3", "$ 34.000,00"],
            ["lópez herramientas", "2 de 3", "$ 36.500,00"],
        ]
        for fila, de_quien in zip(filas, ("perez", "lopez")):
            etiqueta = boton(fila, "realizar pedido")
            assert etiqueta, de_quien
            assert direccion(etiqueta) == reverse(URL_VENTANA, args=[respuestas[de_quien].pk])
            assert 'hx-target="#modal-contenedor"' in etiqueta
            # Tocarlo no despliega el detalle de la fila.
            assert "event.stoppropagation()" in etiqueta
        assert "sin oferta: sosa herramientas" in texto(respuesta)
        assert texto(respuesta).count("realizar pedido") == 2

        # Paso 2: el cajero no tiene el permiso.
        assert "realizar pedido" not in texto(analisis(cajero, consultas["primera"]))

        # Paso 3: una consulta finalizada, sin pedido.
        finalizada = texto(analisis(empleado, consultas["segunda"]))
        assert "realizar pedido" not in finalizada
        assert "pedido realizado" not in finalizada


class TestLaVentana:
    def test_la_ventana_con_los_productos_de_la_consulta(self, empleado, de_perez):
        """[CP-1931]"""
        respuesta = pedido(empleado, URL_VENTANA, de_perez)
        contenido = pagina(respuesta)
        visto = texto(respuesta)

        en_orden(
            visto,
            "realizar pedido",
            "proveedor seleccionado: distribuidora pérez s.r.l.",
            "desde la consulta con-00000001",
        )
        assert f'hx-get="{reverse(URL_BUSCAR, args=[de_perez.pk])}"' in contenido
        assert tabla(respuesta) == DE_LA_CONSULTA
        assert "clv001" not in contenido
        assert "2 productos seleccionados" in visto
        assert boton(contenido, "aceptar") and boton(contenido, "cancelar")

    def test_buscar_y_agregar(self, empleado, consultas, de_perez):
        """[CP-1932]"""
        filas = consultas["filas"]

        # Paso 1: el buscador ofrece las filas del catálogo de Pérez.
        sugerencias = pedido(empleado, URL_BUSCAR, de_perez, {"busqueda": "clav"})
        assert sugeridos(sugerencias) == ["caja de clavos 2 pulgadas – clv001"]
        assert f'"fila": "{filas["LT-02"].pk}"' in sugerencias.content.decode()
        # La sugerencia agrega en esta ventana, con lo que ya tiene su formulario
        # (agregado por la mutación 8, respuesta del autor 667).
        etiqueta = re.search(
            r'<button\b[^>]*class="sugerencia-item"[^>]*>', pagina(sugerencias)
        ).group(0)
        assert direccion(etiqueta) == reverse(URL_AGREGAR, args=[de_perez.pk])
        formulario = re.search(
            r'<form\b[^>]*id="([^"]+)"', pagina(pedido(empleado, URL_VENTANA, de_perez))
        ).group(1)
        assert f'hx-include="#{formulario}"' in etiqueta

        # Paso 2: se agrega debajo de las de la consulta, editable y con quitar.
        agregada = pedido(empleado, URL_AGREGAR, de_perez, datos(fila=filas["LT-02"].pk))
        assert tabla(agregada) == DE_LA_CONSULTA + [CLAVOS + ("1", True, True)]
        assert 'aria-label="quitar caja de clavos 2 pulgadas de la lista"' in pagina(agregada)
        assert "3 productos seleccionados" in texto(agregada)

        # Pasos 3 y 4: un producto de la consulta y una fila de otro proveedor.
        con_clavos = [(filas["LT-02"], "1")]
        for codigo, mensaje in (
            ("LT-01", "el producto ya está en la lista."),
            ("LH-9", "el producto no existe."),
        ):
            respuesta = pedido(
                empleado, URL_AGREGAR, de_perez, datos(con_clavos, fila=filas[codigo].pk)
            )
            assert mensaje in texto(respuesta), codigo
            assert tabla(respuesta) == DE_LA_CONSULTA + [CLAVOS + ("1", True, True)]

    @pytest.mark.parametrize(
        "cantidad, mensaje",
        [
            ("", "la cantidad es obligatoria."),
            ("abc", "la cantidad debe ser un número entero."),
            ("0", "la cantidad debe ser al menos 1."),
            ("100001", "la cantidad no puede superar 100.000."),
        ],
        ids=["vacia", "texto", "cero", "mas-de-100000"],
    )
    def test_los_errores_al_aceptar(self, empleado, consultas, de_perez, cantidad, mensaje):
        """[CP-1933]"""
        enviados = datos([(consultas["filas"]["LT-02"], cantidad)])

        respuesta = pedido(empleado, URL_CONFIRMAR, de_perez, enviados)

        assert mensaje in visible(fila_de(respuesta, "CLV001"))
        assert tabla(respuesta) == DE_LA_CONSULTA + [CLAVOS + (cantidad, True, True)]
        assert nada_registrado()


class TestLaConfirmacion:
    def test_la_confirmacion_y_volver(self, empleado, de_perez, clavos):
        """[CP-1934]"""
        confirmacion = pedido(empleado, URL_CONFIRMAR, de_perez, datos(clavos))

        en_orden(
            texto(confirmacion),
            "¿está seguro de que quiere realizar el pedido a distribuidora pérez s.r.l.?",
            "martillo carpintero (mar001): 20 × $ 1.400,00 = $ 28.000,00",
            "pintura látex interior 4 l (pin001): 3 × $ 2.000,00 = $ 6.000,00",
            "caja de clavos 2 pulgadas (clv001): 10 × $ 1.200,00 = $ 12.000,00",
            "total: $ 46.000,00",
        )
        assert nada_registrado()

        volver = boton(pagina(confirmacion), "cancelar")
        assert direccion(volver) == reverse(URL_VOLVER, args=[de_perez.pk])
        respuesta = pedido(empleado, URL_VOLVER, de_perez, ocultos(confirmacion))
        assert tabla(respuesta) == DE_LA_CONSULTA + [CLAVOS + ("10", True, True)]

        # Paso 3: aceptar sin agregar nada (agregado por la mutación 8,
        # respuesta del autor 666).
        solo_la_consulta = texto(pedido(empleado, URL_CONFIRMAR, de_perez, datos()))
        en_orden(
            solo_la_consulta,
            "¿está seguro de que quiere realizar el pedido a distribuidora pérez s.r.l.?",
            "martillo carpintero (mar001): 20 × $ 1.400,00 = $ 28.000,00",
            "pintura látex interior 4 l (pin001): 3 × $ 2.000,00 = $ 6.000,00",
            "total: $ 34.000,00",
        )
        assert "debe ingresar la cantidad de al menos un producto." not in solo_la_consulta
        assert nada_registrado()


class TestElRegistro:
    def test_confirmar_realiza_el_pedido(
        self, empleado, usuario_empleado, consultas, de_perez, clavos, envio, anuncios
    ):
        """[CP-1935]"""
        confirmacion = pedido(empleado, URL_CONFIRMAR, de_perez, datos(clavos))
        assert direccion(boton(pagina(confirmacion), "confirmar")) == reverse(
            URL_APLICAR, args=[de_perez.pk]
        )

        respuesta = pedido(empleado, URL_APLICAR, de_perez, ocultos(confirmacion))
        pantalla = empleado.get(reverse(URL_PEDIDOS))

        assert respuesta.headers.get("HX-Redirect") == reverse(URL_PEDIDOS)
        assert EXITO in texto(pantalla)
        nuevo = Pedido.objects.get()
        assert (nuevo.cod_pedido, nuevo.usuario, nuevo.proveedor, nuevo.consulta) == (
            "PED-00000001",
            usuario_empleado,
            consultas["perez"],
            consultas["primera"],
        )
        assert [(i.producto.cod_producto, i.cantidad) for i in nuevo.items.order_by("pk")] == [
            ("MAR001", 20),
            ("PIN001", 3),
            ("CLV001", 10),
        ]
        assert estado_de(consultas["primera"]) == "Finalizada"
        [correo] = mail.outbox
        assert correo.to == ["ventas@perez.com.ar"]
        assert anuncios == [
            {
                "usuario": usuario_empleado,
                "operacion": "Pedido de mercancía",
                "detalle": (
                    "PED-00000001 a Distribuidora Pérez S.R.L.: 3 productos "
                    "(consulta CON-00000001)"
                ),
                "exito": True,
                "error": None,
            }
        ]

    def test_lo_que_cambio_antes_de_confirmar(
        self, empleado, consultas, de_perez, clavos, gerente, envio
    ):
        """[CP-1937]"""
        # Paso 1: otro usuario realiza el pedido desde la oferta de López.
        confirmacion = pedido(empleado, URL_CONFIRMAR, de_perez, datos(clavos))
        Pedido.realizar_desde_consulta(gerente, consultas["respuestas"]["lopez"], [])

        respuesta = pedido(empleado, URL_APLICAR, de_perez, ocultos(confirmacion))

        assert es_aviso(respuesta, NO_RESPONDIDA)
        assert Pedido.objects.get().proveedor == consultas["lopez"]

    def test_el_catalogo_cambio_antes_de_confirmar(
        self, empleado, consultas, de_perez, clavos, envio
    ):
        """[CP-1937] paso 2"""
        confirmacion = pedido(empleado, URL_CONFIRMAR, de_perez, datos(clavos))
        ItemCatalogoPrecios.objects.filter(pk=consultas["filas"]["LT-02"].pk).update(
            precio_compra=Decimal("1300.00")
        )

        respuesta = pedido(empleado, URL_APLICAR, de_perez, ocultos(confirmacion))

        assert CATALOGO_CAMBIO in texto(respuesta)
        assert tabla(respuesta) == DE_LA_CONSULTA + [CLAVOS[:5] + ("$ 1.300,00", "10", True, True)]
        assert nada_registrado()
        assert estado_de(consultas["primera"]) == "Respondida"

    def test_si_el_correo_falla(
        self, empleado, usuario_empleado, consultas, de_perez, clavos, envio, anuncios
    ):
        """[CP-1938]"""
        envio.FALLAN = {"ventas@perez.com.ar"}
        confirmacion = pedido(empleado, URL_CONFIRMAR, de_perez, datos(clavos))

        respuesta = pedido(empleado, URL_APLICAR, de_perez, ocultos(confirmacion))
        pantalla = empleado.get(reverse(URL_CONSULTAS))

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert FALLA_CORREO in texto(pantalla)
        assert nada_registrado()
        assert estado_de(consultas["primera"]) == "Respondida"
        assert [(a["usuario"], a["operacion"], a["detalle"], a["exito"]) for a in anuncios] == [
            (
                usuario_empleado,
                "Pedido de mercancía",
                "a Distribuidora Pérez S.R.L.: 3 productos (consulta CON-00000001)",
                False,
            )
        ]


class TestCancelar:
    def test_cancelar(self, empleado, consultas, de_perez, clavos):
        """[CP-1936]"""
        ventana = pagina(pedido(empleado, URL_VENTANA, de_perez))
        # "Cancelar" y la X de la ventana piden la pregunta.
        assert ventana.count(f'hx-post="{reverse(URL_CANCELAR, args=[de_perez.pk])}"') == 2

        # Paso 1: la pregunta.
        pregunta = pedido(empleado, URL_CANCELAR, de_perez, datos(clavos))
        contenido = pagina(pregunta)
        assert PREGUNTA_CANCELAR in texto(pregunta)
        assert 'onclick="cerrarmodal()"' in boton(contenido, "aceptar")
        assert direccion(boton(contenido, "cancelar")) == reverse(URL_VOLVER, args=[de_perez.pk])

        # Paso 2: "Cancelar" vuelve con todo lo cargado.
        respuesta = pedido(empleado, URL_VOLVER, de_perez, ocultos(pregunta))
        assert tabla(respuesta) == DE_LA_CONSULTA + [CLAVOS + ("10", True, True)]

        # Paso 3: "Aceptar" solo cierra: no queda nada.
        assert nada_registrado()
        assert estado_de(consultas["primera"]) == "Respondida"


class TestLoQueNoSePuedeAbrir:
    @pytest.mark.parametrize("url", TODAS)
    def test_sin_el_permiso(self, cajero, consultas, de_perez, clavos, envio, anuncios, url):
        """[CP-1939] paso 1"""
        enviados = datos(clavos, precios=True, busqueda="clav", fila=consultas["filas"]["LT-02"].pk)

        assert es_aviso(pedido(cajero, url, de_perez, enviados), SIN_ACCESO)
        assert nada_registrado()
        assert mail.outbox == [] and anuncios == []

    @pytest.mark.parametrize("url", TODAS)
    def test_sin_sesion(self, de_perez, clavos, url):
        """[CP-1939] paso 2"""
        respuesta = pedido(Client(), url, de_perez, datos(clavos, precios=True))

        assert respuesta.url.startswith(reverse("usuarios:login"))
        assert nada_registrado()

    def test_lo_que_no_se_puede_abrir(self, empleado, consultas):
        """[CP-1939] pasos 3 a 5"""
        respuestas = consultas["respuestas"]

        assert es_aviso(pedido(empleado, URL_VENTANA, 999999), "la consulta no existe.")
        assert es_aviso(pedido(empleado, URL_VENTANA, respuestas["sosa"]), SIN_OFERTA)
        assert es_aviso(pedido(empleado, URL_VENTANA, respuestas["perez_segunda"]), NO_RESPONDIDA)


class TestElPedidoEnLaConsulta:
    def test_el_pedido_en_el_analisis_y_en_ver_consulta(self, empleado, consultas, gerente, envio):
        """[CP-1940]"""
        Pedido.realizar_desde_consulta(gerente, consultas["respuestas"]["perez"], [])

        # Paso 1: el análisis.
        del_analisis = texto(analisis(empleado, consultas["primera"]))
        en_orden(
            del_analisis,
            "creada el 18/11/2026 a las 10:30 · respondieron 3 de 3 proveedores",
            PEDIDO_REALIZADO,
            "distribuidora pérez s.r.l.",
        )
        assert "realizar pedido" not in del_analisis
        assert "finalizar consulta" not in del_analisis

        # Paso 2: "Ver consulta".
        en_orden(
            texto(ver_consulta(empleado, consultas["primera"])),
            "estado: finalizada",
            PEDIDO_REALIZADO,
        )

        # Paso 3: una finalizada sin pedido.
        assert "pedido realizado" not in texto(analisis(empleado, consultas["segunda"]))
        assert "pedido realizado" not in texto(ver_consulta(empleado, consultas["segunda"]))


class TestDePrincipioAFin:
    def test_el_pedido_desde_una_consulta_de_principio_a_fin(
        self, empleado, consultas, de_perez, envio
    ):
        """[CP-1941]"""
        primera = consultas["primera"]

        # Paso 1: la pestaña de las consultas y "Ver" de la respuesta.
        pestana = pagina(empleado.get(reverse(URL_CONSULTAS)))
        assert f'hx-get="{reverse(URL_RESPUESTAS, args=[primera.pk])}"' in pestana
        del_analisis = analisis(empleado, primera)
        assert texto(del_analisis).count("realizar pedido") == 2

        # Paso 2: "Realizar pedido" en la oferta de Pérez.
        ventana = empleado.get(
            direccion(boton(ofertas(del_analisis)[0], "realizar pedido")), HTTP_HX_REQUEST="true"
        )
        assert tabla(ventana) == DE_LA_CONSULTA

        # Paso 3: busca "clav", agrega CLV001 y escribe 10.
        sugerencias = pedido(empleado, URL_BUSCAR, de_perez, {"busqueda": "clav"})
        fila = re.search(r'"fila":\s*"(\d+)"', sugerencias.content.decode()).group(1)
        agregada = pedido(empleado, URL_AGREGAR, de_perez, datos(fila=fila))
        assert "3 productos seleccionados" in texto(agregada)

        # Paso 4: acepta y confirma.
        enviados = datos([(consultas["filas"]["LT-02"], "10")])
        confirmacion = pedido(empleado, URL_CONFIRMAR, de_perez, enviados)
        respuesta = pedido(empleado, URL_APLICAR, de_perez, ocultos(confirmacion))
        pantalla = texto(empleado.get(respuesta.headers["HX-Redirect"]))
        assert EXITO in pantalla and "ped-00000001" in pantalla
        [correo] = mail.outbox
        assert correo.to == ["ventas@perez.com.ar"]
        assert "Según su respuesta a la consulta CON-00000001." in correo.body
        assert estado_de(primera) == "Finalizada"

        # Paso 5: el pedido, con los tres productos y el total.
        nuevo = Pedido.objects.get()
        del_pedido = texto(
            empleado.get(reverse(URL_VER_PEDIDO, args=[nuevo.pk]), HTTP_HX_REQUEST="true")
        )
        en_orden(
            del_pedido,
            "martillo carpintero (mar001) 20",
            "pintura látex interior 4 l (pin001) 3",
            "caja de clavos 2 pulgadas (clv001) 10",
            "$ 46.000,00",
        )
