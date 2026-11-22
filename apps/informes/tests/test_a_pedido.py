"""
Pruebas del informe a pedido (paso 6 de informes) — Gestión Gama.

Pruebas de integración: piden las ventanas y confirman con el cliente de
pruebas de Django, como lo hace el navegador con HTMX, y verifican lo que
recibe la gerente. La tarea de Celery corre en el momento (como en todas las
pruebas); la generación es la real, con los archivos en una carpeta temporal;
los correos quedan en el buzón de pruebas y las notificaciones, en un oyente
de prueba del anuncio de operaciones. Las fallas se simulan.

Fuentes: CU-55, RF-16 y las decisiones del autor D-1115 a D-1122
(docs/Informes/pruebas/PRUEBAS_informes_a_pedido.md), con D-1086 y D-1106.

Los nombres nuevos: las direcciones informes:nuevo_informe (la ventana del
período), informes:confirmar_informe ("Aceptar"), informes:volver_informe
("Cancelar" de la confirmación) e informes:aplicar_informe ("Confirmar"); los
campos mes_inicio y mes_finalizacion; y la tarea generar_informe_a_pedido.
"""

import html
import re
from datetime import date, timedelta
from unittest.mock import patch

import pytest
from django.core import mail
from django.core.cache import cache
from django.urls import reverse
from freezegun import freeze_time

from apps.informes import tasks
from apps.informes.models import InformeVenta
from apps.roles.models import Permiso, Rol
from apps.usuarios.tests.ayudantes import crear_usuario

from .conftest import en_hora
from .test_automatico import anuncios  # noqa: F401

URL_INFORMES = "informes:informes"
URL_NUEVO = "informes:nuevo_informe"  # "Generar informe": la ventana del período
URL_CONFIRMAR = "informes:confirmar_informe"  # "Aceptar"
URL_VOLVER = "informes:volver_informe"  # "Cancelar" de la confirmación
URL_APLICAR = "informes:aplicar_informe"  # "Confirmar"

AHORA = en_hora(21, 11, 10, 0)
SIN_ACCESO = "No tiene acceso a los informes."
TITULO = "Seleccione un período en meses para generar el informe"
UNO_A_LA_VEZ = "Ya se está generando un informe. Espere a que termine para pedir otro."
GENERADO = "Informe de ventas generado"
SIN_ENVIAR = "Informe de ventas sin enviar"
NO_GENERADO = "Informe de ventas no generado"


def generando(desde, hasta):
    return (
        f"Se está generando el informe de {desde} a {hasta}. Cuando esté listo, le llegará "
        "por correo y aparecerá en esta lista."
    )


def pregunta(desde, hasta):
    return (
        f"¿Está seguro que desea generar un informe de venta desde {desde} hasta {hasta}? "
        "Una vez creado, el informe no podrá ser borrado."
    )


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    """El texto visible de la respuesta, con los espacios normalizados."""
    contenido = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", html.unescape(contenido)).strip()


def pedir(cliente, url, inicio=None, finalizacion=None):
    """Un pedido de HTMX: GET para abrir la ventana, POST con los meses para lo demás."""
    if url == URL_NUEVO:
        return cliente.get(reverse(url), HTTP_HX_REQUEST="true")
    datos = {"mes_inicio": inicio, "mes_finalizacion": finalizacion}
    return cliente.post(reverse(url), datos, HTTP_HX_REQUEST="true")


def valor(respuesta, campo):
    """Lo escrito en el campo de la ventana, o None si no está."""
    encontrado = re.search(
        rf'<input\b[^>]*name="{campo}"[^>]*value="([^"]*)"', respuesta.content.decode()
    )
    return html.unescape(encontrado.group(1)) if encontrado else None


def generar(cliente, inicio, finalizacion):
    """Escribe los meses, toca "Aceptar" y "Confirmar"."""
    pregunta_de_confirmacion = pedir(cliente, URL_CONFIRMAR, inicio, finalizacion)
    assert "¿Está seguro que desea generar un informe de venta" in texto(pregunta_de_confirmacion)
    return pedir(cliente, URL_APLICAR, inicio, finalizacion)


def avisos(recibidos, operacion):
    return [a for a in recibidos if a["operacion"] == operacion]


