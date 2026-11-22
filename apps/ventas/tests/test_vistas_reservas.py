"""
Pruebas de la pestaña de reservas: la barra, la lista, los filtros, la búsqueda
y la ventana de los productos de una reserva (CU-122 a CU-125, RF-15) — Gestión
Gama.

Pruebas de integración: cada una pide la pantalla con el cliente de pruebas de
Django, como lo haría el navegador, y verifica lo que recibe el usuario (la
página) y la lista de reservas que la pantalla muestra.

Fuentes: CU-80, CU-81, CU-122 a CU-125, RF-15, RF-20, RF-21 y las decisiones
del autor D-351, D-352 y D-399 a D-404.

Los nombres de la URL de la ventana (ventas:productos_reserva, con la clave de
la reserva), de los parámetros de la pestaña (pestana=reservas, estado, cliente,
q, page) y de los datos que la pantalla entrega a la plantilla (reservas,
total_resultados) se definen con estas pruebas.

Las reservas se crean directamente en la base (todavía no hay una operación que
las cree). Los permisos no se simulan: la empleada tiene el permiso de ver las
ventas; "cajero" representa un rol sin ese permiso. La reposición automática se
simula (D-43).
"""

import html
import re
from decimal import Decimal

import pytest
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.ventas.models import Reserva

from .conftest import en_noviembre, reservar

URL = "ventas:ventas"
TODAS = ["RVA-00000004", "RVA-00000003", "RVA-00000002", "RVA-00000001"]


# ---------------------------------------------------------------------------- ayudas


def pedir(navegador, **parametros):
    """La pestaña de reservas completa, como al elegirla."""
    return navegador.get(reverse(URL), {"pestana": "reservas", **parametros})


def filtrar(navegador, **parametros):
    """Solo la lista, como al filtrar o buscar desde la pestaña (pedido de HTMX)."""
    return navegador.get(
        reverse(URL), {"pestana": "reservas", **parametros}, HTTP_HX_REQUEST="true"
    )


def ver_productos(navegador, reserva_pk):
    """La ventana de los productos de la reserva."""
    return navegador.get(reverse("ventas:productos_reserva", args=[reserva_pk]))


def pagina(respuesta):
    """El HTML que recibe el usuario, en minúsculas."""
    assert respuesta.status_code == 200
    return respuesta.content.decode().lower()


def texto(respuesta):
    """El texto visible (sin etiquetas), en minúsculas y con los espacios unificados."""
    sin_etiquetas = re.sub(r"<[^>]+>", " ", pagina(respuesta))
    return re.sub(r"\s+", " ", html.unescape(sin_etiquetas))


def visible(fragmento):
    """El texto visible de un fragmento de HTML."""
    return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", fragmento))).strip()


def codigos(respuesta):
    """Códigos de las reservas que muestra la pantalla (la página actual), en orden."""
    return [reserva.cod_reserva for reserva in respuesta.context["reservas"]]


def opciones(respuesta, nombre):
    """(valor, texto, elegida) de cada opción de la lista desplegable del filtro."""
    lista = re.search(rf'<select[^>]*name="{nombre}"[^>]*>(.*?)</select>', pagina(respuesta), re.S)
    assert lista, f"falta el filtro {nombre}"
    return [
        (valor, visible(etiqueta), bool(re.search(r"\sselected\b", atributos)))
        for atributos, valor, etiqueta in re.findall(
            r'<option((?:[^>]*?)value="([^"]*)"[^>]*)>(.*?)</option>', lista.group(1), re.S
        )
    ]


def opciones_de_estado(respuesta):
    """
    (valor, texto, elegida) de cada opción del filtro de estado, que son botones
    de opción, como el filtro de estado de las ventas.
    """
    encontradas = re.findall(
        r'<label[^>]*>\s*<input([^>]*name="estado"[^>]*)>(.*?)</label>', pagina(respuesta), re.S
    )
    assert encontradas, "falta el filtro estado"
    return [
        (
            re.search(r'value="([^"]*)"', atributos).group(1),
            visible(etiqueta),
            bool(re.search(r"\schecked\b", atributos)),
        )
        for atributos, etiqueta in encontradas
    ]


def filas(respuesta):
    """El HTML de cada fila del cuerpo de la tabla de reservas."""
    cuerpo = re.search(r"<tbody[^>]*>(.*?)</tbody>", pagina(respuesta), re.S)
    assert cuerpo, "falta la tabla de reservas"
    return re.findall(r"<tr[^>]*>.*?</tr>", cuerpo.group(1), re.S)


