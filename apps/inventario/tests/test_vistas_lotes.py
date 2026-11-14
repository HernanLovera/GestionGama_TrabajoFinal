"""
Pruebas de las ventanas de los lotes de un producto expirable: ver los lotes
(CU-97), modificarlos a mano (CU-91), cargarlos cuando el sistema lo pide (CU-91,
carga automática) y la propuesta de lotes al fraccionar (CU-91, secuencia
alternativa 1); y el botón "Ver lotes" de la pantalla de inventario — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-97, CU-91, los contratos CO-103 a CO-106 y CO-110 y sus DSD, RNF-05,
RNF-07, RNF-10, RF-20, RF-21 y las decisiones del autor D-157, D-159, D-160, D-166,
D-235 a D-240, D-243, D-244, D-248, D-250, D-254, D-257, D-258 (documento de
pantallas de descuentos) y D-729 a D-738 (documento de pantallas de inventario).

Los lotes son del producto (D-710): las ventanas se abren con el id del producto
(D-729). La lista de la ventana de modificación la guarda el servidor, en la
sesión del usuario, una por producto: se arma al abrir la ventana, "+" envía solo
la cantidad y la fecha del lote nuevo, "-" solo el identificador del lote y
"Confirmar" nada. Por eso cada prueba abre primero la ventana.

Los casos que venían del documento de pantallas de descuentos conservan su número
(D-737). Los mensajes se reconocen por una frase clave, no por su texto completo
(D-83).

Puntos de contacto simulados (D-43: solo en las fronteras):
  - permisos: se quita el permiso que corresponde de la respuesta provisoria;
  - notificaciones: un oyente de prueba anotado en la señal operacion_realizada;
  - base de datos: para simular una falla inesperada, el guardado lanza DatabaseError.
"""

import re
from datetime import timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.db import DatabaseError
from django.test import RequestFactory
from django.urls import reverse
from django.utils import timezone

from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import Lote, Producto, ProductoEmpaquetado, ProductoFraccionado
from apps.inventario.servicios import solicitar_carga_de_lotes
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso

URL_VER = "inventario:ver_lotes"  # "Ver lotes" (inventario) y "Ver (N)" (descuentos)
URL_MODIFICAR = "inventario:modificar_lotes"  # botón "Modificar lotes"
URL_AGREGAR = "inventario:agregar_lote"  # botón "+"
URL_QUITAR = "inventario:quitar_lote"  # botón "-" de cada lote
URL_CONFIRMAR = "inventario:aplicar_lotes"  # "Confirmar": guarda
URL_CARGAR = "inventario:cargar_lotes"  # la carga automática, que pide el sistema
URL_PROPUESTA = "inventario:propuesta_lotes"  # la propuesta de lotes, al fraccionar
URL_ACEPTAR = "inventario:aceptar_propuesta"  # "Aceptar" de la propuesta
URL_INVENTARIO = "inventario:inventario"


# ---------------------------------------------------------------------------- ayudas


def en(dias):
    """La fecha dentro de `dias` días desde hoy."""
    return timezone.localdate() + timedelta(days=dias)


def texto_fecha(fecha):
    """Una fecha como la muestran las ventanas: DD/MM/AAAA."""
    return fecha.strftime("%d/%m/%Y")


def pagina(respuesta):
    """Lo que ve el usuario, en minúsculas y con los espacios normalizados."""
    assert respuesta.status_code == 200
    return re.sub(r"\s+", " ", respuesta.content.decode().lower())


def pedir(cliente, url, producto):
    return cliente.get(reverse(url, args=[producto.pk]), HTTP_HX_REQUEST="true")


def enviar(cliente, url, producto, **datos):
    """Envía un pedido de la ventana de modificación (pedido de HTMX)."""
    return cliente.post(reverse(url, args=[producto.pk]), datos, HTTP_HX_REQUEST="true")


def agregar(cliente, producto, cantidad, fecha):
    """Presiona "+" con la cantidad y la fecha (una fecha, como la envía el calendario)."""
    if not isinstance(fecha, str):
        fecha = fecha.isoformat()
    return enviar(cliente, URL_AGREGAR, producto, cantidad=cantidad, fecha=fecha)


def lista(respuesta):
    """La lista de la ventana de modificación, como (cantidad, fecha)."""
    return [(lote["cantidad"], lote["fecha"]) for lote in respuesta.context["lotes"]]


def identificadores(respuesta):
    return [lote["id"] for lote in respuesta.context["lotes"]]


def guardados(producto):
    """Los lotes guardados del producto, como (cantidad, fecha)."""
    return [
        (lote.cant_unidades, lote.fecha_expiracion)
        for lote in Lote.objects.filter(producto_id=producto.pk).order_by("fecha_expiracion")
    ]