def del_gerente_solo_para_el_gerente(aviso, gerente):
    return aviso["usuario"] == gerente and aviso.get("solo_gerente") is True


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def reloj():
    """El reloj, el 21/11/2026 a las 10:00; la caché, vacía en cada prueba."""
    cache.clear()
    with freeze_time(AHORA) as congelado:
        yield congelado
    cache.clear()


@pytest.fixture
def navegador(client, gerente, reloj):
    """El navegador con la sesión de la gerente, iniciada a la hora del reloj."""
    client.force_login(gerente)
    return client


# ############################################################################
# 1. EL BOTÓN Y LOS MESES — D-1115 a D-1117
# ############################################################################


@pytest.mark.django_db
class TestElBotonYLosMeses:
    def test_el_boton_y_la_ventana(self, client, gerente):
        """[CP-2026]"""
        client.force_login(gerente)
        pantalla = client.get(reverse(URL_INFORMES)).content.decode()
        boton = re.search(r"<button\b[^>]*>(?:(?!</button>).)*Generar informe", pantalla, re.S)
        assert boton is not None
        assert f'hx-get="{reverse(URL_NUEVO)}"' in boton.group(0)

        ventana = pedir(client, URL_NUEVO)
        contenido = texto(ventana)
        for parte in (
            TITULO,
            "Mínimo 2 meses, máximo 12.",
            "Mes de inicio",
            "Mes de finalización",
            "Aceptar",
            "Cancelar",
        ):
            assert parte in contenido
        assert ventana.content.decode().count('placeholder="MM/AAAA"') == 2
        # "Aceptar" muestra la pantalla de carga mientras se controlan los meses
        # (corrección del autor, 22/11/2026): el formulario no la desactiva.
        formulario = re.search(
            rf'<form\b[^>]*hx-post="{reverse(URL_CONFIRMAR)}"[^>]*>', ventana.content.decode()
        )
        assert formulario is not None
        assert "data-sin-carga" not in formulario.group(0)

        todos = Rol.crear("Encargado general", "Tiene todos los permisos.", Permiso.objects.all())
        empleado = crear_usuario(roles=[todos], correo_usuario="cajero1@gama.com")
        client.force_login(empleado)
        for url in (URL_NUEVO, URL_CONFIRMAR, URL_VOLVER, URL_APLICAR):
            respuesta = pedir(client, url, "09/2026", "10/2026")
            assert SIN_ACCESO in texto(respuesta)
            assert TITULO not in texto(respuesta)
        assert InformeVenta.objects.count() == 0
        assert mail.outbox == []

    @pytest.mark.parametrize(
        ("inicio", "finalizacion", "error_inicio", "error_finalizacion"),
        [
            ("", "", "Ingrese el mes de inicio.", "Ingrese el mes de finalización."),
            (
                "5/2026",
                "10/26",
                "El mes de inicio debe tener el formato MM/AAAA.",
                "El mes de finalización debe tener el formato MM/AAAA.",
            ),
            (
                "mayo/2026",
                "10-2026",
                "El mes de inicio debe tener el formato MM/AAAA.",
                "El mes de finalización debe tener el formato MM/AAAA.",
            ),
            (
                "00/2026",
                "13/2026",
                "El mes de inicio debe estar entre 01 y 12.",
                "El mes de finalización debe estar entre 01 y 12.",
            ),
            (
                "05/0000",
                "10/0000",
                "El mes de inicio debe tener el formato MM/AAAA.",
                "El mes de finalización debe tener el formato MM/AAAA.",
            ),
        ],
    )
    def test_los_meses_mal_escritos(
        self, navegador, inicio, finalizacion, error_inicio, error_finalizacion
    ):
        """[CP-2027]"""
        respuesta = pedir(navegador, URL_CONFIRMAR, inicio, finalizacion)

        contenido = texto(respuesta)
        assert error_inicio in contenido
        assert error_finalizacion in contenido
        assert TITULO in contenido
        assert "¿Está seguro" not in contenido
        assert (valor(respuesta, "mes_inicio"), valor(respuesta, "mes_finalizacion")) == (
            inicio,
            finalizacion,
        )
        assert InformeVenta.objects.count() == 0

    @pytest.mark.parametrize(
        ("inicio", "finalizacion", "error"),
        [
            ("10/2026", "09/2026", "El mes de inicio no puede ser posterior al de finalización."),
            ("10/2026", "10/2026", "El período debe abarcar de 2 a 12 meses."),
            ("10/2025", "10/2026", "El período debe abarcar de 2 a 12 meses."),
            ("10/2026", "11/2026", "El período solo puede incluir meses terminados."),
            ("11/2026", "12/2026", "El período solo puede incluir meses terminados."),
        ],
    )
    def test_los_periodos_con_error(self, navegador, inicio, finalizacion, error):
        """[CP-2028]"""
        respuesta = pedir(navegador, URL_CONFIRMAR, inicio, finalizacion)

        contenido = texto(respuesta)
        assert error in contenido
        assert TITULO in contenido
        assert "¿Está seguro" not in contenido
        assert (valor(respuesta, "mes_inicio"), valor(respuesta, "mes_finalizacion")) == (
            inicio,
            finalizacion,
        )
        assert InformeVenta.objects.count() == 0

    def test_confirmar_vuelve_a_controlar_los_meses(self, navegador):
        """[CP-2028]"""
        with patch.object(tasks.generar_informe_a_pedido, "delay") as pedida:
            respuesta = pedir(navegador, URL_APLICAR, "10/2026", "11/2026")

            contenido = texto(respuesta)
            assert "El período solo puede incluir meses terminados." in contenido
            assert TITULO in contenido
            assert respuesta.headers.get("HX-Redirect") is None
            assert pedida.call_count == 0

            # No quedó la marca: un período válido se pide enseguida.
            valida = generar(navegador, "09/2026", "10/2026")
            assert valida.headers.get("HX-Redirect") == reverse(URL_INFORMES)
            assert pedida.call_count == 1

    @pytest.mark.parametrize(
        ("inicio", "finalizacion", "desde", "hasta"),
        [
            ("09/2026", "10/2026", "septiembre del 2026", "octubre del 2026"),
            ("11/2025", "10/2026", "noviembre del 2025", "octubre del 2026"),
            ("01/1990", "02/1990", "enero del 1990", "febrero del 1990"),
        ],
    )
    def test_los_periodos_validos(self, navegador, inicio, finalizacion, desde, hasta):
        """[CP-2028]"""
        respuesta = pedir(navegador, URL_CONFIRMAR, inicio, finalizacion)

        assert pregunta(desde, hasta) in texto(respuesta)
        assert InformeVenta.objects.count() == 0

    def test_la_confirmacion_y_volver(self, navegador):
        """[CP-2029]"""
        confirmacion = pedir(navegador, URL_CONFIRMAR, "05/2026", "10/2026")
        contenido = texto(confirmacion)
        assert pregunta("mayo del 2026", "octubre del 2026") in contenido
        assert "Confirmar" in contenido
        assert "Cancelar" in contenido
        assert "modal-cerrar" not in confirmacion.content.decode()
        marcado = confirmacion.content.decode()
        for campo, mes in (("mes_inicio", "05/2026"), ("mes_finalizacion", "10/2026")):
            assert re.search(rf'<input type="hidden" name="{campo}" value="{mes}"', marcado)
        botones = re.findall(r"<button\b[^>]*>(?:(?!</button>).)*</button>", marcado, re.S)
        confirmar = next(b for b in botones if re.search(r">\s*Confirmar\s*<", b))
        cancelar = next(b for b in botones if re.search(r">\s*Cancelar\s*<", b))
        assert f'hx-post="{reverse(URL_APLICAR)}"' in confirmar
        assert f'hx-post="{reverse(URL_VOLVER)}"' in cancelar

        ventana = pedir(navegador, URL_VOLVER, "05/2026", "10/2026")
        assert TITULO in texto(ventana)
        assert (valor(ventana, "mes_inicio"), valor(ventana, "mes_finalizacion")) == (
            "05/2026",
            "10/2026",
        )
        assert InformeVenta.objects.count() == 0
        assert mail.outbox == []


