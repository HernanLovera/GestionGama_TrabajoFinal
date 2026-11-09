"""
Pruebas de las ventanas de los lotes de un descuento por expiración: ver los
lotes (CU-97), modificarlos a mano (CU-91), cargarlos cuando el sistema lo pide
(CU-91, carga automática) y la propuesta de lotes al fraccionar (CU-91, secuencia
alternativa 1) — Gestión Gama.

Pruebas de integración y funcionales: cada una usa la pantalla con el cliente de
pruebas de Django, como lo haría el navegador, y verifica lo que recibe el usuario
(la página), lo que queda en la base y lo que se anuncia para las notificaciones.

Fuentes: CU-97, CU-91, los contratos CO-103 a CO-106 y CO-110 y sus DSD, el DSS de
CU-91, RNF-05, RNF-07, RNF-10, RF-20, RF-21 y las decisiones del autor D-157,
D-159, D-160, D-166, D-184, D-235, D-236 a D-244, D-248, D-250 a D-254 y D-256 a D-259.

La lista de la ventana de modificación la guarda el servidor, en la sesión del
usuario, una por descuento (D-244): se arma al abrir la ventana, "+" envía solo la
cantidad y la fecha del lote nuevo, "-" solo el identificador del lote y
"Confirmar" nada. Por eso cada prueba abre primero la ventana.

Del código existente se toman solo el nombre de la URL de la pantalla de
descuentos y el dato "form" que la ventana entrega a la plantilla. Las URL, los
nombres de los datos (cantidad, fecha, quitar) y el dato "lotes" de la ventana
(cada lote con su identificador, su cantidad y su fecha) son los acordados (D-243).

Los mensajes se reconocen por una frase clave, no por su texto completo (D-83):
  "cargados con éxito"   los lotes se guardaron (CU-91 paso 6)
  "faltan cargar"        quedan unidades sin cargar (CU-91 excepción 5)
  "vuelva a abrir"       la lista de la ventana ya no está (D-244)
  "no se pudo"           falla inesperada al guardar
  "no tiene acceso"      falta el permiso que corresponde
  "no existe"            el descuento no existe, está dado de baja o es por plazo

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
from apps.descuentos.models import DescPorExpiracion, Descuento, Lote
from apps.descuentos.servicios import solicitar_carga_de_lotes
from apps.inventario.models import ProductoEmpaquetado, ProductoFraccionado
from apps.usuarios.models import Usuario
from apps.usuarios.servicios import PERMISOS_PROVISORIOS

URL_VER = "descuentos:ver_lotes"  # botón "Ver (N)" de la pestaña por expiración
URL_MODIFICAR = "descuentos:modificar_lotes"  # botón "Modificar lotes"
URL_AGREGAR = "descuentos:agregar_lote"  # botón "+"
URL_QUITAR = "descuentos:quitar_lote"  # botón "-" de cada lote
URL_CONFIRMAR = "descuentos:aplicar_lotes"  # "Confirmar": guarda
URL_CARGAR = "descuentos:cargar_lotes"  # la carga automática, que pide el sistema
URL_PROPUESTA = "descuentos:propuesta_lotes"  # la propuesta de lotes, al fraccionar
URL_ACEPTAR = "descuentos:aceptar_propuesta"  # "Aceptar" de la propuesta
URL_DESCUENTOS = "descuentos:descuentos"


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


def pedir(cliente, url, descuento):
    return cliente.get(reverse(url, args=[descuento.pk]), HTTP_HX_REQUEST="true")


def enviar(cliente, url, descuento, **datos):
    """Envía un pedido de la ventana de modificación (pedido de HTMX)."""
    return cliente.post(reverse(url, args=[descuento.pk]), datos, HTTP_HX_REQUEST="true")


def agregar(cliente, descuento, cantidad, fecha):
    """Presiona "+" con la cantidad y la fecha (una fecha, como la envía el calendario)."""
    if not isinstance(fecha, str):
        fecha = fecha.isoformat()
    return enviar(cliente, URL_AGREGAR, descuento, cantidad=cantidad, fecha=fecha)


def lista(respuesta):
    """La lista de la ventana de modificación, como (cantidad, fecha)."""
    return [(lote["cantidad"], lote["fecha"]) for lote in respuesta.context["lotes"]]


def identificadores(respuesta):
    return [lote["id"] for lote in respuesta.context["lotes"]]


def guardados(descuento):
    """Los lotes guardados del descuento, como (cantidad, fecha)."""
    return [(lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.lotes.all()]


def errores(respuesta):
    """Errores del formulario del lote, por campo."""
    return respuesta.context["form"].errors


def recarga(respuesta):
    return respuesta.headers.get("HX-Refresh") == "true"


def pestana_expiracion(cliente):
    return pagina(cliente.get(reverse(URL_DESCUENTOS), {"pestana": "expiracion"}))


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def usuario(db):
    """Empleado activo: tiene los permisos de ver los descuentos y de cargar lotes."""
    return Usuario.objects.create(email="empleado@gama.com", rol="empleado", is_active=True)


@pytest.fixture
def cliente(client, usuario):
    client.force_login(usuario)
    return client


@pytest.fixture
def sin_permiso_de_lotes():
    """El empleado conserva el permiso de ver los descuentos, pero no el de cargar lotes."""
    with patch.dict(PERMISOS_PROVISORIOS, {"descuentos.cargar_lotes": set()}):
        yield


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def con_lotes(desc_expiracion):
    """
    "Vencimiento latex" (25 %, 10 días) de LAT004 (stock 30, precio 2240,00) con
    lotes de 20 unidades (vence en 60 días) y 10 (vence en 5): todo cargado.
    """
    desc_expiracion.asociar_lotes([(Decimal("20"), en(60)), (Decimal("10"), en(5))])
    return desc_expiracion


@pytest.fixture
def con_faltantes(desc_expiracion):
    """
    "Vencimiento latex" con un lote de 30 unidades (vence en 60 días); un proceso
    llevó el stock de LAT004 a 50, así que faltan 20 por cargar.
    """
    desc_expiracion.asociar_lotes([(Decimal("30"), en(60))])
    ProductoEmpaquetado.objects.filter(pk=desc_expiracion.producto_id).update(
        cant_stock=Decimal("50")
    )
    return desc_expiracion


# ############################################################################
# 16. VER Y MODIFICAR LOS LOTES — CU-97, CU-91, CO-103 a CO-106, CO-110, D-236 a D-244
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
    def test_sin_sesion_se_pide_iniciar_sesion(self, client, desc_expiracion, url, metodo):
        """[CP-449]"""
        respuesta = getattr(client, metodo)(reverse(url, args=[desc_expiracion.pk]))

        assert respuesta.status_code == 302
        assert respuesta.url.startswith(reverse("usuarios:login"))

    def test_sin_el_permiso_de_ver_los_descuentos(self, cliente, con_lotes):
        """[CP-450]"""
        with patch.dict(PERMISOS_PROVISORIOS, {"descuentos.ver_descuentos": set()}):
            contenido = pagina(pedir(cliente, URL_VER, con_lotes))

        assert "no tiene acceso" in contenido
        assert "latex interior 4 l" not in contenido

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
            assert "no tiene acceso" in pagina(respuesta)
        assert guardados(con_lotes) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]
        assert anuncios == []

    @pytest.mark.parametrize("caso", ["inexistente", "dado_de_baja", "por_plazo"])
    def test_descuento_que_no_admite_los_lotes(self, cliente, desc_expiracion, desc_plazo, caso):
        """[CP-453]"""
        descuento = {"inexistente": Descuento(pk=999999), "por_plazo": desc_plazo}.get(
            caso, desc_expiracion
        )
        if caso == "dado_de_baja":
            Descuento.objects.filter(pk=desc_expiracion.pk).update(baja=True)

        respuestas = [
            pedir(cliente, URL_VER, descuento),
            pedir(cliente, URL_MODIFICAR, descuento),
            agregar(cliente, descuento, "30", en(9)),
            enviar(cliente, URL_CONFIRMAR, descuento),
        ]

        for respuesta in respuestas:
            assert "no existe" in pagina(respuesta)
        assert not Lote.objects.exists()


class TestVerLotes:
    def test_ver_cuenta_los_lotes_y_avisa_lo_que_falta_cargar(self, cliente, con_faltantes):
        """[CP-454]"""
        contenido = pestana_expiracion(cliente)

        # El botón apunta exactamente a la ventana de los lotes, no a otra que empiece igual.
        assert f'hx-get="{reverse(URL_VER, args=[con_faltantes.pk])}"' in contenido
        assert "ver (1)" in contenido
        assert "faltan cargar 20 unidades" in contenido  # el aviso, a la izquierda de "Ver"

    def test_sin_unidades_por_cargar_no_hay_aviso(self, cliente, con_lotes):
        """[CP-454]"""
        contenido = pestana_expiracion(cliente)

        assert "ver (2)" in contenido
        assert "faltan cargar" not in contenido

    def test_muestra_el_producto_y_sus_lotes(self, cliente, con_lotes):
        """[CP-455]"""
        contenido = pagina(pedir(cliente, URL_VER, con_lotes))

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

    def test_sin_lotes_cargados(self, cliente, desc_expiracion):
        """[CP-456]"""
        contenido = pagina(pedir(cliente, URL_VER, desc_expiracion))

        assert "no tiene lotes cargados" in contenido
        assert reverse(URL_MODIFICAR, args=[desc_expiracion.pk]) in contenido


class TestModificarLotes:
    def test_la_ventana_empieza_con_los_lotes_guardados(self, cliente, con_faltantes):
        """[CP-457]"""
        respuesta = pedir(cliente, URL_MODIFICAR, con_faltantes)

        guardado = con_faltantes.lotes.get()
        assert lista(respuesta) == [(Decimal("30"), en(60))]
        assert identificadores(respuesta) == [str(guardado.pk)]  # un lote guardado, con su id
        contenido = pagina(respuesta)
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
        if lote == "guardado":
            quitar = str(con_lotes.lotes.get(fecha_expiracion=en(5)).pk)
            esperado, por_cargar = [(Decimal("20"), en(60))], "por cargar: 10"
        else:
            enviar(
                cliente,
                URL_QUITAR,
                con_lotes,
                quitar=str(con_lotes.lotes.get(fecha_expiracion=en(5)).pk),
            )
            agregar(cliente, con_lotes, "4", en(9))  # nuevo-1
            quitar = "nuevo-1"
            esperado, por_cargar = [(Decimal("20"), en(60))], "por cargar: 10"

        respuesta = enviar(cliente, URL_QUITAR, con_lotes, quitar=quitar)

        assert lista(respuesta) == esperado
        assert por_cargar in pagina(respuesta)
        assert guardados(con_lotes) == [
            (Decimal("10"), en(5)),
            (Decimal("20"), en(60)),
        ]  # nada se guarda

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
    def test_valores_limite_validos(self, cliente, con_faltantes, fraccionado_por_peso, caso):
        """[CP-462]"""
        if caso == "hoy":
            descuento, cantidad, fecha = con_faltantes, "20", en(0)
            esperado = [(Decimal("20"), en(0)), (Decimal("30"), en(60))]
        else:
            descuento = DescPorExpiracion.crear("Vto cemento suelto", 40, 5, fraccionado_por_peso)
            cantidad, fecha = "12.25", en(30)
            esperado = [(Decimal("12.25"), en(30))]
        pedir(cliente, URL_MODIFICAR, descuento)

        respuesta = agregar(cliente, descuento, cantidad, fecha)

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

    def test_confirmar_guarda_los_lotes(self, cliente, usuario, con_faltantes, anuncios):
        """[CP-463]"""
        pedir(cliente, URL_MODIFICAR, con_faltantes)
        agregar(cliente, con_faltantes, "20", en(5))

        respuesta = enviar(cliente, URL_CONFIRMAR, con_faltantes)

        assert guardados(con_faltantes) == [(Decimal("20"), en(5)), (Decimal("30"), en(60))]
        con_faltantes.refresh_from_db()
        assert con_faltantes.estado_desc == "Activo"  # un lote vence dentro de la anticipación
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Carga de lotes",
                "detalle": "Vencimiento latex",
                "exito": True,
                "error": None,
            }
        ]
        assert recarga(respuesta)
        contenido = pestana_expiracion(cliente)
        mensaje = "lotes de &quot;vencimiento latex&quot; cargados con éxito"
        assert mensaje in contenido
        assert contenido.index(mensaje) < contenido.index('id="tabla-descuentos"')

    @pytest.mark.parametrize("caso", ["faltan", "sobran", "vencido"])
    def test_confirmar_una_lista_que_no_se_puede_guardar(
        self, cliente, con_faltantes, anuncios, caso
    ):
        """[CP-464]"""
        producto = ProductoEmpaquetado.objects.filter(pk=con_faltantes.producto_id)
        if caso == "vencido":
            # Un lote que venció ayer y la tarea diaria todavía no eliminó.
            Lote.objects.create(
                descuento=con_faltantes, cant_unidades=Decimal("20"), fecha_expiracion=en(-1)
            )
        pedir(cliente, URL_MODIFICAR, con_faltantes)
        if caso == "sobran":
            agregar(cliente, con_faltantes, "20", en(5))
            producto.update(cant_stock=Decimal("45"))  # mientras tanto, una venta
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
                "detalle": "Vencimiento latex",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert recarga(respuesta)
        assert "no se pudo" in pestana_expiracion(cliente)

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


# ############################################################################
# 17. CARGA AUTOMÁTICA DE LOS LOTES — CU-91, RNF-05, D-250 a D-254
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
        assert "cargar lotes de vencimiento latex" in contenido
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

    @pytest.mark.parametrize("caso", ["sin_sesion", "sin_permiso", "dado_de_baja", "por_plazo"])
    def test_acceso_a_la_carga_automatica(
        self, request, client, cliente, desc_expiracion, desc_plazo, caso
    ):
        """[CP-479]"""
        descuento = desc_plazo if caso == "por_plazo" else desc_expiracion
        if caso == "sin_sesion":
            client.logout()
        elif caso == "sin_permiso":
            request.getfixturevalue("sin_permiso_de_lotes")
        elif caso == "dado_de_baja":
            Descuento.objects.filter(pk=desc_expiracion.pk).update(baja=True)

        respuesta = pedir(client, URL_CARGAR, descuento)

        if caso == "sin_sesion":
            # Es un pedido de HTMX: lleva la página entera al inicio de sesión (D-246).
            destino = reverse("usuarios:login") + "?sesion_vencida=1"
            assert respuesta.headers.get("HX-Redirect") == destino
        else:
            aviso = "no tiene acceso" if caso == "sin_permiso" else "no existe"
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
                "detalle": "Vencimiento latex",
                "exito": True,
                "error": None,
            }
        ]
        # Pedida desde una pantalla sin un paso siguiente: la recarga.
        assert recarga(respuesta)
        assert "cargados con éxito" in pestana_expiracion(cliente)


# ############################################################################
# 18. PROPUESTA DE LOTES AL FRACCIONAR — CU-91 secuencia alternativa 1, RNF-05,
#     D-72, D-73, D-256 a D-259
# ############################################################################


def pedir_carga(cliente, usuario, producto, propuesta):
    """
    Lo que hace la pantalla de fraccionar después de fraccionar: pide la carga de
    los lotes del fraccionado con la propuesta (DEP-07b), en la sesión del
    usuario. Devuelve la dirección que recibe.
    """
    pedido = RequestFactory().post("/")
    pedido.user = usuario
    pedido.session = cliente.session
    direccion = solicitar_carga_de_lotes(pedido, producto, propuesta)
    pedido.session.save()
    return direccion


@pytest.fixture
def con_aumento(fraccionado_por_peso):
    """
    "Vto cemento suelto" (40 %, 5 días) de CEM001F, con un lote de 37,5 kg (vence
    en 60 días); se fraccionaron 2 bolsas de CEM001 (50 kg): faltan 50 por cargar.
    """
    descuento = DescPorExpiracion.crear("Vto cemento suelto", 40, 5, fraccionado_por_peso)
    descuento.asociar_lotes([(Decimal("37.5"), en(60))])
    ProductoFraccionado.objects.filter(pk=fraccionado_por_peso.pk).update(
        cant_stock=Decimal("87.5")
    )
    return descuento


class TestPropuestaDeLotes:
    def test_la_ventana_de_la_propuesta(self, cliente, usuario, con_aumento):
        """[CP-484]"""
        direccion = pedir_carga(cliente, usuario, con_aumento.producto, [(en(20), Decimal("50"))])

        contenido = pagina(cliente.get(direccion, HTTP_HX_REQUEST="true"))

        assert "lotes propuestos para vto cemento suelto" in contenido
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
        direccion = pedir_carga(
            cliente, usuario, con_aumento.producto, [(en(vence), Decimal("50"))]
        )
        cliente.get(direccion, HTTP_HX_REQUEST="true")

        respuesta = enviar(cliente, URL_ACEPTAR, con_aumento)

        # Se suma a los lotes que ya tenía; la misma fecha, en un solo lote.
        assert guardados(con_aumento) == esperado
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Carga de lotes",
                "detalle": "Vto cemento suelto",
                "exito": True,
                "error": None,
            }
        ]
        assert recarga(respuesta)
        assert "cargados con éxito" in pestana_expiracion(cliente)

    def test_aceptar_una_propuesta_que_no_carga_todo(self, cliente, usuario, con_aumento, anuncios):
        """[CP-486]"""
        direccion = pedir_carga(cliente, usuario, con_aumento.producto, [(en(20), Decimal("30"))])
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
        pedir_carga(cliente, usuario, con_aumento.producto, [(en(20), Decimal("50"))])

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
            pedir_carga(cliente, usuario, con_aumento.producto, [(en(20), Decimal("30"))])
        if caso == "sin_sesion":
            client.logout()
        elif caso == "sin_permiso":
            request.getfixturevalue("sin_permiso_de_lotes")
        elif caso == "dado_de_baja":
            Descuento.objects.filter(pk=con_aumento.pk).update(baja=True)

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
                    "dado_de_baja": "no existe",
                    "sin_propuesta": "vuelva a abrir",
                }[caso]
                assert aviso in pagina(respuesta)
        assert guardados(con_aumento) == [(Decimal("37.5"), en(60))]

    def test_falla_inesperada_al_aceptar(self, cliente, usuario, con_aumento, anuncios):
        """[CP-489]"""
        direccion = pedir_carga(cliente, usuario, con_aumento.producto, [(en(20), Decimal("50"))])
        cliente.get(direccion, HTTP_HX_REQUEST="true")

        with patch.object(Lote, "save", side_effect=DatabaseError("conexión perdida")):
            respuesta = enviar(cliente, URL_ACEPTAR, con_aumento)

        assert guardados(con_aumento) == [(Decimal("37.5"), en(60))]
        assert anuncios == [
            {
                "usuario": usuario,
                "operacion": "Carga de lotes",
                "detalle": "Vto cemento suelto",
                "exito": False,
                "error": "conexión perdida",
            }
        ]
        assert recarga(respuesta)
        assert "no se pudo" in pestana_expiracion(cliente)