def errores(respuesta):
    """Errores del formulario del lote, por campo."""
    return respuesta.context["form"].errors


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def inventario(cliente):
    return pagina(cliente.get(reverse(URL_INVENTARIO)))


def pedir_carga(cliente, usuario, producto, propuesta=None, al_terminar=None):
    """
    Lo que hace la pantalla que pide la carga (fraccionar, el alta del descuento):
    pide la carga de los lotes del producto, en la sesión del usuario. Devuelve la
    dirección que recibe.
    """
    pedido = RequestFactory().post("/")
    pedido.user = usuario
    pedido.session = cliente.session
    direccion = solicitar_carga_de_lotes(pedido, producto, propuesta, al_terminar)
    pedido.session.save()
    return direccion


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de ver el inventario y de cargar lotes."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")


@pytest.fixture
def cliente(client, usuario):
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_lotes(usuario):
    """El empleado conserva el permiso de ver el inventario, pero no el de cargar lotes."""
    usuario.roles.set([rol_sin_permiso("inventario.cargar_lotes")])


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def latex(datos_paquete):
    """Empaquetado expirable LAT004 "Latex interior 4 L" (por unidades), stock 30, 2240,00."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("30"),
        )
    )


@pytest.fixture
def vencimiento_latex(latex):
    """Descuento por expiración "Vencimiento latex" de LAT004: 25 %, 10 días."""
    return DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)


@pytest.fixture
def con_lotes(latex, vencimiento_latex):
    """LAT004 (stock 30) con lotes de 20 (vence en 60 días) y 10 (vence en 5): todo cargado."""
    latex.cargar_lotes([(Decimal("20"), en(60)), (Decimal("10"), en(5))])
    return latex


@pytest.fixture
def con_faltantes(latex, vencimiento_latex):
    """
    LAT004 con un lote de 30 unidades (vence en 60 días); un proceso llevó su stock
    a 50, así que faltan 20 por cargar.
    """
    latex.cargar_lotes([(Decimal("30"), en(60))])
    ProductoEmpaquetado.objects.filter(pk=latex.pk).update(cant_stock=Decimal("50"))
    latex.refresh_from_db()
    return latex


@pytest.fixture
def cemento(datos_paquete):
    """CEM001 "Bolsa de cemento 25 kg", expirable y fraccionable (12 bolsas); CEM001F por peso."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            cant_paquete=Decimal("25"),
            es_expirable=True,
            es_fraccionable=True,
            cod_fraccionable="CEM001F",
            cant_stock=Decimal("12"),
            umbral_minimo=5,
        )
    )


@pytest.fixture
def cemento_suelto(cemento):
    """El fraccionado expirable CEM001F "Bolsa de cemento 25 kg - a granel", con 37,5 kg."""
    suelto = cemento.producto_fraccionado
    ProductoFraccionado.objects.filter(pk=suelto.pk).update(cant_stock=Decimal("37.5"))
    suelto.refresh_from_db()
    return suelto


@pytest.fixture
def con_aumento(cemento_suelto):
    """
    CEM001F con un lote de 37,5 kg (vence en 60 días); se fraccionaron 2 bolsas de
    CEM001 (50 kg): su stock es 87,5 y faltan 50 por cargar.
    """
    cemento_suelto.cargar_lotes([(Decimal("37.5"), en(60))])
    ProductoFraccionado.objects.filter(pk=cemento_suelto.pk).update(cant_stock=Decimal("87.5"))
    cemento_suelto.refresh_from_db()
    return cemento_suelto


def dado_de_baja(producto):
    Producto.objects.filter(pk=producto.pk).update(baja=True)


class SinProducto:
    """Un producto que no existe: solo su id."""

    pk = 999999


# ############################################################################
# 26. LOS LOTES DEL PRODUCTO — VER Y MODIFICAR LOS LOTES (CU-97, CU-91)
# ############################################################################