# ############################################################################
# 10. PESTAÑA DE RESERVAS — RF-15, CU-80, CU-81, CU-122 a CU-125, D-351,
#     D-352, D-400 a D-403
# ############################################################################


# Dentro de las 48 horas de las reservas pendientes (04/11 10:00 y 05/11 11:00).
@freeze_time(en_noviembre(5, 12))
class TestPestanaReservas:
    def test_la_pestana_reservas(self, navegador, reservas_de_pantalla, ventas_de_pantalla):
        """[CP-661]"""
        respuesta = pedir(navegador)
        contenido, visto = pagina(respuesta), texto(respuesta)

        assert respuesta.context["pestana"] == "reservas"
        assert f'href="{reverse(URL)}?pestana=ventas"' in contenido
        assert f'href="{reverse(URL)}?pestana=reservas"' in contenido
        assert re.search(r"<h1[^>]*>\s*reservas\s*</h1>", contenido)
        assert "4 reservas" in visto
        assert codigos(respuesta) == TODAS
        for filtro in ('name="estado"', 'name="cliente"', 'name="q"'):
            assert filtro in contenido
        # El formulario de los filtros pide la lista de la pestaña de reservas.
        formularios = re.findall(r"<form[^>]*>.*?</form>", contenido, re.S)
        filtros = [f for f in formularios if 'name="estado"' in f]
        assert len(filtros) == 1
        assert re.search(
            r'<input[^>]*type="hidden"[^>]*name="pestana"[^>]*value="reservas"', filtros[0]
        )
        assert "limpiar filtros" in visto
        assert "la consulta de reservas todavía no está disponible" not in visto
        assert "vta-0000000" not in visto
        assert "registrar venta" not in visto
        assert "consultar historial de descuentos" not in visto
        assert 'name="cajero"' not in contenido
        assert 'name="metodo_de_pago"' not in contenido

    def test_datos_y_orden(self, navegador, reservas_de_pantalla):
        """[CP-778]"""
        respuesta = pedir(navegador)
        contenido = pagina(respuesta)

        encabezado = re.search(r"<thead[^>]*>(.*?)</thead>", contenido, re.S)
        assert encabezado
        columnas = [
            visible(celda)
            for celda in re.findall(r"<th[^>]*>(.*?)</th>", encabezado.group(1), re.S)
        ]
        assert columnas == [
            "código",
            "fecha y hora",
            "cliente",
            "total",
            "estado",
            "productos",
            "acciones",
        ]
        assert codigos(respuesta) == TODAS
        renglones = [visible(fila) for fila in filas(respuesta)]
        assert len(renglones) == 4  # la fila no tiene una parte desplegable
        esperados = [
            (
                "rva-00000004",
                "05/11/2026 11:00",
                "luis acosta",
                "$ 268,80",
                "pendiente",
                "ver productos (2)",
            ),
            (
                "rva-00000003",
                "05/11/2026 09:15",
                "juan pérez",
                "$ 179,20",
                "anulada",
                "ver productos (1)",
            ),
            (
                "rva-00000002",
                "04/11/2026 18:30",
                "maría gómez",
                "$ 224,00",
                "confirmada",
                "ver productos (1)",
            ),
            (
                "rva-00000001",
                "04/11/2026 10:00",
                "juan pérez",
                "$ 358,40",
                "pendiente",
                "ver productos (1)",
            ),
        ]
        for renglon, datos in zip(renglones, esperados):
            posiciones = [renglon.find(dato) for dato in datos]
            assert -1 not in posiciones, (renglon, datos)
            assert posiciones == sorted(posiciones), renglon

    def test_paginas_y_contador(self, navegador, reservas_de_pantalla, productos_de_pantalla):
        """[CP-779]"""
        maria = reservas_de_pantalla.maria
        for numero, hora in enumerate(range(8, 23), start=5):
            reservar(
                numero,
                maria,
                en_noviembre(1, hora),
                "Pendiente",
                [(productos_de_pantalla.tornillo, None, Decimal("1"))],
            )

        todas = pedir(navegador)
        de_maria = pedir(navegador, cliente=maria.pk)
        segunda = pedir(navegador, cliente=maria.pk, page=2)
        de_luis = pedir(navegador, cliente=reservas_de_pantalla.luis.pk)

        assert todas.context["total_resultados"] == 19
        assert "19 reservas" in texto(todas) and len(codigos(todas)) == 15
        assert de_maria.context["total_resultados"] == 16
        assert "16 reservas" in texto(de_maria) and len(codigos(de_maria)) == 15
        enlaces = re.findall(r'href="([^"]*page=2[^"]*)"', pagina(de_maria))
        assert enlaces and all(f"cliente={maria.pk}" in html.unescape(e) for e in enlaces)
        assert codigos(segunda) == ["RVA-00000005"]
        assert "16 reservas" in texto(segunda)
        assert codigos(de_luis) == ["RVA-00000004"]
        assert "1 reserva" in texto(de_luis) and "1 reservas" not in texto(de_luis)
        assert "page=2" not in pagina(de_luis)

    def test_sin_reservas(self, navegador, reservas_de_pantalla):
        """[CP-780]"""
        buscada = filtrar(navegador, q="9999")
        Reserva.objects.all().delete()
        vacia = pedir(navegador)

        for respuesta in (buscada, vacia):
            assert codigos(respuesta) == []
            assert respuesta.context["total_resultados"] == 0
            assert "0 reservas" in texto(respuesta)
            assert "no se encontraron reservas." in texto(respuesta)

    def test_columna_acciones(self, navegador, reservas_de_pantalla):
        """[CP-781] paso 1"""
        respuesta = pedir(navegador)
        renglones = dict(zip(codigos(respuesta), filas(respuesta)))

        for codigo in ("RVA-00000004", "RVA-00000001"):
            botones = re.findall(r"<button[^>]*>.*?</button>", renglones[codigo], re.S)
            textos = [visible(boton) for boton in botones]
            assert "confirmar" in textos and "cancelar reserva" in textos, codigo
            # "Confirmar" pide su ventana (paso 10c, CP-974); "Cancelar reserva",
            # la suya (CP-798).
            for boton in botones:
                if visible(boton) == "confirmar":
                    assert "/confirmar/" in boton, boton
                if visible(boton) == "cancelar reserva":
                    assert "/cancelar/" in boton, boton
        for codigo in ("RVA-00000003", "RVA-00000002"):
            renglon = visible(renglones[codigo])
            assert "confirmar" not in renglon and "cancelar reserva" not in renglon
            assert renglon.endswith("—"), renglon

    @pytest.mark.parametrize(
        "estado, esperadas",
        [
            ("Pendiente", ["RVA-00000004", "RVA-00000001"]),
            ("Confirmada", ["RVA-00000002"]),
            ("Anulada", ["RVA-00000003"]),
            ("", TODAS),
        ],
        ids=["pendientes", "confirmadas", "anuladas", "todas"],
    )
    def test_filtrar_por_estado(self, navegador, reservas_de_pantalla, estado, esperadas):
        """[CP-782] pasos 2 a 5"""
        respuesta = pedir(navegador, estado=estado)

        assert codigos(respuesta) == esperadas
        assert codigos(filtrar(navegador, estado=estado)) == esperadas
        elegidas = [valor for valor, _, elegida in opciones_de_estado(respuesta) if elegida]
        assert elegidas == [estado.lower()]

    def test_opciones_del_filtro_de_estado(self, navegador, reservas_de_pantalla):
        """[CP-782] paso 1"""
        respuesta = pedir(navegador)

        assert [(valor, etiqueta) for valor, etiqueta, _ in opciones_de_estado(respuesta)] == [
            ("", "todas"),
            ("pendiente", "pendientes"),
            ("confirmada", "confirmadas"),
            ("anulada", "anuladas"),
        ]
        assert [valor for valor, _, elegida in opciones_de_estado(respuesta) if elegida] == [""]
        assert codigos(respuesta) == TODAS

    def test_opciones_del_filtro_de_cliente(self, navegador, reservas_de_pantalla):
        """[CP-783] paso 1"""
        r = reservas_de_pantalla
        respuesta = pedir(navegador)

        assert [(valor, etiqueta) for valor, etiqueta, _ in opciones(respuesta, "cliente")] == [
            ("", "todos"),
            (str(r.luis.pk), "acosta, luis"),
            (str(r.pedro.pk), "díaz, pedro"),
            (str(r.maria.pk), "gómez, maría"),
            (str(r.juan.pk), "pérez, juan"),
        ]
        assert "30111222" not in pagina(respuesta)

    @pytest.mark.parametrize("elegido", ["juan", "pedro", "todos"])
    def test_filtrar_por_cliente(self, navegador, reservas_de_pantalla, elegido):
        """[CP-783] pasos 2 a 4"""
        r = reservas_de_pantalla
        valor, esperadas = {
            "juan": (str(r.juan.pk), ["RVA-00000003", "RVA-00000001"]),
            "pedro": (str(r.pedro.pk), []),
            "todos": ("", TODAS),
        }[elegido]

        respuesta = pedir(navegador, cliente=valor)

        assert codigos(respuesta) == esperadas
        assert codigos(filtrar(navegador, cliente=valor)) == esperadas
        if valor:
            assert [v for v, _, elegida in opciones(respuesta, "cliente") if elegida] == [valor]
        if not esperadas:
            assert "no se encontraron reservas." in texto(respuesta)

    @pytest.mark.parametrize(
        "buscado, esperadas",
        [
            ("0003", ["RVA-00000003"]),
            ("rva-0000000", TODAS),
            ("  00004  ", ["RVA-00000004"]),
            ("", TODAS),
        ],
        ids=["contiene", "minusculas", "espacios", "vacio"],
    )
    def test_buscar_por_codigo(self, navegador, reservas_de_pantalla, buscado, esperadas):
        """[CP-784]"""
        assert codigos(filtrar(navegador, q=buscado)) == esperadas
        assert codigos(pedir(navegador, q=buscado)) == esperadas

    def test_la_busqueda_queda_sin_los_espacios(self, navegador, reservas_de_pantalla):
        """[CP-784] paso 3"""
        campo = re.search(r'<input[^>]*name="q"[^>]*>', pagina(pedir(navegador, q="  00004  ")))

        assert campo and 'value="00004"' in campo.group(0)

    def test_filtros_combinados(self, navegador, reservas_de_pantalla):
        """[CP-785]"""
        juan = reservas_de_pantalla.juan.pk

        assert codigos(pedir(navegador, cliente=juan, estado="Pendiente")) == ["RVA-00000001"]
        assert codigos(pedir(navegador, cliente=juan, estado="Pendiente", q="0003")) == []
        assert codigos(pedir(navegador, cliente=juan, estado="Anulada", q="0003")) == [
            "RVA-00000003"
        ]
        parcial = filtrar(navegador, cliente=juan)
        assert codigos(parcial) == ["RVA-00000003", "RVA-00000001"]
        assert "2 reservas" in texto(parcial)
        contenido = pagina(parcial)
        assert "<html" not in contenido
        assert 'name="estado"' not in contenido and 'name="cliente"' not in contenido
        assert "?pestana=ventas" not in contenido

    @pytest.mark.parametrize(
        "filtro",
        [
            {"estado": "Exitosa"},
            {"cliente": "99999"},
            {"cliente": "abc"},
            {"q": "R" * 31},
        ],
        ids=["estado", "cliente_inexistente", "cliente_texto", "busqueda_larga"],
    )
    def test_valores_invalidos(self, navegador, reservas_de_pantalla, filtro):
        """[CP-786] pasos 1 a 4"""
        respuesta = pedir(navegador, **filtro)

        assert codigos(respuesta) == []
        assert "0 reservas" in texto(respuesta)
        assert "no se encontraron reservas." in texto(respuesta)

    def test_valor_invalido_en_la_lista_parcial(self, navegador, reservas_de_pantalla):
        """[CP-786] paso 5"""
        respuesta = filtrar(navegador, estado="Exitosa")

        assert codigos(respuesta) == []
        assert "0 reservas" in texto(respuesta)

    def test_acceso(self, navegador_sin_permiso, reservas_de_pantalla):
        """[CP-791]"""
        pk = reservas_de_pantalla.primera.pk
        pedidos = {
            "pestana": lambda c: c.get(reverse(URL), {"pestana": "reservas"}),
            "parcial": lambda c: c.get(
                reverse(URL), {"pestana": "reservas"}, HTTP_HX_REQUEST="true"
            ),
            "productos": lambda c: c.get(reverse("ventas:productos_reserva", args=[pk])),
        }

        for nombre, pedido in pedidos.items():
            sin_sesion = pedido(Client())
            if nombre == "parcial":
                # A un pedido de HTMX, la sesión vencida responde con la
                # indicación de ir al inicio de sesión (sesión del sistema).
                destino = sin_sesion.headers.get("HX-Redirect", "")
            else:
                assert sin_sesion.status_code == 302, nombre
                destino = sin_sesion.url
            assert destino.startswith(reverse("usuarios:login")), nombre

            sin_permiso = texto(pedido(navegador_sin_permiso))
            assert "no tiene acceso" in sin_permiso, nombre
            for oculto in ("rva-0000000", "juan pérez", "pérez, juan", "tornillo 6 mm"):
                assert oculto not in sin_permiso, (nombre, oculto)