# ############################################################################
# 2. LA GENERACIÓN — D-1118 a D-1121
# ############################################################################


@pytest.mark.django_db
class TestLaGeneracion:
    def test_generar_un_informe_a_pedido(
        self, navegador, gerente, ventas, reservas, anuncios, archivos_temporales  # noqa: F811
    ):
        """[CP-2030]"""
        respuesta = generar(navegador, "09/2026", "10/2026")

        assert respuesta.headers.get("HX-Redirect") == reverse(URL_INFORMES)
        pantalla = texto(navegador.get(reverse(URL_INFORMES)))
        assert generando("septiembre del 2026", "octubre del 2026") in pantalla

        [informe] = InformeVenta.objects.all()
        assert (
            informe.cod_informe,
            informe.es_automatico,
            informe.usuario,
            informe.fecha_hora_creacion,
            informe.periodo_desde,
            informe.periodo_hasta,
        ) == ("INF-00000001", False, gerente, AHORA, date(2026, 9, 1), date(2026, 10, 31))
        assert sorted(v.venta.cod_venta for v in informe.ventas.all()) == [
            "VTA-00000001",
            "VTA-00000002",
        ]
        assert sorted(r.reserva.cod_reserva for r in informe.reservas.all()) == [
            "RVA-00000001",
            "RVA-00000002",
        ]
        contenido = (archivos_temporales / informe.archivo.name).read_bytes()

        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Informe de ventas — Septiembre 2026 a Octubre 2026"
        assert (
            "Se generó el informe de ventas INF-00000001, del 01/09/2026 al 31/10/2026, a "
            "pedido de Gabriela Gómez. Lo encontrás adjunto y en la pantalla de informes."
        ) in correo.body
        [(nombre, adjunto, tipo)] = correo.attachments
        assert (nombre, tipo) == ("INF-00000001.pdf", "application/pdf")
        assert adjunto == contenido

        [aviso] = avisos(anuncios, GENERADO)
        assert aviso["detalle"] == "INF-00000001 (septiembre 2026 a octubre 2026)"
        assert del_gerente_solo_para_el_gerente(aviso, gerente)

        lista = navegador.get(reverse(URL_INFORMES))
        assert "INF-00000001 A pedido Septiembre 2026 a Octubre 2026" in texto(lista)
        assert "Gabriela Gómez" in texto(lista)

        otra = generar(navegador, "09/2026", "10/2026")
        assert otra.headers.get("HX-Redirect") == reverse(URL_INFORMES)
        assert UNO_A_LA_VEZ not in texto(otra)
        assert InformeVenta.objects.filter(cod_informe="INF-00000002").exists()

    def test_un_periodo_sin_operaciones(
        self, navegador, gerente, ventas, reservas, anuncios, archivos_temporales  # noqa: F811
    ):
        """[CP-2031]"""
        generar(navegador, "01/1990", "02/1990")

        [informe] = InformeVenta.objects.all()
        assert (informe.periodo_desde, informe.periodo_hasta) == (
            date(1990, 1, 1),
            date(1990, 2, 28),
        )
        assert (informe.ventas.count(), informe.reservas.count()) == (0, 0)
        assert (archivos_temporales / informe.archivo.name).exists()
        [correo] = mail.outbox
        assert correo.subject == "Informe de ventas — Enero 1990 a Febrero 1990"
        assert correo.attachments[0][0] == "INF-00000001.pdf"
        assert len(avisos(anuncios, GENERADO)) == 1

    def test_si_falla_el_correo(
        self, navegador, gerente, ventas, reservas, anuncios, archivos_temporales  # noqa: F811
    ):
        """[CP-2032]"""
        with patch("django.core.mail.EmailMessage.send", side_effect=ConnectionError("sin red")):
            generar(navegador, "09/2026", "10/2026")

        [informe] = InformeVenta.objects.all()
        assert (archivos_temporales / informe.archivo.name).exists()
        assert mail.outbox == []
        [aviso] = avisos(anuncios, SIN_ENVIAR)
        assert aviso["detalle"] == (
            "El informe INF-00000001 (septiembre 2026 a octubre 2026) se guardó, pero no se "
            "pudo enviar por correo: consúltelo desde la pantalla de informes."
        )
        assert del_gerente_solo_para_el_gerente(aviso, gerente)
        assert avisos(anuncios, GENERADO) == []

        otra = generar(navegador, "09/2026", "10/2026")
        assert UNO_A_LA_VEZ not in texto(otra)
        assert InformeVenta.objects.filter(cod_informe="INF-00000002").exists()

    def test_si_falla_la_generacion(
        self, navegador, gerente, ventas, reservas, anuncios, archivos_temporales  # noqa: F811
    ):
        """[CP-2033]"""
        with patch("weasyprint.HTML.write_pdf", side_effect=RuntimeError("falla el PDF")):
            generar(navegador, "09/2026", "10/2026")

        assert InformeVenta.objects.count() == 0
        carpeta = archivos_temporales / "informes"
        assert not carpeta.exists() or not any(carpeta.iterdir())
        [aviso] = avisos(anuncios, NO_GENERADO)
        assert aviso["detalle"] == (
            "No se pudo generar el informe de septiembre 2026 a octubre 2026: vuelva a pedirlo "
            "desde la pantalla de informes."
        )
        assert del_gerente_solo_para_el_gerente(aviso, gerente)
        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Informe de ventas no generado — Septiembre 2026 a Octubre 2026"
        assert (
            "No se pudo generar el informe de ventas de septiembre del 2026 a octubre del 2026. "
            "Vuelva a pedirlo desde la pantalla de informes."
        ) in correo.body
        assert correo.attachments == []

        otra = generar(navegador, "09/2026", "10/2026")
        assert UNO_A_LA_VEZ not in texto(otra)
        [informe] = InformeVenta.objects.all()
        assert informe.cod_informe == "INF-00000001"

    def test_un_informe_a_la_vez(self, navegador, reloj):
        """[CP-2034]"""
        with patch.object(tasks.generar_informe_a_pedido, "delay") as pedida:
            primera = generar(navegador, "09/2026", "10/2026")
            assert primera.headers.get("HX-Redirect") == reverse(URL_INFORMES)
            assert pedida.call_count == 1

            reloj.move_to(AHORA + timedelta(minutes=4, seconds=59))
            segunda = generar(navegador, "09/2026", "10/2026")
            assert UNO_A_LA_VEZ in texto(segunda)
            assert segunda.headers.get("HX-Redirect") is None
            assert pedida.call_count == 1

            reloj.move_to(AHORA + timedelta(minutes=5, seconds=1))
            tercera = generar(navegador, "09/2026", "10/2026")
            assert tercera.headers.get("HX-Redirect") == reverse(URL_INFORMES)
            assert pedida.call_count == 2
            pantalla = texto(navegador.get(reverse(URL_INFORMES)))
            assert generando("septiembre del 2026", "octubre del 2026") in pantalla
        assert InformeVenta.objects.count() == 0