class TestAccesoLotes:
    @pytest.mark.parametrize(
        "url, metodo",
        [
            (URL_VER, "get"),
            (URL_MODIFICAR, "get"),
            (URL_AGREGAR, "post"),
            (URL_QUITAR, "post"),
            (URL_CONFIRMAR, "post"),
        ],
    )
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, latex, url, metodo):
        """[CP-449]"""
        respuesta = getattr(client, metodo)(reverse(url, args=[latex.pk]))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_los_permisos_de_ver_los_lotes(self, cliente, usuario, con_lotes):
        """[CP-450]"""
        usuario.roles.set(
            [rol_sin_permiso("inventario.ver_inventario", "descuentos.ver_descuentos")]
        )

        contenido = pagina(pedir(cliente, URL_VER, con_lotes))

        assert "no tiene acceso para ver los lotes" in contenido
        assert "latex interior 4 l" not in contenido

    @pytest.mark.parametrize("le_falta", ["descuentos.ver_descuentos", "inventario.ver_inventario"])
    def test_ver_los_lotes_con_el_permiso_de_inventario_o_de_descuentos(
        self, cliente, usuario, con_lotes, le_falta
    ):
        """[CP-1326]"""
        usuario.roles.set([rol_sin_permiso(le_falta)])

        contenido = pagina(pedir(cliente, URL_VER, con_lotes))

        assert "no tiene acceso" not in contenido
        assert "latex interior 4 l" in contenido
        assert texto_fecha(en(5)) in contenido

    @pytest.mark.parametrize("con_permiso", [True, False])
    def test_boton_modificar_lotes_segun_el_permiso(self, request, cliente, con_lotes, con_permiso):
        """[CP-451]"""
        if not con_permiso:
            request.getfixturevalue("sin_permiso_de_lotes")

        contenido = pagina(pedir(cliente, URL_VER, con_lotes))

        assert (reverse(URL_MODIFICAR, args=[con_lotes.pk]) in contenido) is con_permiso

    def test_sin_el_permiso_de_cargar_lotes(
        self, cliente, con_lotes, sin_permiso_de_lotes, anuncios
    ):
        """[CP-452]"""
        un_lote = str(con_lotes.lotes.first().pk)

        respuestas = [
            pedir(cliente, URL_MODIFICAR, con_lotes),
            agregar(cliente, con_lotes, "5", en(9)),
            enviar(cliente, URL_QUITAR, con_lotes, quitar=un_lote),
            enviar(cliente, URL_CONFIRMAR, con_lotes),
        ]

        for respuesta in respuestas:
            assert "no tiene acceso para modificar los lotes" in pagina(respuesta)
        assert guardados(con_lotes) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]
        assert anuncios == []

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja", "no_expirable"])
    def test_producto_que_no_admite_los_lotes(self, cliente, latex, datos_paquete, caso):
        """[CP-453]"""
        if caso == "inexistente":
            producto = SinProducto()
        elif caso == "dado_de_baja":
            producto = latex
            dado_de_baja(latex)
        else:
            producto = ProductoEmpaquetado.crear(**datos_paquete)  # TOR001, no expirable

        respuestas = [
            pedir(cliente, URL_VER, producto),
            pedir(cliente, URL_MODIFICAR, producto),
            agregar(cliente, producto, "30", en(9)),
            enviar(cliente, URL_CONFIRMAR, producto),
        ]

        aviso = "el producto no es expirable" if caso == "no_expirable" else "el producto no existe"
        for respuesta in respuestas:
            assert aviso in pagina(respuesta)
        assert not Lote.objects.exists()


class TestVerLotes:
    def test_muestra_el_producto_y_sus_lotes(self, cliente, con_lotes):
        """[CP-455]"""
        contenido = pagina(pedir(cliente, URL_VER, con_lotes))

        assert "lotes de latex interior 4 l" in contenido
        for dato in (
            "latex interior 4 l",
            "lat004",
            "$ 2.240,00",
            "$ 1.680,00",
            "unidades totales: 30",
        ):
            assert dato in contenido, dato
        # Los lotes, desde el que vence primero, con su fecha y su cantidad.
        primero, segundo = texto_fecha(en(5)), texto_fecha(en(60))
        assert primero in contenido and segundo in contenido
        assert contenido.index(primero) < contenido.index(segundo)

    def test_sin_lotes_cargados(self, cliente, latex):
        """[CP-456]"""
        contenido = pagina(pedir(cliente, URL_VER, latex))

        assert "el producto no tiene lotes cargados" in contenido
        assert reverse(URL_MODIFICAR, args=[latex.pk]) in contenido

    def test_el_precio_con_descuento_solo_con_un_descuento_vigente(self, cliente, latex):
        """[CP-1327]"""
        latex.cargar_lotes([(Decimal("30"), en(60))])

        sin_descuento = pagina(pedir(cliente, URL_VER, latex))
        descuento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)
        con_descuento = pagina(pedir(cliente, URL_VER, latex))
        descuento.dar_baja()
        dado_de_baja_el_descuento = pagina(pedir(cliente, URL_VER, latex))

        for contenido in (sin_descuento, dado_de_baja_el_descuento):
            for dato in ("latex interior 4 l", "lat004", "$ 2.240,00", "unidades totales: 30"):
                assert dato in contenido, dato
            assert texto_fecha(en(60)) in contenido
            assert "con descuento" not in contenido
            assert "$ 1.680,00" not in contenido
        assert "p. con descuento: $ 1.680,00" in con_descuento


