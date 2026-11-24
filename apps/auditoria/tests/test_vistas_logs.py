"""
Pruebas de la pantalla de los logs de auditoría (paso 4 de auditoría) — Gestión Gama.

Pruebas de integración: piden la pantalla con el cliente de pruebas de Django,
como lo haría el navegador (los filtros, la búsqueda y la ventana de cada log,
como los pide HTMX), y verifican lo que recibe el gerente. Los logs se guardan
directamente en la base, con su número, su fecha y hora y sus instancias.

Fuentes: CU-63 a CU-67, RNF-01, RNF-03 y las decisiones del autor D-1188 a
D-1203 (docs/Auditoria/pruebas/PRUEBAS_auditoria_pantalla_logs.md), con
D-1129, D-1138 y D-1183.

Los nombres nuevos: las direcciones auditoria:logs (la pantalla) y
auditoria:ver_log (la ventana de un log); los parámetros q, tipo, modulo,
fecha, usuario ("sistema" o el número del usuario) y page; los datos de la
pantalla logs y total_resultados; y, en la ventana, cada instancia en una
sección "log-instancia" con su título y su tabla, la fila resaltada con la
clase "cambiado" y los valores sueltos de una lista, uno por renglón (li).
"""

import re
from datetime import datetime
from html.parser import HTMLParser

import pytest
from django.urls import reverse
from django.utils import timezone

from apps.auditoria.models import LogAuditoria
from apps.auditoria.servicios import OPERACIONES
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

SIN_ACCESO = "No tiene acceso a los logs de auditoría."
SIN_LOGS = "Todavía no hay logs."
SIN_RESULTADOS = "No se encontraron logs."
NO_EXISTE = "El log no existe."
PROTEGIDO = "(dato protegido)"
CAMBIADO = "(dato cambiado)"


# ---------------------------------------------------------------------------- ayudas


def momento(dia, mes, hora, minuto=0, segundo=0):
    """Fecha y hora de 2026, en la hora de Argentina."""
    return timezone.make_aware(datetime(2026, mes, dia, hora, minuto, segundo))


def guardar(numero, cuando, operacion, usuario=None, anterior=None, posterior=None):
    """Guarda directamente en la base el log con ese número, como lo deja la operación."""
    tipo, modulo = OPERACIONES[operacion]
    return LogAuditoria.objects.create(
        pk=numero,
        tipo_operacion=tipo,
        operacion=operacion,
        modulo=modulo,
        fecha_hora=cuando,
        usuario=usuario,
        nombre_usuario=(
            "Sistema" if usuario is None else f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
        ),
        instancia_anterior=anterior,
        instancia_posterior=posterior,
    )


def pantalla(client, **parametros):
    return client.get(reverse("auditoria:logs"), parametros)


def filtrar(client, **parametros):
    """Filtra o busca desde la pantalla, como lo hace HTMX."""
    return client.get(reverse("auditoria:logs"), parametros, HTTP_HX_REQUEST="true")


def ventana(client, numero):
    """La ventana del log, como la pide "Ver"."""
    return client.get(reverse("auditoria:ver_log", args=[numero]), HTTP_HX_REQUEST="true")


def texto(respuesta):
    return respuesta.content.decode()


def limpio(fragmento):
    return re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", fragmento)).strip()


def menu(contenido):
    encontrado = re.search(r"<aside\b.*?</aside>", contenido, re.S)
    return encontrado.group(0) if encontrado else ""


def boton_auditoria(contenido):
    """El enlace "Auditoría" del menú lateral, o None si no está."""
    for enlace in re.findall(r"<a\b[^>]*>(?:(?!</a>).)*</a>", menu(contenido), re.S):
        if re.search(r">\s*Auditor[ií]a\s*<", enlace):
            return enlace
    return None


def numeros(respuesta):
    """Los números de los logs de la lista, en su orden."""
    return [log.pk for log in respuesta.context["logs"]]


def opciones(contenido, nombre):
    """Las opciones (valor, texto) del selector con ese nombre."""
    selector = re.search(rf'<select\b[^>]*name="{nombre}"[^>]*>(.*?)</select>', contenido, re.S)
    assert selector is not None, f"no está el selector {nombre}"
    return [
        (valor, limpio(etiqueta))
        for valor, etiqueta in re.findall(
            r'<option\b[^>]*value="([^"]*)"[^>]*>(.*?)</option>', selector.group(1), re.S
        )
    ]


def valor_de(contenido, nombre, etiqueta):
    """El valor de la opción con ese texto en el selector."""
    return dict((texto_, valor) for valor, texto_ in opciones(contenido, nombre))[etiqueta]


def filas(contenido):
    """Las filas de la tabla de logs, con el texto de cada celda."""
    cuerpo = contenido[contenido.index("<tbody") : contenido.index("</tbody>")]
    return [
        [limpio(celda) for celda in re.findall(r"<td\b[^>]*>(.*?)</td>", fila, re.S)]
        for fila in re.findall(r"<tr\b[^>]*>(.*?)</tr>", cuerpo, re.S)
    ]


# ---------------------------------------------------------------------------- la ventana