# ############################################################################
# 11. VER PRODUCTOS DE UNA RESERVA — CU-124, RF-15, D-399, D-404
# ############################################################################


class TestVerProductosDeReserva:
    def test_datos_de_la_reserva_y_su_lista(self, navegador, reservas_de_pantalla, anuncios):
        """[CP-787]"""
        antes = list(Reserva.objects.order_by("pk").values())

        respuesta = ver_productos(navegador, reservas_de_pantalla.cuarta.pk)
        contenido = texto(respuesta)

        assert all(
            dato in contenido
            for dato in (
                "datos de la reserva",
                "rva-00000004",
                "05/11/2026 11:00",
                "pendiente",
                "luis acosta",
                "lista de productos",
                "tornillo 6 mm tor001 1 $ 224,00 20 % $ 179,20",
                "bolsa de cemento 25 kg - a granel cem001f 1 $ 89,60 — $ 89,60",
                "$ 313,60",
                "− $ 44,80",
            )
        )
        assert re.search(r"precio total \$ 268,80", contenido)
        # Los productos, en el orden en que se reservaron.
        assert contenido.index("tornillo 6 mm tor001") < contenido.index("bolsa de cemento 25 kg")
        # La cruz cierra la ventana sin pedir nada al servidor.
        cruz = re.search(r'<button[^>]*aria-label="cerrar"[^>]*>', pagina(respuesta))
        assert cruz, "falta la cruz"
        assert "cerrarmodal()" in cruz.group()
        assert "hx-" not in cruz.group()
        for oculto in ("25444555", "luis@correo.com", "3794444555"):
            assert oculto not in contenido
        assert list(Reserva.objects.order_by("pk").values()) == antes
        assert anuncios == []

    def test_tal_como_se_reservaron(self, navegador, reservas_de_pantalla, productos_de_pantalla):
        """[CP-788]"""
        tornillo = productos_de_pantalla.tornillo
        tornillo.modificar(
            nombre="Tornillo 8 mm",
            marca=tornillo.marca,
            modelo=tornillo.modelo,
            categoria=tornillo.categoria,
            tamano=tornillo.tamano,
            precio_compra=Decimal("200.00"),
            cant_reposicion=tornillo.cant_reposicion,
        )
        # Desactivarlo ya no se puede: está aplicado en una reserva pendiente (D-502).
        primavera = productos_de_pantalla.primavera
        primavera.modificar(primavera.nombre_desc, 30)
        tornillo.refresh_from_db()
        assert tornillo.precio_venta == Decimal("448.00")

        contenido = texto(ver_productos(navegador, reservas_de_pantalla.primera.pk))

        assert "tornillo 6 mm tor001 2 $ 224,00 20 % $ 358,40" in contenido
        assert "tornillo 8 mm" not in contenido
        assert "$ 448,00" in contenido and "− $ 89,60" in contenido
        assert re.search(r"precio total \$ 358,40", contenido)

    def test_reserva_sin_descuentos(self, navegador, reservas_de_pantalla):
        """[CP-789]"""
        contenido = texto(ver_productos(navegador, reservas_de_pantalla.segunda.pk))

        assert all(
            dato in contenido
            for dato in ("rva-00000002", "04/11/2026 18:30", "confirmada", "maría gómez")
        )
        assert "bolsa de cemento 25 kg - a granel cem001f 2,5 $ 89,60 — $ 224,00" in contenido
        assert re.search(r"precio total \$ 224,00", contenido)
        assert "−" not in contenido  # sin la línea de los descuentos

    def test_reserva_inexistente(self, navegador, reservas_de_pantalla):
        """[CP-790]"""
        assert "la reserva no existe." in texto(ver_productos(navegador, 99999))
        pk = reservas_de_pantalla.primera.pk
        assert reverse("ventas:productos_reserva", args=[pk]) == f"/ventas/reservas/{pk}/productos/"


# ############################################################################
# 22. LA FECHA DE FINALIZACIÓN DE LA RESERVA EN PANTALLA — D-1054, D-1055
# ############################################################################


class TestLaFechaDeFinalizacionEnPantalla:
    def test_la_fecha_de_finalizacion_en_los_productos_de_una_reserva(
        self, navegador, reservas_de_pantalla
    ):
        """[CP-1971]"""
        segunda = texto(ver_productos(navegador, reservas_de_pantalla.segunda.pk))
        assert "fecha y hora 04/11/2026 18:30" in segunda
        assert "fecha de finalización 04/11/2026 19:00" in segunda

        tercera = texto(ver_productos(navegador, reservas_de_pantalla.tercera.pk))
        assert "fecha de finalización 05/11/2026 10:00" in tercera

        primera = texto(ver_productos(navegador, reservas_de_pantalla.primera.pk))
        assert "fecha de finalización" not in primera