class TestModificarLotes:
    def test_la_ventana_empieza_con_los_lotes_guardados(self, cliente, con_faltantes):
        """[CP-457]"""
        respuesta = pedir(cliente, URL_MODIFICAR, con_faltantes)

        guardado = con_faltantes.lotes.get()
        assert lista(respuesta) == [(Decimal("30"), en(60))]
        assert identificadores(respuesta) == [str(guardado.pk)]  # un lote guardado, con su id
        contenido = pagina(respuesta)
        assert "modificar lotes de latex interior 4 l" in contenido
        assert "unidades totales: 50" in contenido and "por cargar: 20" in contenido
        assert set(respuesta.context["form"].fields) == {"cantidad", "fecha"}
        # Abierta a mano, se puede cancelar (D-238).
        assert "cancelar" in contenido and "cerrarmodal()" in contenido

        # Volver a abrirla descarta lo que no se confirmó.
        agregar(cliente, con_faltantes, "5", en(9))
        assert lista(pedir(cliente, URL_MODIFICAR, con_faltantes)) == [(Decimal("30"), en(60))]

    def test_agregar_suma_el_lote_a_la_lista(self, cliente, con_faltantes, anuncios):
        """[CP-458]"""
        pedir(cliente, URL_MODIFICAR, con_faltantes)

        respuesta = agregar(cliente, con_faltantes, "5", en(9))

        # Ordenada por vencimiento; el lote nuevo, con un identificador provisorio.
        assert lista(respuesta) == [(Decimal("5"), en(9)), (Decimal("30"), en(60))]
        assert identificadores(respuesta)[0] == "nuevo-1"
        assert "por cargar: 15" in pagina(respuesta)
        assert guardados(con_faltantes) == [(Decimal("30"), en(60))]  # nada se guarda
        assert anuncios == []

    def test_agregar_con_una_fecha_que_ya_esta_suma_las_cantidades(self, cliente, con_faltantes):
        """[CP-459]"""
        pedir(cliente, URL_MODIFICAR, con_faltantes)

        respuesta = agregar(cliente, con_faltantes, "5", en(60))

        assert lista(respuesta) == [(Decimal("35"), en(60))]
        assert identificadores(respuesta) == [str(con_faltantes.lotes.get().pk)]  # conserva su id
        assert "por cargar: 15" in pagina(respuesta)

    @pytest.mark.parametrize("lote", ["guardado", "nuevo"])
    def test_quitar_saca_el_lote_de_la_lista(self, cliente, con_lotes, lote):
        """[CP-460]"""
        pedir(cliente, URL_MODIFICAR, con_lotes)
        del_quinto_dia = str(con_lotes.lotes.get(fecha_expiracion=en(5)).pk)
        if lote == "guardado":
            quitar = del_quinto_dia
        else:
            enviar(cliente, URL_QUITAR, con_lotes, quitar=del_quinto_dia)
            agregar(cliente, con_lotes, "4", en(9))  # nuevo-1
            quitar = "nuevo-1"

        respuesta = enviar(cliente, URL_QUITAR, con_lotes, quitar=quitar)

        assert lista(respuesta) == [(Decimal("20"), en(60))]
        assert "por cargar: 10" in pagina(respuesta)
        assert guardados(con_lotes) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]

    def test_quitar_un_lote_que_no_esta_no_cambia_la_lista(self, cliente, con_lotes):
        """[CP-460]"""
        pedir(cliente, URL_MODIFICAR, con_lotes)

        respuesta = enviar(cliente, URL_QUITAR, con_lotes, quitar="nuevo-7")

        assert lista(respuesta) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]

    @pytest.mark.parametrize(
        "cantidad, fecha, campo",
        [
            ("", 9, "cantidad"),
            ("0", 9, "cantidad"),
            ("-1", 9, "cantidad"),
            ("2.5", 9, "cantidad"),
            ("abc", 9, "cantidad"),
            ("21", 9, "cantidad"),  # faltan 20
            ("5", "", "fecha"),
            ("5", "31/01/2027", "fecha"),  # no es como la envía el calendario
            ("5", "2027-02-31", "fecha"),  # no existe
            ("5", -1, "fecha"),  # ayer
        ],
    )
    def test_un_lote_invalido_se_informa_en_su_campo(
        self, cliente, con_faltantes, cantidad, fecha, campo
    ):
        """[CP-461]"""
        pedir(cliente, URL_MODIFICAR, con_faltantes)

        respuesta = agregar(
            cliente, con_faltantes, cantidad, en(fecha) if isinstance(fecha, int) else fecha
        )

        assert set(errores(respuesta)) == {campo}
        assert lista(respuesta) == [(Decimal("30"), en(60))]  # la lista no cambia
        assert "por cargar: 20" in pagina(respuesta)

    @pytest.mark.parametrize("caso", ["hoy", "peso_con_decimales"])
    def test_valores_limite_validos(self, cliente, con_faltantes, cemento_suelto, caso):
        """[CP-462]"""
        if caso == "hoy":
            producto, cantidad, fecha = con_faltantes, "20", en(0)
            esperado = [(Decimal("20"), en(0)), (Decimal("30"), en(60))]
        else:
            producto, cantidad, fecha = cemento_suelto, "12.25", en(30)
            esperado = [(Decimal("12.25"), en(30))]
        pedir(cliente, URL_MODIFICAR, producto)

        respuesta = agregar(cliente, producto, cantidad, fecha)

        assert not errores(respuesta)
        assert lista(respuesta) == esperado

    def test_la_fecha_se_elige_en_un_calendario(self, cliente, con_faltantes):
        """[CP-472]"""

        def campo_fecha(respuesta):
            return re.search(r'<input[^>]*name="fecha"[^>]*>', pagina(respuesta)).group(0)

        campo = campo_fecha(pedir(cliente, URL_MODIFICAR, con_faltantes))
        assert 'type="date"' in campo
        assert f'min="{en(0).isoformat()}"' in campo  # no ofrece días pasados

        # Si el lote tiene un error, el calendario conserva la fecha elegida.
        campo = campo_fecha(agregar(cliente, con_faltantes, "0", en(9)))
        assert f'value="{en(9).isoformat()}"' in campo

    def test_confirmar_guarda_los_lotes(
        self, cliente, usuario, con_faltantes, vencimiento_latex, anuncios
    ):
        """[CP-463]"""
        pedir(cliente, URL_MODIFICAR, con_faltantes)
        agregar(cliente, con_faltantes, "20", en(5))

        respuesta = enviar(cliente, URL_CONFIRMAR, con_faltantes)

        assert guardados(con_faltantes) == [(Decimal("20"), en(5)), (Decimal("30"), en(60))]
        vencimiento_latex.refresh_from_db()
        assert vencimiento_latex.estado_desc == "Activo"  # un lote vence en la anticipación
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Carga de lotes",
                "detalle": "Latex interior 4 L",
                "exito": True,
                "error": None,
            }
        ]
        assert recarga(respuesta)
        contenido = inventario(cliente)
        mensaje = "lotes de &quot;latex interior 4 l&quot; cargados con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-productos"')

    @pytest.mark.parametrize("caso", ["faltan", "sobran", "vencido"])
    def test_confirmar_una_lista_que_no_se_puede_guardar(
        self, cliente, con_faltantes, anuncios, caso
    ):
        """[CP-464]"""
        if caso == "vencido":
            # Un lote que venció ayer y la tarea diaria todavía no eliminó.
            Lote.objects.create(
                producto=con_faltantes, cant_unidades=Decimal("20"), fecha_expiracion=en(-1)
            )
        pedir(cliente, URL_MODIFICAR, con_faltantes)
        if caso == "sobran":
            agregar(cliente, con_faltantes, "20", en(5))
            # Mientras tanto, una venta.
            ProductoEmpaquetado.objects.filter(pk=con_faltantes.pk).update(cant_stock=Decimal("45"))
        antes = guardados(con_faltantes)

        respuesta = enviar(cliente, URL_CONFIRMAR, con_faltantes)

        aviso = {
            "faltan": "faltan cargar 20 unidades",
            "sobran": "sobran",
            "vencido": "anterior a hoy",
        }[caso]
        assert not recarga(respuesta)  # la ventana sigue abierta, con el error
        assert aviso in pagina(respuesta)
        assert guardados(con_faltantes) == antes
        assert anuncios == []

    def test_falla_inesperada_al_guardar(self, cliente, usuario, con_faltantes, anuncios):
        """[CP-465]"""
        pedir(cliente, URL_MODIFICAR, con_faltantes)
        agregar(cliente, con_faltantes, "20", en(5))

        with patch.object(Lote, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_CONFIRMAR, con_faltantes)

        assert guardados(con_faltantes) == [(Decimal("30"), en(60))]
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Carga de lotes",
                "detalle": "Latex interior 4 L",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert recarga(respuesta)
        assert "no se pudo" in inventario(cliente)

    def test_sin_la_lista_de_la_ventana(self, cliente, con_lotes, anuncios):
        """[CP-466]"""
        # No se abrió la ventana de modificación (o ya se confirmó en otra pestaña).
        respuestas = [
            agregar(cliente, con_lotes, "5", en(9)),
            enviar(cliente, URL_QUITAR, con_lotes, quitar=str(con_lotes.lotes.first().pk)),
            enviar(cliente, URL_CONFIRMAR, con_lotes),
        ]

        for respuesta in respuestas:
            assert "vuelva a abrir" in pagina(respuesta)
        assert guardados(con_lotes) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]
        assert anuncios == []

    def test_sin_la_lista_porque_ya_se_confirmo(self, cliente, con_lotes, anuncios):
        """[CP-466]"""
        pedir(cliente, URL_MODIFICAR, con_lotes)
        enviar(cliente, URL_CONFIRMAR, con_lotes)
        # Otra pestaña con la misma ventana, ya confirmada.
        respuesta = enviar(cliente, URL_CONFIRMAR, con_lotes)

        assert "vuelva a abrir" in pagina(respuesta)
        assert guardados(con_lotes) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]
        assert [anuncio["operacion"] for anuncio in anuncios] == ["Carga de lotes"]

    def test_sin_la_lista_con_la_carga_pedida(self, cliente, usuario, con_lotes, anuncios):
        """[CP-466]"""
        ProductoEmpaquetado.objects.filter(pk=con_lotes.pk).update(cant_stock=Decimal("40"))
        con_lotes.refresh_from_db()
        # El sistema pidió la carga, pero la ventana no se abrió.
        assert pedir_carga(cliente, usuario, con_lotes) is not None

        respuestas = [
            agregar(cliente, con_lotes, "5", en(9)),
            enviar(cliente, URL_CONFIRMAR, con_lotes),
        ]

        for respuesta in respuestas:
            assert "vuelva a abrir" in pagina(respuesta)
        assert guardados(con_lotes) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]
        assert anuncios == []