VACIOS = {"br", "img", "input", "hr", "meta", "link", "col", "source", "wbr"}


class Nodo:
    """Un elemento del HTML, con sus atributos y lo que tiene adentro."""

    def __init__(self, etiqueta, atributos, padre=None):
        self.etiqueta = etiqueta
        self.atributos = dict(atributos)
        self.padre = padre
        self.hijos = []

    def clases(self):
        return (self.atributos.get("class") or "").split()

    def elementos(self):
        return [hijo for hijo in self.hijos if isinstance(hijo, Nodo)]

    def buscar(self, etiqueta=None, clase=None):
        """Los elementos de adentro, en su orden, con esa etiqueta o esa clase."""
        encontrados = []
        for hijo in self.elementos():
            if (etiqueta is None or hijo.etiqueta == etiqueta) and (
                clase is None or clase in hijo.clases()
            ):
                encontrados.append(hijo)
            encontrados.extend(hijo.buscar(etiqueta, clase))
        return encontrados

    def texto(self):
        partes = [hijo if isinstance(hijo, str) else hijo.texto() for hijo in self.hijos]
        return re.sub(r"\s+", " ", " ".join(partes)).strip()


class Lector(HTMLParser):
    """Arma el árbol de elementos del HTML."""

    def __init__(self):
        super().__init__()
        self.raiz = Nodo("raiz", [])
        self._actual = self.raiz

    def handle_starttag(self, etiqueta, atributos):
        nodo = Nodo(etiqueta, atributos, self._actual)
        self._actual.hijos.append(nodo)
        if etiqueta not in VACIOS:
            self._actual = nodo

    def handle_endtag(self, etiqueta):
        nodo = self._actual
        while nodo is not self.raiz and nodo.etiqueta != etiqueta:
            nodo = nodo.padre
        if nodo is not self.raiz:
            self._actual = nodo.padre

    def handle_data(self, datos):
        self._actual.hijos.append(datos)


def arbol(contenido):
    lector = Lector()
    lector.feed(contenido)
    return lector.raiz


def filas_propias(tabla):
    """Las filas de la tabla, sin las de las tablas que tiene adentro."""
    propias = []
    pendientes = list(tabla.elementos())
    while pendientes:
        nodo = pendientes.pop(0)
        if nodo.etiqueta == "tr":
            propias.append(nodo)
        elif nodo.etiqueta != "table":
            pendientes[0:0] = nodo.elementos()
    return propias


def celdas(fila):
    return [hijo for hijo in fila.elementos() if hijo.etiqueta in ("td", "th")]


def leer_celda(celda):
    """
    Lo que muestra una celda: una tabla (encabezados y filas), una lista de
    valores sueltos (uno por renglón) o un texto.
    """
    tablas = celda.buscar("table")
    if tablas:
        filas_ = filas_propias(tablas[0])
        return {
            "encabezados": [c.texto() for c in celdas(filas_[0])],
            "filas": [[c.texto() for c in celdas(fila)] for fila in filas_[1:]],
        }
    renglones = celda.buscar("li")
    if renglones:
        return [renglon.texto() for renglon in renglones]
    return celda.texto()


def instancias(contenido):
    """
    Las instancias de la ventana, en su orden: su título y sus filas (el dato,
    lo de Antes, lo de Después y si está resaltada).
    """
    leidas = []
    for seccion in arbol(contenido).buscar(clase="log-instancia"):
        titulo = seccion.buscar("h3")[0].texto()
        tabla = seccion.buscar("table")[0]
        filas_ = []
        for fila in filas_propias(tabla):
            propias = celdas(fila)
            if [c.etiqueta for c in propias] == ["th"] * len(propias):
                assert [c.texto() for c in propias] == ["Dato", "Antes", "Después"]
                continue
            dato, antes, despues = propias
            filas_.append(
                {
                    "dato": dato.texto(),
                    "antes": leer_celda(antes),
                    "despues": leer_celda(despues),
                    "resaltada": "cambiado" in fila.clases(),
                }
            )
        leidas.append((titulo, filas_))
    return leidas


def de_la_instancia(contenido, titulo):
    """Las filas de la instancia con ese título, por dato."""
    for titulo_, filas_ in instancias(contenido):
        if titulo_ == titulo:
            return {fila["dato"]: fila for fila in filas_}
    raise AssertionError(f"no está la instancia {titulo}")


def resaltadas(contenido, titulo):
    return [dato for dato, fila in de_la_instancia(contenido, titulo).items() if fila["resaltada"]]


# ---------------------------------------------------------------------------- los datos


@pytest.fixture
def gerente(db):
    """La gerente Gabriela Gómez (gerente@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=1),
        nombre_usuario="Gabriela",
        apellido_usuario="Gómez",
        correo_usuario="gerente@gama.com",
    )


@pytest.fixture
def martin(db):
    """El empleado Martín Sosa (martin@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Martín",
        apellido_usuario="Sosa",
        correo_usuario="martin@gama.com",
    )