# ############################################################################
# 3. EL RECORRIDO COMPLETO — D-1127
# ############################################################################


@pytest.mark.django_db
class TestElRecorrido:
    def test_recorrido_completo_de_cu_55(
        self, navegador, gerente, ventas, reservas, anuncios, archivos_temporales  # noqa: F811
    ):
        """[CP-2039]"""
        # Paso 1: "Generar informe" abre la ventana del período.
        assert "Generar informe" in texto(navegador.get(reverse(URL_INFORMES)))
        assert TITULO in texto(pedir(navegador, URL_NUEVO))

        # Paso 2: "Aceptar" con los meses pide la confirmación.
        confirmacion = pedir(navegador, URL_CONFIRMAR, "09/2026", "10/2026")
        assert pregunta("septiembre del 2026", "octubre del 2026") in texto(confirmacion)
        assert InformeVenta.objects.count() == 0

        # Paso 3: "Confirmar" recarga la pantalla con el mensaje; el informe
        # se genera, llega por correo y se notifica.
        respuesta = pedir(navegador, URL_APLICAR, "09/2026", "10/2026")
        assert respuesta.headers.get("HX-Redirect") == reverse(URL_INFORMES)
        pantalla = texto(navegador.get(reverse(URL_INFORMES)))
        assert generando("septiembre del 2026", "octubre del 2026") in pantalla

        [informe] = InformeVenta.objects.all()
        assert (
            informe.cod_informe,
            informe.es_automatico,
            informe.usuario,
            informe.periodo_desde,
            informe.periodo_hasta,
        ) == ("INF-00000001", False, gerente, date(2026, 9, 1), date(2026, 10, 31))
        contenido = (archivos_temporales / informe.archivo.name).read_bytes()
        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Informe de ventas — Septiembre 2026 a Octubre 2026"
        [(nombre, adjunto, tipo)] = correo.attachments
        assert (nombre, adjunto, tipo) == ("INF-00000001.pdf", contenido, "application/pdf")
        assert len(avisos(anuncios, GENERADO)) == 1

        # Paso 4: el informe está en la lista.
        lista = texto(navegador.get(reverse(URL_INFORMES)))
        assert "INF-00000001 A pedido Septiembre 2026 a Octubre 2026" in lista
        assert "Gabriela Gómez" in lista