# ############################################################################
# 26. LOS LOTES DEL PRODUCTO — CARGA AUTOMÁTICA Y PEDIDO DE LA CARGA
# ############################################################################


def se_puede_cerrar(contenido):
    """La ventana tiene la cruz o "Cancelar" (en las dos, cerrarModal())."""
    return "cerrarmodal()" in contenido


class TestCargaAutomaticaLotes:
    def test_la_ventana_automatica_no_se_puede_cerrar(self, cliente, con_faltantes):
        """[CP-477]"""
        respuesta = pedir(cliente, URL_CARGAR, con_faltantes)

        assert lista(respuesta) == [(Decimal("30"), en(60))]  # empieza con los guardados
        assert set(respuesta.context["form"].fields) == {"cantidad", "fecha"}
        contenido = pagina(respuesta)
        assert "cargar lotes de latex interior 4 l" in contenido
        assert "cargue las 20 unidades restantes para continuar" in contenido
        assert not se_puede_cerrar(contenido)

    def test_la_ventana_sigue_siendo_automatica(self, cliente, con_faltantes):
        """[CP-478]"""
        pedir(cliente, URL_CARGAR, con_faltantes)

        con_lote = agregar(cliente, con_faltantes, "5", en(9))
        sin_lote = enviar(cliente, URL_QUITAR, con_faltantes, quitar="nuevo-1")
        con_error = enviar(cliente, URL_CONFIRMAR, con_faltantes)  # faltan 20

        contenido = pagina(con_lote)
        assert "cargue las 15 unidades restantes para continuar" in contenido
        assert not se_puede_cerrar(contenido)
        contenido = pagina(sin_lote)
        assert "cargue las 20 unidades restantes para continuar" in contenido
        assert not se_puede_cerrar(contenido)
        contenido = pagina(con_error)
        assert "faltan cargar 20 unidades" in contenido
        assert not se_puede_cerrar(contenido)

    @pytest.mark.parametrize("caso", ["sin_sesion", "sin_permiso", "dado_de_baja", "no_expirable"])
    def test_acceso_a_la_carga_automatica(
        self, request, client, cliente, latex, datos_paquete, caso
    ):
        """[CP-479]"""
        producto = latex
        if caso == "sin_sesion":
            client.logout()
        elif caso == "sin_permiso":
            request.getfixturevalue("sin_permiso_de_lotes")
        elif caso == "dado_de_baja":
            dado_de_baja(latex)
        else:
            producto = ProductoEmpaquetado.crear(**datos_paquete)  # TOR001, no expirable

        respuesta = pedir(client, URL_CARGAR, producto)

        if caso == "sin_sesion":
            # Es un pedido de HTMX: lleva la página entera al inicio de sesión (D-246).
            destino = reverse("usuarios:login") + "?sesion_vencida=1"
            assert respuesta.headers.get("HX-Redirect") == destino
        else:
            aviso = {
                "sin_permiso": "no tiene acceso",
                "dado_de_baja": "el producto no existe",
                "no_expirable": "el producto no es expirable",
            }[caso]
            assert aviso in pagina(respuesta)

    def test_confirmar_la_carga_automatica(self, cliente, usuario, con_faltantes, anuncios):
        """[CP-480]"""
        pedir(cliente, URL_CARGAR, con_faltantes)
        agregar(cliente, con_faltantes, "20", en(5))

        respuesta = enviar(cliente, URL_CONFIRMAR, con_faltantes)

        assert guardados(con_faltantes) == [(Decimal("20"), en(5)), (Decimal("30"), en(60))]
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Carga de lotes",
                "detalle": "Latex interior 4 L",
                "exito": True,
                "error": None,
            }
        ]
        # Pedida desde una pantalla sin un paso siguiente: la recarga.
        assert recarga(respuesta)
        assert "cargados con éxito" in inventario(cliente)

    def test_lo_que_sigue_a_la_carga(self, cliente, usuario, latex, con_aumento):
        """[CP-1331]"""
        siguiente = reverse("descuentos:alta_automatica_expiracion", args=[con_aumento.pk])

        # Una carga que termina con "Confirmar".
        direccion = pedir_carga(cliente, usuario, latex, al_terminar=siguiente)
        cliente.get(direccion, HTTP_HX_REQUEST="true")
        agregar(cliente, latex, "30", en(30))
        respuesta = enviar(cliente, URL_CONFIRMAR, latex)

        assert guardados(latex) == [(Decimal("30"), en(30))]
        assert respuesta.status_code == 302 and respuesta.url == siguiente
        assert not recarga(respuesta)

        # Una propuesta que carga todo, con "Aceptar".
        direccion = pedir_carga(
            cliente, usuario, con_aumento, [(en(20), Decimal("50"))], al_terminar=siguiente
        )
        cliente.get(direccion, HTTP_HX_REQUEST="true")
        respuesta = enviar(cliente, URL_ACEPTAR, con_aumento)

        assert guardados(con_aumento) == [(Decimal("50"), en(20)), (Decimal("37.5"), en(60))]
        assert respuesta.status_code == 302 and respuesta.url == siguiente
        assert not recarga(respuesta)