@pytest.fixture
def ana(db):
    """La empleada Ana Ruiz (ana@gama.com)."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Ana",
        apellido_usuario="Ruiz",
        correo_usuario="ana@gama.com",
    )


@pytest.fixture
def lucia(db):
    """La empleada Lucía López (lucia@gama.com), dada de baja."""
    return crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Lucía",
        apellido_usuario="López",
        correo_usuario="lucia@gama.com",
        estado="Inactivo",
        baja=True,
    )


@pytest.fixture
def navegador(client, gerente):
    """El navegador con la sesión de la gerente."""
    client.force_login(gerente)
    return client


def producto_clavos(precio_compra, precio_venta):
    return {
        "cod_producto": "CLV001",
        "nombre": "Caja de clavos 2 pulgadas",
        "marca": "Bahco",
        "precio_compra": precio_compra,
        "precio_venta": precio_venta,
        "cant_stock": "40.00",
        "baja": False,
    }


def fraccionado_clavos(precio_venta):
    return {
        "cod_producto": "CLV001F",
        "nombre": "Caja de clavos 2 pulgadas - a granel",
        "precio_venta": precio_venta,
    }


def latex(cant_stock, lotes):
    return {
        "cod_producto": "LAT001",
        "nombre": "Latex interior 4 L",
        "cant_stock": cant_stock,
        "lotes": [
            {"cant_unidades": unidades, "fecha_expiracion": vence} for unidades, vence in lotes
        ],
    }


def item(codigo, nombre, cantidad, precio, porcentaje, total):
    return {
        "cod_producto": codigo,
        "nombre_producto": nombre,
        "cantidad": cantidad,
        "precio_unit": precio,
        "porcentaje_desc": porcentaje,
        "precio_total": total,
    }


VENTA = {
    "cod_venta": "VTA-00000045",
    "usuario": "Ana Ruiz",
    "metodo_de_pago": "Efectivo",
    "estado": "Exitosa",
    "precio_total": "30990.00",
    "clave_cobro": PROTEGIDO,
    "items": [
        item("TOR001", "Tornillo 6 mm", "5.00", "150.00", 0, "750.00"),
        item("LAT001", "Latex interior 4 L", "15.00", "2240.00", 30, "23520.00"),
        item("LAT001", "Latex interior 4 L", "3.00", "2240.00", 0, "6720.00"),
    ],
}

LOTES_ANTES = [("15.00", "2026-11-25"), ("25.00", "2027-01-15")]
LOTES_DESPUES = [("22.00", "2027-01-15")]


@pytest.fixture
def logs(gerente, martin, ana, lucia):
    """Los logs 121 a 128 (sección 1 del documento)."""
    return [
        guardar(
            121,
            momento(22, 11, 15, 48, 9),
            "Inicio de sesión bloqueado",
            posterior={
                "bloqueo": {
                    "dispositivo": "192.168.100.20",
                    "correo": "martin@gama.com",
                    "intentos": 5,
                    "hasta": "2026-11-22T15:48:29-03:00",
                }
            },
        ),
        guardar(
            122,
            momento(22, 11, 16, 15, 20),
            "Cierre de consulta",
            anterior={"consulta": {"cod_consulta": "CON-00000003", "estado": "Respondida"}},
            posterior={"consulta": {"cod_consulta": "CON-00000003", "estado": "Cerrada"}},
        ),
        guardar(
            123,
            momento(22, 11, 17, 30, 58),
            "Alta de cliente",
            ana,
            posterior={"cliente": {"nombre_cliente": "Jorge", "apellido_cliente": "Paz"}},
        ),
        guardar(124, momento(22, 11, 18, 2, 33), "Cierre de sesión", martin),
        guardar(
            125,
            momento(22, 11, 18, 40, 15),
            "Registro de venta",
            ana,
            anterior={"producto 2": latex("40.00", LOTES_ANTES)},
            posterior={"venta": VENTA, "producto 2": latex("22.00", LOTES_DESPUES)},
        ),
        guardar(
            126,
            momento(22, 11, 23, 30),
            "Baja de producto",
            lucia,
            anterior={"producto": {"cod_producto": "MAR001", "baja": False}},
            posterior={"producto": {"cod_producto": "MAR001", "baja": True}},
        ),
        guardar(
            127,
            momento(23, 11, 9, 12, 7),
            "Inicio de sesión",
            martin,
            posterior={
                "sesión": {"método": "Correo y contraseña", "dispositivo": "192.168.100.20"}
            },
        ),
        guardar(
            128,
            momento(23, 11, 10, 0, 41),
            "Modificación de producto",
            gerente,
            anterior={
                "producto": producto_clavos("1000.00", "2240.00"),
                "fraccionado": fraccionado_clavos("22.40"),
            },
            posterior={
                "producto": producto_clavos("1200.00", "2688.00"),
                "fraccionado": fraccionado_clavos("26.88"),
            },
        ),
    ]


# ############################################################################
# 1. LA PANTALLA — D-1188 a D-1190
# ############################################################################


@pytest.mark.django_db
class TestLaPantalla:
    def test_quien_entra(self, client, gerente, martin, logs):
        """[CP-2146]"""
        client.force_login(gerente)
        boton = boton_auditoria(texto(client.get(reverse("inventario:inventario"))))
        assert boton is not None
        assert f'href="{reverse("auditoria:logs")}"' in boton

        client.force_login(martin)
        assert boton_auditoria(texto(client.get(reverse("inventario:inventario")))) is None
        for respuesta in (pantalla(client), filtrar(client, q="12"), ventana(client, 128)):
            assert SIN_ACCESO in texto(respuesta)
            assert "Modificación de producto" not in texto(respuesta)
            assert "CLV001" not in texto(respuesta)

    def test_la_pantalla_y_sus_pestanas(self, navegador, logs):
        """[CP-2147]"""
        contenido = texto(pantalla(navegador))

        assert re.search(r"<h1>\s*Auditoría\s*</h1>", contenido)
        assert "8 logs" in limpio(contenido)
        pestanas = re.findall(r'<a\b[^>]*class="pestana[^"]*"[^>]*>(.*?)</a>', contenido, re.S)
        assert [limpio(p) for p in pestanas] == ["Logs", "Reportes"]
        activa = re.findall(r'<a\b[^>]*class="pestana activa"[^>]*>(.*?)</a>', contenido, re.S)
        assert [limpio(p) for p in activa] == ["Logs"]

        posiciones = [
            contenido.index('placeholder="Buscar por ID del log"'),
            contenido.index('name="tipo"'),
            contenido.index('name="modulo"'),
            contenido.index('name="fecha"'),
            contenido.index('name="usuario"'),
            contenido.index("Limpiar filtros"),
        ]
        assert posiciones == sorted(posiciones)

    def test_la_lista_de_logs(self, navegador, logs):
        """[CP-2148]"""
        respuesta = pantalla(navegador)
        contenido = texto(respuesta)

        cabecera = limpio(contenido[contenido.index("<thead") : contenido.index("</thead>")])
        assert cabecera == (
            "ID del log Fecha Hora Tipo de operación Operación Módulo Usuario Acciones"
        )
        assert numeros(respuesta) == [128, 127, 126, 125, 124, 123, 122, 121]
        lista = filas(contenido)
        assert lista[0] == [
            "128",
            "23/11/2026",
            "10:00:41",
            "Modificación",
            "Modificación de producto",
            "Inventario",
            "Gabriela Gómez",
            "Ver",
        ]
        assert lista[2][6] == "Lucía López"
        assert lista[7][6] == "Sistema"
        cuerpo = contenido[contenido.index("<tbody") : contenido.index("</tbody>")]
        for log in logs:
            assert reverse("auditoria:ver_log", args=[log.pk]) in cuerpo
        assert respuesta.context["total_resultados"] == 8

    def test_las_paginas_de_la_lista(self, navegador, martin, gerente):
        """[CP-2149]"""
        for numero in range(1, 21):
            guardar(numero, momento(23, 11, 8, numero - 1), "Alta de producto", gerente)
        guardar(21, momento(23, 11, 9), "Inicio de sesión", martin)

        primera = pantalla(navegador)
        assert numeros(primera) == list(range(21, 6, -1))
        assert primera.context["total_resultados"] == 21
        assert "21 logs" in limpio(texto(primera))
        assert numeros(pantalla(navegador, page=2)) == [6, 5, 4, 3, 2, 1]

        filtrada = texto(pantalla(navegador, tipo="Alta"))
        assert "20 logs" in limpio(filtrada)
        enlace = re.search(r'<a\b[^>]*aria-label="Pagina siguiente"[^>]*href="([^"]*)"', filtrada)
        assert enlace is not None
        assert "tipo=Alta" in enlace.group(1)
        siguiente = navegador.get(reverse("auditoria:logs") + enlace.group(1).replace("&amp;", "&"))
        assert numeros(siguiente) == [5, 4, 3, 2, 1]


# ############################################################################
# 2. FILTRAR Y BUSCAR — D-1191 a D-1197
# ############################################################################


@pytest.mark.django_db
class TestFiltrarYBuscar:
    def test_filtrar_por_tipo_de_operacion(self, navegador, logs):
        """[CP-2150]"""
        contenido = texto(pantalla(navegador))
        assert [etiqueta for _, etiqueta in opciones(contenido, "tipo")] == [
            "Todos",
            "Alta",
            "Baja",
            "Modificación",
            "Inicio de sesión",
            "Cierre de sesión",
        ]

        respuesta = filtrar(navegador, tipo=valor_de(contenido, "tipo", "Modificación"))
        assert numeros(respuesta) == [128, 122]
        assert "2 logs" in limpio(texto(respuesta))
        assert menu(texto(respuesta)) == ""
        assert numeros(
            filtrar(navegador, tipo=valor_de(contenido, "tipo", "Inicio de sesión"))
        ) == [
            127,
            121,
        ]
        respuesta = filtrar(navegador, tipo=valor_de(contenido, "tipo", "Todos"))
        assert respuesta.context["total_resultados"] == 8

    def test_filtrar_por_modulo(self, navegador, logs):
        """[CP-2151]"""
        contenido = texto(pantalla(navegador))
        assert [etiqueta for _, etiqueta in opciones(contenido, "modulo")] == [
            "Todos",
            "Inventario",
            "Descuentos",
            "Ventas",
            "Clientes",
            "Usuarios",
            "Roles",
            "Proveedores",
            "Pedidos",
            "Informes",
            "Auditoría",
        ]

        assert numeros(filtrar(navegador, modulo=valor_de(contenido, "modulo", "Inventario"))) == [
            128,
            126,
        ]
        respuesta = filtrar(navegador, modulo=valor_de(contenido, "modulo", "Auditoría"))
        assert numeros(respuesta) == []
        assert "0 logs" in limpio(texto(respuesta))
        assert SIN_RESULTADOS in texto(respuesta)
        respuesta = filtrar(navegador, modulo=valor_de(contenido, "modulo", "Todos"))
        assert respuesta.context["total_resultados"] == 8

    def test_filtrar_por_fecha(self, navegador, logs):
        """[CP-2152]"""
        respuesta = filtrar(navegador, fecha="2026-11-22")
        assert numeros(respuesta) == [126, 125, 124, 123, 122, 121]
        assert "6 logs" in limpio(texto(respuesta))
        assert numeros(filtrar(navegador, fecha="2026-11-23")) == [128, 127]
        assert filtrar(navegador, fecha="").context["total_resultados"] == 8

    def test_filtrar_por_usuario(self, navegador, logs, martin, lucia):
        """[CP-2153]"""
        contenido = texto(pantalla(navegador))
        assert [etiqueta for _, etiqueta in opciones(contenido, "usuario")] == [
            "Todos",
            "Sistema",
            "Gómez, Gabriela",
            "López, Lucía (dado de baja)",
            "Ruiz, Ana",
            "Sosa, Martín",
        ]
        assert valor_de(contenido, "usuario", "Sosa, Martín") == str(martin.pk)

        respuesta = filtrar(navegador, usuario=str(martin.pk))
        assert numeros(respuesta) == [127, 124]
        assert "2 logs" in limpio(texto(respuesta))
        assert numeros(filtrar(navegador, usuario=valor_de(contenido, "usuario", "Sistema"))) == [
            122,
            121,
        ]
        respuesta = filtrar(navegador, usuario=str(lucia.pk))
        assert numeros(respuesta) == [126]
        assert "1 log" in limpio(texto(respuesta))
        respuesta = filtrar(navegador, usuario=valor_de(contenido, "usuario", "Todos"))
        assert respuesta.context["total_resultados"] == 8

    def test_buscar_por_id(self, navegador, logs, gerente):
        """[CP-2154]"""
        guardar(12, momento(20, 11, 11), "Alta de marca", gerente)

        contenido = texto(pantalla(navegador))
        campo = re.search(r'<input\b[^>]*placeholder="Buscar por ID del log"[^>]*>', contenido)
        assert campo is not None
        assert 'name="q"' in campo.group(0)
        assert re.search(r'hx-trigger="[^"]*delay:400ms[^"]*"', contenido)

        assert numeros(filtrar(navegador, q="12")) == [128, 127, 126, 125, 124, 123, 122, 121, 12]
        respuesta = filtrar(navegador, q=" 125 ")
        assert numeros(respuesta) == [125]
        assert "1 log" in limpio(texto(respuesta))
        assert numeros(filtrar(navegador, q="8")) == [128]
        respuesta = filtrar(navegador, q="abc")
        assert numeros(respuesta) == []
        assert SIN_RESULTADOS in texto(respuesta)
        assert filtrar(navegador, q="").context["total_resultados"] == 9

    def test_los_filtros_juntos(self, navegador, logs, ana):
        """[CP-2155]"""
        juntos = {
            "tipo": "Alta",
            "modulo": "Ventas",
            "fecha": "2026-11-22",
            "usuario": str(ana.pk),
            "q": "12",
        }
        assert numeros(filtrar(navegador, **juntos)) == [125]
        assert numeros(filtrar(navegador, **dict(juntos, modulo="Clientes"))) == [123]

        a_mano = pantalla(
            navegador, tipo="Consulta", modulo="Contabilidad", fecha="2026-02-31", usuario="abc"
        )
        assert a_mano.status_code == 200
        assert a_mano.context["total_resultados"] == 8

        # La pantalla con los filtros los muestra elegidos; "Limpiar filtros" los vacía.
        contenido = texto(pantalla(navegador, **juntos))
        assert re.search(r'<input\b[^>]*name="q"[^>]*value="12"', contenido)
        assert re.search(r'<input\b[^>]*name="fecha"[^>]*value="2026-11-22"', contenido)
        for nombre, valor in (("tipo", "Alta"), ("modulo", "Ventas"), ("usuario", str(ana.pk))):
            assert re.search(rf'<option\b[^>]*value="{valor}"[^>]*selected', contenido), nombre
        limpiar = re.search(r"function limpiarFiltros\(\)\s*\{(.*?)\n    \}", contenido, re.S)
        assert limpiar is not None
        for campo in ("#f-buscar", "#f-tipo", "#f-modulo", "#f-fecha", "#f-usuario"):
            assert campo in limpiar.group(1)
        assert numeros(filtrar(navegador)) == [128, 127, 126, 125, 124, 123, 122, 121]

    def test_sin_logs_y_el_log_que_no_existe(self, navegador):
        """[CP-2156]"""
        respuesta = pantalla(navegador)
        assert "0 logs" in limpio(texto(respuesta))
        assert SIN_LOGS in texto(respuesta)
        assert NO_EXISTE in texto(ventana(navegador, 999))


# ############################################################################
# 3. CONSULTAR UN LOG — D-1198 a D-1201
# ############################################################################


@pytest.mark.django_db
class TestConsultarUnLog:
    def test_el_log_de_una_modificacion(self, navegador, logs):
        """[CP-2157]"""
        contenido = texto(ventana(navegador, 128))

        assert re.search(r"<h2\b[^>]*>\s*Log 128\s*</h2>", contenido)
        datos = limpio(contenido)
        for dato in (
            "ID del log 128",
            "Fecha y hora 23/11/2026 10:00:41",
            "Tipo de operación Modificación",
            "Operación Modificación de producto",
            "Módulo Inventario",
            "Usuario Gabriela Gómez",
        ):
            assert dato in datos
        assert [titulo for titulo, _ in instancias(contenido)] == ["Producto", "Fraccionado"]

        producto = instancias(contenido)[0][1]
        assert [(f["dato"], f["antes"], f["despues"]) for f in producto] == [
            ("Código del producto", "CLV001", "CLV001"),
            ("Nombre", "Caja de clavos 2 pulgadas", "Caja de clavos 2 pulgadas"),
            ("Marca", "Bahco", "Bahco"),
            ("Precio de compra", "1.000,00", "1.200,00"),
            ("Precio de venta", "2.240,00", "2.688,00"),
            ("Cantidad en stock", "40,00", "40,00"),
            ("Dado de baja", "No", "No"),
        ]
        assert resaltadas(contenido, "Producto") == ["Precio de compra", "Precio de venta"]

        fraccionado = instancias(contenido)[1][1]
        assert [(f["dato"], f["antes"], f["despues"]) for f in fraccionado] == [
            ("Código del producto", "CLV001F", "CLV001F"),
            (
                "Nombre",
                "Caja de clavos 2 pulgadas - a granel",
                "Caja de clavos 2 pulgadas - a granel",
            ),
            ("Precio de venta", "22,40", "26,88"),
        ]
        assert resaltadas(contenido, "Fraccionado") == ["Precio de venta"]

    def test_el_log_de_un_alta_con_listas(self, navegador, logs):
        """[CP-2158]"""
        contenido = texto(ventana(navegador, 125))
        assert [titulo for titulo, _ in instancias(contenido)] == ["Venta", "Producto 2"]

        venta = instancias(contenido)[0][1]
        assert [(f["dato"], f["antes"]) for f in venta] == [
            ("Código", "—"),
            ("Usuario", "—"),
            ("Método de pago", "—"),
            ("Estado", "—"),
            ("Precio total", "—"),
            ("Clave de cobro", "—"),
            ("Items", "—"),
        ]
        despues = {f["dato"]: f["despues"] for f in venta}
        assert despues["Código"] == "VTA-00000045"
        assert despues["Usuario"] == "Ana Ruiz"
        assert despues["Precio total"] == "30.990,00"
        assert despues["Clave de cobro"] == PROTEGIDO
        assert despues["Items"] == {
            "encabezados": [
                "Código del producto",
                "Nombre del producto",
                "Cantidad",
                "Precio unitario",
                "Porcentaje de descuento",
                "Precio total",
            ],
            "filas": [
                ["TOR001", "Tornillo 6 mm", "5,00", "150,00", "0", "750,00"],
                ["LAT001", "Latex interior 4 L", "15,00", "2.240,00", "30", "23.520,00"],
                ["LAT001", "Latex interior 4 L", "3,00", "2.240,00", "0", "6.720,00"],
            ],
        }
        assert resaltadas(contenido, "Venta") == []

        producto = de_la_instancia(contenido, "Producto 2")
        assert list(producto) == ["Código del producto", "Nombre", "Cantidad en stock", "Lotes"]
        assert (
            producto["Cantidad en stock"]["antes"],
            producto["Cantidad en stock"]["despues"],
        ) == (
            "40,00",
            "22,00",
        )
        encabezados = ["Cantidad de unidades", "Fecha de vencimiento"]
        assert producto["Lotes"]["antes"] == {
            "encabezados": encabezados,
            "filas": [["15,00", "25/11/2026"], ["25,00", "15/01/2027"]],
        }
        assert producto["Lotes"]["despues"] == {
            "encabezados": encabezados,
            "filas": [["22,00", "15/01/2027"]],
        }
        assert resaltadas(contenido, "Producto 2") == ["Cantidad en stock", "Lotes"]

    def test_logs_sin_instancias_de_baja_y_de_datos_que_no_son_campos(
        self, navegador, logs, gerente
    ):
        """[CP-2159]"""
        guardar(
            129,
            momento(23, 11, 11),
            "Rechazo de registro",
            gerente,
            anterior={
                "registro": {
                    "nombre_registro": "Pablo",
                    "apellido_registro": "Díaz",
                    "correo_registro": "pablo@gama.com",
                    "contrasena_registro": PROTEGIDO,
                    "fecha_hora_registro": "2026-11-21T09:00:00-03:00",
                    "estado": "Pendiente",
                }
            },
        )

        contenido = texto(ventana(navegador, 124))
        assert "Cierre de sesión" in limpio(contenido)
        assert "Martín Sosa" in limpio(contenido)
        assert instancias(contenido) == []
        assert "<table" not in contenido

        bloqueo = instancias(texto(ventana(navegador, 121)))
        assert bloqueo == [
            (
                "Bloqueo",
                [
                    {
                        "dato": "Dispositivo",
                        "antes": "—",
                        "despues": "192.168.100.20",
                        "resaltada": False,
                    },
                    {
                        "dato": "Correo",
                        "antes": "—",
                        "despues": "martin@gama.com",
                        "resaltada": False,
                    },
                    {"dato": "Intentos", "antes": "—", "despues": "5", "resaltada": False},
                    {
                        "dato": "Hasta",
                        "antes": "—",
                        "despues": "22/11/2026 15:48:29",
                        "resaltada": False,
                    },
                ],
            )
        ]
        sesion = instancias(texto(ventana(navegador, 127)))
        assert [titulo for titulo, _ in sesion] == ["Sesión"]
        assert [(f["dato"], f["antes"], f["despues"]) for f in sesion[0][1]] == [
            ("Método", "—", "Correo y contraseña"),
            ("Dispositivo", "—", "192.168.100.20"),
        ]

        registro = instancias(texto(ventana(navegador, 129)))
        assert [titulo for titulo, _ in registro] == ["Registro"]
        assert [(f["dato"], f["antes"], f["despues"], f["resaltada"]) for f in registro[0][1]] == [
            ("Nombre", "Pablo", "—", False),
            ("Apellido", "Díaz", "—", False),
            ("Correo electrónico", "pablo@gama.com", "—", False),
            ("Contraseña", PROTEGIDO, "—", False),
            ("Fecha y hora de registro", "21/11/2026 09:00:00", "—", False),
            ("Estado", "Pendiente", "—", False),
        ]

    def test_los_nombres_de_los_datos(self, navegador, gerente):
        """[CP-2160]"""
        producto = {
            "cod_producto": "CLV001",
            "usuario": "Gabriela Gómez",
            "nombre_usuario": "Gabriela",
            "porcentaje_desc": 10,
            "ganancia": "40.00",
            "fecha_hora_registro": "2026-11-23T12:00:00-03:00",
            "umbral_minimo": "5.00",
        }
        guardar(
            130,
            momento(23, 11, 12),
            "Modificación de producto",
            gerente,
            anterior={"producto": producto},
            posterior={"producto": dict(producto)},
        )

        assert list(de_la_instancia(texto(ventana(navegador, 130)), "Producto")) == [
            "Código del producto",
            "Usuario",
            "Nombre del usuario",
            "Porcentaje de descuento",
            "Ganancia (%)",
            "Fecha y hora de registro",
            "Umbral mínimo",
        ]

    def test_los_valores_y_las_filas_resaltadas(self, navegador, gerente):
        """[CP-2161]"""
        antes = {
            "correo_usuario": "lucia@gama.com",
            "password": PROTEGIDO,
            "telefono_usuario": None,
            "direccion_usuario": "Av. Mitre 1200",
            "estado": "Activo",
            "baja": False,
            "es_expirable": True,
            "roles": ["Cajero", "Repositor"],
            "permisos": [],
            "ultima_revision": "2026-11-01",
            "comentario": "2026-02-31",
        }
        despues = dict(
            antes,
            password=CAMBIADO,
            telefono_usuario="1145678901",
            direccion_usuario=None,
            roles=["Cajero"],
        )
        guardar(
            131,
            momento(23, 11, 12, 30),
            "Modificación de usuario",
            gerente,
            anterior={"usuario": antes},
            posterior={"usuario": despues},
        )

        contenido = texto(ventana(navegador, 131))
        usuario = instancias(contenido)[0][1]
        assert [(f["dato"], f["antes"], f["despues"]) for f in usuario] == [
            ("Correo electrónico", "lucia@gama.com", "lucia@gama.com"),
            ("Contraseña", PROTEGIDO, CAMBIADO),
            ("Teléfono", "—", "1145678901"),
            ("Dirección", "Av. Mitre 1200", "—"),
            ("Estado", "Activo", "Activo"),
            ("Dado de baja", "No", "No"),
            ("Es expirable", "Sí", "Sí"),
            ("Roles", ["Cajero", "Repositor"], ["Cajero"]),
            ("Permisos", "—", "—"),
            ("Ultima revision", "01/11/2026", "01/11/2026"),
            ("Comentario", "2026-02-31", "2026-02-31"),
        ]
        assert resaltadas(contenido, "Usuario") == ["Contraseña", "Teléfono", "Dirección", "Roles"]


# ############################################################################
# 4. EL RECORRIDO COMPLETO — D-1202
# ############################################################################


@pytest.mark.django_db
class TestElRecorrido:
    def test_recorrido_completo_de_cu_63(self, navegador, logs):
        """[CP-2162]"""
        # Paso 1: desde el inicio, "Auditoría" lleva a la pantalla de logs.
        inicio = texto(navegador.get(reverse("inventario:inventario")))
        enlace = re.search(r'href="([^"]+)"', boton_auditoria(inicio))
        lista = navegador.get(enlace.group(1))
        assert re.search(r'class="pestana activa"[^>]*>\s*Logs\s*<', texto(lista))
        assert lista.context["total_resultados"] == 8

        # Paso 2: buscar el log.
        encontrado = filtrar(navegador, q="128")
        assert numeros(encontrado) == [128]
        ver = re.search(r'hx-get="([^"]+)"[^>]*>(?:(?!</button>).)*Ver', texto(encontrado), re.S)
        assert ver is not None

        # Paso 3: "Ver" abre la ventana del log, con Antes y Después.
        de_la_ventana = texto(navegador.get(ver.group(1), HTTP_HX_REQUEST="true"))
        assert re.search(r"<h2\b[^>]*>\s*Log 128\s*</h2>", de_la_ventana)
        for dato in ("Modificación", "23/11/2026 10:00:41", "Gabriela Gómez"):
            assert dato in limpio(de_la_ventana)
        assert [titulo for titulo, _ in instancias(de_la_ventana)] == ["Producto", "Fraccionado"]

        # Paso 4: "Cerrar" cierra la ventana en la página, sin pedir nada al servidor.
        cerrar = re.search(r"<button\b[^>]*>\s*Cerrar\s*</button>", de_la_ventana)
        assert cerrar is not None
        assert 'onclick="cerrarModal()"' in cerrar.group(0)
        assert "hx-" not in cerrar.group(0)


# ############################################################################
# 5. EL ORDEN DE LOS DATOS — D-1204
# ############################################################################


def claves_en_orden(valor):
    """Las claves de cada objeto, en el orden en que están, también las de adentro."""
    if isinstance(valor, dict):
        return [(clave, claves_en_orden(dato)) for clave, dato in valor.items()]
    if isinstance(valor, list):
        return [claves_en_orden(elemento) for elemento in valor]
    return None


@pytest.mark.django_db
class TestElOrden:
    def test_un_log_vuelve_en_el_orden_en_que_se_guardo(self, logs):
        """[CP-2163]"""
        guardado = logs[4]
        leido = LogAuditoria.objects.get(pk=125)

        assert list(leido.instancia_posterior) == ["venta", "producto 2"]
        assert list(leido.instancia_anterior) == ["producto 2"]
        assert claves_en_orden(leido.instancia_posterior) == claves_en_orden(
            guardado.instancia_posterior
        )
        assert claves_en_orden(leido.instancia_anterior) == claves_en_orden(
            guardado.instancia_anterior
        )
        assert list(leido.instancia_posterior["venta"])[0] == "cod_venta"
        assert list(leido.instancia_posterior["venta"]["items"][0]) == [
            "cod_producto",
            "nombre_producto",
            "cantidad",
            "precio_unit",
            "porcentaje_desc",
            "precio_total",
        ]
        assert list(leido.instancia_posterior["producto 2"]["lotes"][0]) == [
            "cant_unidades",
            "fecha_expiracion",
        ]


# ############################################################################
# 5. LOS DATOS SUELTOS DE UNA INSTANCIA — D-1282
# ############################################################################


@pytest.mark.django_db
class TestLosDatosSueltos:
    def test_la_ventana_de_un_log_de_la_formula(self, navegador, gerente):
        """[CP-2246]"""
        # Como lo guarda la modificación de la fórmula (D-1147).
        guardar(
            129,
            momento(24, 11, 0, 5),
            "Modificación de fórmula de cálculo",
            gerente,
            anterior={"fórmula": {"iva": 21, "ganancia": 103}},
            posterior={"fórmula": {"iva": 21, "ganancia": 110}, "productos recalculados": 1492},
        )

        respuesta = ventana(navegador, 129)

        assert respuesta.status_code == 200
        contenido = texto(respuesta)
        assert [titulo for titulo, _ in instancias(contenido)] == [
            "Fórmula",
            "Datos de la operación",
        ]
        formula = de_la_instancia(contenido, "Fórmula")
        assert [(d, f["antes"], f["despues"]) for d, f in formula.items()] == [
            ("IVA (%)", "21", "21"),
            ("Ganancia (%)", "103", "110"),
        ]
        assert resaltadas(contenido, "Fórmula") == ["Ganancia (%)"]
        datos = de_la_instancia(contenido, "Datos de la operación")
        assert [(d, f["antes"], f["despues"]) for d, f in datos.items()] == [
            ("Productos recalculados", "—", "1492"),
        ]
        assert resaltadas(contenido, "Datos de la operación") == []