# ############################################################################
# 26. LOS LOTES DEL PRODUCTO — PROPUESTA DE LOTES AL FRACCIONAR
# ############################################################################


class TestPropuestaDeLotes:
    def test_la_ventana_de_la_propuesta(self, cliente, usuario, con_aumento):
        """[CP-484]"""
        direccion = pedir_carga(cliente, usuario, con_aumento, [(en(20), Decimal("50"))])

        contenido = pagina(cliente.get(direccion, HTTP_HX_REQUEST="true"))

        assert "lotes propuestos para bolsa de cemento 25 kg - a granel" in contenido
        assert "se generaron a partir de los lotes del paquete fraccionado" in contenido
        assert "la propuesta carga 50 de las 50 unidades por cargar" in contenido
        assert texto_fecha(en(20)) in contenido
        assert texto_fecha(en(60)) not in contenido  # solo la propuesta
        assert reverse(URL_ACEPTAR, args=[con_aumento.pk]) in contenido  # "Aceptar"
        assert reverse(URL_CARGAR, args=[con_aumento.pk]) in contenido  # "Cargar a mano"
        assert "cargar a mano" in contenido
        assert not se_puede_cerrar(contenido)

    @pytest.mark.parametrize(
        "vence, esperado",
        [
            (20, [(Decimal("50"), en(20)), (Decimal("37.5"), en(60))]),
            (60, [(Decimal("87.5"), en(60))]),
        ],
        ids=["otra_fecha", "misma_fecha"],
    )
    def test_aceptar_una_propuesta_que_carga_todo(
        self, cliente, usuario, con_aumento, anuncios, vence, esperado
    ):
        """[CP-485]"""
        direccion = pedir_carga(cliente, usuario, con_aumento, [(en(vence), Decimal("50"))])
        cliente.get(direccion, HTTP_HX_REQUEST="true")

        respuesta = enviar(cliente, URL_ACEPTAR, con_aumento)

        # Se suma a los lotes que ya tenía; la misma fecha, en un solo lote.
        assert guardados(con_aumento) == esperado
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Carga de lotes",
                "detalle": "Bolsa de cemento 25 kg - a granel",
                "exito": True,
                "error": None,
            }
        ]
        assert recarga(respuesta)
        assert "cargados con éxito" in inventario(cliente)

    def test_aceptar_una_propuesta_que_no_carga_todo(self, cliente, usuario, con_aumento, anuncios):
        """[CP-486]"""
        direccion = pedir_carga(cliente, usuario, con_aumento, [(en(20), Decimal("30"))])
        cliente.get(direccion, HTTP_HX_REQUEST="true")

        respuesta = enviar(cliente, URL_ACEPTAR, con_aumento)

        # Se abre la carga automática con la propuesta ya agregada, sin guardar.
        assert lista(respuesta) == [(Decimal("30"), en(20)), (Decimal("37.5"), en(60))]
        contenido = pagina(respuesta)
        assert "cargue las 20 unidades restantes para continuar" in contenido
        assert "modal-error" not in contenido  # ningún error, tampoco el de lo que falta cargar
        assert "faltan cargar" not in contenido
        assert not se_puede_cerrar(contenido)
        assert guardados(con_aumento) == [(Decimal("37.5"), en(60))]
        assert anuncios == []

        # Se completa como cualquier carga.
        agregar(cliente, con_aumento, "20", en(9))
        assert recarga(enviar(cliente, URL_CONFIRMAR, con_aumento))
        assert guardados(con_aumento) == [
            (Decimal("20"), en(9)),
            (Decimal("30"), en(20)),
            (Decimal("37.5"), en(60)),
        ]

    def test_cargar_a_mano(self, cliente, usuario, con_aumento):
        """[CP-487]"""
        pedir_carga(cliente, usuario, con_aumento, [(en(20), Decimal("50"))])

        respuesta = pedir(cliente, URL_CARGAR, con_aumento)

        # La carga automática, con los lotes que ya tenía: la propuesta se descarta.
        assert lista(respuesta) == [(Decimal("37.5"), en(60))]
        assert "cargue las 50 unidades restantes para continuar" in pagina(respuesta)
        assert "vuelva a abrir" in pagina(enviar(cliente, URL_ACEPTAR, con_aumento))

    @pytest.mark.parametrize("caso", ["sin_sesion", "sin_permiso", "dado_de_baja", "sin_propuesta"])
    def test_acceso_a_la_propuesta(self, request, client, cliente, usuario, con_aumento, caso):
        """[CP-488]"""
        if caso != "sin_propuesta":
            # Una propuesta que no carga todo: "Aceptar" no llega a guardar, así que
            # tiene que controlar el acceso por sí mismo.
            pedir_carga(cliente, usuario, con_aumento, [(en(20), Decimal("30"))])
        if caso == "sin_sesion":
            client.logout()
        elif caso == "sin_permiso":
            request.getfixturevalue("sin_permiso_de_lotes")
        elif caso == "dado_de_baja":
            dado_de_baja(con_aumento)

        respuestas = [
            pedir(client, URL_PROPUESTA, con_aumento),
            enviar(client, URL_ACEPTAR, con_aumento),
        ]

        for respuesta in respuestas:
            if caso == "sin_sesion":
                # Es un pedido de HTMX: lleva la página entera al inicio de sesión (D-246).
                destino = reverse("usuarios:login") + "?sesion_vencida=1"
                assert respuesta.headers.get("HX-Redirect") == destino
            else:
                aviso = {
                    "sin_permiso": "no tiene acceso",
                    "dado_de_baja": "el producto no existe",
                    "sin_propuesta": "vuelva a abrir",
                }[caso]
                assert aviso in pagina(respuesta)
        assert guardados(con_aumento) == [(Decimal("37.5"), en(60))]

    def test_falla_inesperada_al_aceptar(self, cliente, usuario, con_aumento, anuncios):
        """[CP-489]"""
        direccion = pedir_carga(cliente, usuario, con_aumento, [(en(20), Decimal("50"))])
        cliente.get(direccion, HTTP_HX_REQUEST="true")

        with patch.object(Lote, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_ACEPTAR, con_aumento)

        assert guardados(con_aumento) == [(Decimal("37.5"), en(60))]
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Carga de lotes",
                "detalle": "Bolsa de cemento 25 kg - a granel",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert recarga(respuesta)
        assert "no se pudo" in inventario(cliente)


# ############################################################################
# 26. LOS LOTES DEL PRODUCTO — "VER LOTES" EN LA PANTALLA DE INVENTARIO (D-735)
# ############################################################################


def detalle(contenido, producto):
    """La parte desplegable de la fila del producto en la pantalla de inventario."""
    inicio = re.search(rf'data-detalle="[^"]*-{producto.pk}"', contenido).start()
    return contenido[inicio : contenido.index("</tr>", inicio)]


class TestVerLotesEnInventario:
    def test_ver_lotes_en_los_expirables(self, cliente, cemento, datos_paquete):
        """[CP-1328]"""
        cemento.cargar_lotes([(Decimal("12"), en(60))])
        tornillos = ProductoEmpaquetado.crear(**datos_paquete)  # TOR001, no expirable

        contenido = inventario(cliente)

        for producto in (cemento, cemento.producto_fraccionado):
            fila = detalle(contenido, producto)
            boton = f'hx-get="{reverse(URL_VER, args=[producto.pk])}"'
            assert boton in fila
            assert "ver lotes" in fila
            # Al final de la parte desplegable: después de los demás datos.
            assert fila.index("medicion") < fila.index(boton)
        fila = detalle(contenido, tornillos)
        assert "ver lotes" not in fila
        assert reverse(URL_VER, args=[tornillos.pk]) not in contenido

    def test_el_aviso_de_unidades_por_cargar(self, cliente, latex):
        """[CP-1329]"""
        latex.cargar_lotes([(Decimal("30"), en(60))])
        ProductoEmpaquetado.objects.filter(pk=latex.pk).update(cant_stock=Decimal("50"))

        # El texto que se ve al pasar el mouse sobre el aviso.
        fila = detalle(inventario(cliente), latex)
        assert 'data-tooltip="faltan cargar 20 unidades"' in fila
        assert fila.index("faltan cargar 20 unidades") < fila.index("ver lotes")

        ProductoEmpaquetado.objects.filter(pk=latex.pk).update(cant_stock=Decimal("30"))
        assert "faltan cargar" not in detalle(inventario(cliente), latex)
