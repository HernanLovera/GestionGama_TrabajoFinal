"""
Pruebas de generar el reporte de auditoría (paso 6 de auditoría) — Gestión
Gama.

Pruebas de integración: piden las ventanas y confirman con el cliente de
pruebas de Django, como lo hace el navegador con HTMX, y verifican lo que
recibe la gerente. La tarea de Celery corre en el momento (como en todas las
pruebas), salvo donde se registra el pedido sin correrla; la generación es la
real, con los archivos en una carpeta temporal; los correos quedan en el buzón
de pruebas y las notificaciones, en un oyente de prueba del anuncio de
operaciones. Las fallas se simulan.

Fuentes: CU-60, CO-70, RNF-01, RNF-02 y las decisiones del autor D-1223 a
D-1231 (docs/Auditoria/pruebas/PRUEBAS_auditoria_generar_reporte.md), con
D-1133, D-1180, D-1207 y el informe a pedido (D-1115 a D-1122).

Los nombres nuevos: las direcciones auditoria:nuevo_reporte (la ventana del
rango), auditoria:confirmar_reporte ("Aceptar"), auditoria:volver_reporte
("Cancelar" de la confirmación) y auditoria:aplicar_reporte ("Confirmar"); los
campos fecha_inicio y fecha_finalizacion; ReporteAuditoria.generar(desde,
hasta, usuario); y la tarea generar_reporte(desde, hasta, usuario_pk), en
apps/auditoria/tasks.py, con la marca MARCA_REPORTE.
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

from apps.auditoria import tasks
from apps.auditoria.models import LogAuditoria, LogReporte, ReporteAuditoria
from apps.auditoria.reporte import html_del_reporte, logs_del_periodo
from apps.comun.operaciones import operacion_realizada

from . import test_vistas_logs as pantalla
from .test_vistas_logs import guardar, momento

URL_REPORTES = "auditoria:reportes"
URL_NUEVO = "auditoria:nuevo_reporte"  # "Generar reporte": la ventana del rango
URL_CONFIRMAR = "auditoria:confirmar_reporte"  # "Aceptar"
URL_VOLVER = "auditoria:volver_reporte"  # "Cancelar" de la confirmación
URL_APLICAR = "auditoria:aplicar_reporte"  # "Confirmar"

AHORA = momento(23, 11, 9, 10, 15)
SIN_ACCESO = "No tiene acceso a los reportes de auditoría."
UNO_A_LA_VEZ = "Ya se está generando un reporte. Espere a que termine para pedir otro."
GENERADO = "Reporte de auditoría generado"
SIN_ENVIAR = "Reporte de auditoría sin enviar"
NO_GENERADO = "Reporte de auditoría no generado"
PREGUNTA = (
    "¿Está seguro que desea generar un reporte de auditoría desde el 16/11/2026 hasta el "
    "22/11/2026? Una vez creado, el reporte no podrá ser borrado."
)
GENERANDO = (
    "Se está generando el reporte del 16/11/2026 al 22/11/2026. Cuando esté listo, le llegará "
    "por correo y aparecerá en esta lista."
)
NO_SE_PUDO = (
    "No se pudo generar el reporte de auditoría del 16/11/2026 al 22/11/2026. Vuelva a pedirlo "
    "desde la pantalla de reportes."
)

# El empleado de la pantalla de logs; la gerente es la del conftest.
martin = pantalla.martin


# ---------------------------------------------------------------------------- ayudas


def texto(respuesta):
    """El texto visible de la respuesta, con los espacios normalizados."""
    contenido = re.sub(r"<[^>]+>", " ", respuesta.content.decode())
    return re.sub(r"\s+", " ", html.unescape(contenido)).strip()


def pedir(cliente, url, inicio=None, finalizacion=None):
    """Un pedido de HTMX: GET para abrir la ventana, POST con las fechas para lo demás."""
    if url == URL_NUEVO:
        return cliente.get(reverse(url), HTTP_HX_REQUEST="true")
    datos = {"fecha_inicio": inicio or "", "fecha_finalizacion": finalizacion or ""}
    return cliente.post(reverse(url), datos, HTTP_HX_REQUEST="true")


def campo(respuesta, nombre):
    """El campo de la ventana con ese nombre, o None si no está."""
    encontrado = re.search(rf'<input\b[^>]*name="{nombre}"[^>]*>', respuesta.content.decode())
    return encontrado.group(0) if encontrado else None


def valor(respuesta, nombre):
    encontrado = re.search(r'value="([^"]*)"', campo(respuesta, nombre) or "")
    return encontrado.group(1) if encontrado else None


def avisos(recibidos, operacion):
    return [aviso for aviso in recibidos if aviso["operacion"] == operacion]


def del_gerente_solo_para_el_gerente(aviso, gerente):
    return aviso["usuario"] == gerente and aviso.get("solo_gerente") is True


def archivos_de_reportes(archivos):
    carpeta = archivos / "reportes"
    return sorted(ruta.name for ruta in carpeta.iterdir()) if carpeta.exists() else []


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture(autouse=True)
def reloj():
    """El reloj, el 23/11/2026 a las 09:10:15; la caché, vacía en cada prueba."""
    cache.clear()
    with freeze_time(AHORA) as congelado:
        yield congelado
    cache.clear()


@pytest.fixture
def navegador(client, gerente, reloj):
    """El navegador con la sesión de la gerente."""
    client.force_login(gerente)
    return client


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
def logs(gerente, martin):
    """Los logs 120 a 123 de la sección 1 del documento."""
    sesion = {"sesión": {"método": "Correo y contraseña", "dispositivo": "192.168.100.20"}}
    return [
        guardar(120, momento(15, 11, 23, 59, 59), "Inicio de sesión", martin, posterior=sesion),
        guardar(121, momento(16, 11, 8), "Inicio de sesión", martin, posterior=sesion),
        guardar(122, momento(22, 11, 18), "Cierre de sesión", martin),
        guardar(123, momento(23, 11, 9), "Inicio de sesión", gerente, posterior=sesion),
    ]


# ############################################################################
# 1. LAS VENTANAS — D-1223, D-1224, D-1226
# ############################################################################


@pytest.mark.django_db
class TestLasVentanas:
    def test_el_boton_y_la_ventana_del_rango(self, client, gerente, martin):
        """[CP-2184]"""
        client.force_login(gerente)
        pestana = client.get(reverse(URL_REPORTES)).content.decode()
        boton = re.search(r"<button\b[^>]*>(?:(?!</button>).)*Generar reporte", pestana, re.S)
        assert boton is not None
        assert f'hx-get="{reverse(URL_NUEVO)}"' in boton.group(0)

        ventana = pedir(client, URL_NUEVO)
        contenido = ventana.content.decode()
        assert re.search(r"<h2\b[^>]*>\s*Generar reporte\s*</h2>", contenido)
        for nombre, etiqueta in (
            ("fecha_inicio", "Fecha de inicio"),
            ("fecha_finalizacion", "Fecha de finalización"),
        ):
            assert etiqueta in texto(ventana)
            assert 'type="date"' in campo(ventana, nombre)
            assert valor(ventana, nombre) in (None, "")
        assert re.search(r"<button\b[^>]*>\s*Aceptar\s*</button>", contenido)
        assert re.search(r"<button\b[^>]*>\s*Cancelar\s*</button>", contenido)
        assert 'aria-label="Cerrar la ventana"' in contenido

        client.force_login(martin)
        with patch.object(tasks.generar_reporte, "delay") as pedida:
            for url in (URL_NUEVO, URL_CONFIRMAR, URL_VOLVER, URL_APLICAR):
                assert SIN_ACCESO in texto(pedir(client, url, "2026-11-16", "2026-11-22"))
        pedida.assert_not_called()

    @pytest.mark.parametrize(
        "inicio, finalizacion, errores",
        [
            ("", "", ["Ingrese la fecha de inicio.", "Ingrese la fecha de finalización."]),
            (
                "2026-02-31",
                "16/11/2026",
                [
                    "La fecha de inicio no es una fecha válida.",
                    "La fecha de finalización no es una fecha válida.",
                ],
            ),
            (
                "2026-11-22",
                "2026-11-16",
                ["La fecha de inicio no puede ser posterior a la de finalización."],
            ),
            ("2026-11-16", "2026-11-24", ["El rango no puede incluir fechas posteriores a hoy."]),
            ("2026-11-24", "2026-11-24", ["El rango no puede incluir fechas posteriores a hoy."]),
        ],
    )
    def test_las_validaciones_del_rango(self, navegador, inicio, finalizacion, errores):
        """[CP-2185]"""
        respuesta = pedir(navegador, URL_CONFIRMAR, inicio, finalizacion)

        for error in errores:
            assert error in texto(respuesta)
        assert "¿Está seguro" not in texto(respuesta)
        assert valor(respuesta, "fecha_inicio") == inicio
        assert valor(respuesta, "fecha_finalizacion") == finalizacion

    @pytest.mark.parametrize(
        "inicio, finalizacion",
        [
            ("2026-11-23", "2026-11-23"),
            ("2026-11-16", "2026-11-16"),
            ("2023-01-01", "2026-11-23"),
        ],
    )
    def test_los_rangos_validos(self, navegador, inicio, finalizacion):
        """[CP-2185]"""
        respuesta = pedir(navegador, URL_CONFIRMAR, inicio, finalizacion)

        assert "¿Está seguro que desea generar un reporte de auditoría" in texto(respuesta)
        assert "no es una fecha válida" not in texto(respuesta)

    def test_la_confirmacion_y_volver(self, navegador):
        """[CP-2186]"""
        with patch.object(tasks.generar_reporte, "delay") as pedida:
            confirmacion = pedir(navegador, URL_CONFIRMAR, "2026-11-16", "2026-11-22")
            contenido = confirmacion.content.decode()
            assert PREGUNTA in texto(confirmacion)
            assert re.search(r"<h2\b[^>]*>\s*Generar reporte\s*</h2>", contenido)
            assert re.search(r"<button\b[^>]*>\s*Confirmar\s*</button>", contenido)
            assert re.search(r"<button\b[^>]*>\s*Cancelar\s*</button>", contenido)
            assert 'aria-label="Cerrar la ventana"' not in contenido

            # "Cancelar" envía las fechas que la confirmación lleva ocultas.
            ocultas = dict(
                re.findall(
                    r'<input\b[^>]*type="hidden"[^>]*name="(fecha_\w+)"[^>]*value="([^"]*)"',
                    contenido,
                )
            )
            assert set(ocultas) == {"fecha_inicio", "fecha_finalizacion"}
            vuelta = pedir(
                navegador, URL_VOLVER, ocultas["fecha_inicio"], ocultas["fecha_finalizacion"]
            )
            assert valor(vuelta, "fecha_inicio") == "2026-11-16"
            assert valor(vuelta, "fecha_finalizacion") == "2026-11-22"
        pedida.assert_not_called()
        assert not ReporteAuditoria.objects.exists()


# ############################################################################
# 2. PEDIR LA GENERACIÓN — D-1227
# ############################################################################


@pytest.mark.django_db
class TestPedirLaGeneracion:
    def test_pedir_la_generacion(self, navegador, gerente):
        """[CP-2187]"""
        with patch.object(tasks.generar_reporte, "delay") as pedida:
            respuesta = pedir(navegador, URL_APLICAR, "2026-11-16", "2026-11-22")

        pedida.assert_called_once_with("2026-11-16", "2026-11-22", gerente.pk)
        assert cache.get(tasks.MARCA_REPORTE) is not None
        assert respuesta.headers.get("HX-Redirect") == reverse(URL_REPORTES)
        assert GENERANDO in texto(navegador.get(reverse(URL_REPORTES)))
        assert not ReporteAuditoria.objects.exists()

    def test_un_reporte_a_la_vez(self, navegador, reloj):
        """[CP-2188]"""
        with patch.object(tasks.generar_reporte, "delay") as pedida:
            primera = pedir(navegador, URL_APLICAR, "2026-11-16", "2026-11-22")
            assert primera.headers.get("HX-Redirect") == reverse(URL_REPORTES)

            segunda = pedir(navegador, URL_APLICAR, "2026-11-16", "2026-11-22")
            assert UNO_A_LA_VEZ in texto(segunda)
            assert segunda.headers.get("HX-Redirect") is None
            assert pedida.call_count == 1

            reloj.tick(timedelta(minutes=5, seconds=1))
            tercera = pedir(navegador, URL_APLICAR, "2026-11-16", "2026-11-22")
            assert tercera.headers.get("HX-Redirect") == reverse(URL_REPORTES)
            assert pedida.call_count == 2


# ############################################################################
# 3. LA GENERACIÓN Y SU LOG — D-1225, D-1230
# ############################################################################


@pytest.mark.django_db
class TestLaGeneracion:
    def test_generar_y_guardar_el_reporte(self, gerente, logs, archivos_temporales):
        """[CP-2189]"""
        primero = ReporteAuditoria.generar(date(2026, 11, 16), date(2026, 11, 22), gerente)

        primero.refresh_from_db()
        assert primero.cod_reporte == "RPA-00000001"
        assert primero.fecha_hora_creacion == AHORA
        assert primero.usuario == gerente
        assert (primero.periodo_desde, primero.periodo_hasta) == (
            date(2026, 11, 16),
            date(2026, 11, 22),
        )
        assert primero.archivo.name == "reportes/RPA-00000001.pdf"
        assert (archivos_temporales / primero.archivo.name).read_bytes().startswith(b"%PDF")
        assert sorted(primero.logs.values_list("log_id", flat=True)) == [121, 122]

        log_del_primero = LogAuditoria.objects.get(operacion=GENERADO)
        segundo = ReporteAuditoria.generar(date(2026, 11, 23), date(2026, 11, 23), gerente)
        assert segundo.cod_reporte == "RPA-00000002"
        assert sorted(segundo.logs.values_list("log_id", flat=True)) == sorted(
            [123, log_del_primero.pk]
        )

    def test_el_log_del_reporte(self, gerente, logs):
        """[CP-2190]"""
        reporte = ReporteAuditoria.generar(date(2026, 11, 16), date(2026, 11, 23), gerente)

        [log] = LogAuditoria.objects.filter(operacion=GENERADO)
        assert (log.tipo_operacion, log.modulo, log.usuario, log.nombre_usuario) == (
            "Alta",
            "Auditoría",
            gerente,
            "Gabriela Gómez",
        )
        assert log.instancia_anterior is None
        assert log.instancia_posterior == {
            "reporte": {
                "cod_reporte": "RPA-00000001",
                "usuario": "Gabriela Gómez",
                "fecha_hora_creacion": "2026-11-23T09:10:15-03:00",
                "periodo_desde": "2026-11-16",
                "periodo_hasta": "2026-11-23",
                "archivo": "reportes/RPA-00000001.pdf",
            }
        }
        assert sorted(reporte.logs.values_list("log_id", flat=True)) == [121, 122, 123]

    @pytest.mark.parametrize("falla", ["pdf", "vinculos", "log"])
    def test_si_falla_la_generacion_no_queda_nada(self, gerente, logs, archivos_temporales, falla):
        """[CP-2191]"""
        fallas = {
            "pdf": patch("weasyprint.HTML.write_pdf", side_effect=RuntimeError("falla el PDF")),
            "vinculos": patch.object(
                LogReporte.objects, "bulk_create", side_effect=RuntimeError("falla el guardado")
            ),
            "log": patch(
                "apps.auditoria.servicios.registrar_log", side_effect=RuntimeError("falla el log")
            ),
        }
        logs_antes = LogAuditoria.objects.count()

        with fallas[falla], pytest.raises(RuntimeError):
            ReporteAuditoria.generar(date(2026, 11, 16), date(2026, 11, 22), gerente)

        assert not ReporteAuditoria.objects.exists()
        assert not LogReporte.objects.exists()
        assert LogAuditoria.objects.count() == logs_antes
        assert archivos_de_reportes(archivos_temporales) == []

    def test_el_rango_que_llega_hasta_hoy(self, gerente, logs):
        """[CP-2192]"""

        def incluidos(hasta):
            contenido = html_del_reporte(
                logs_del_periodo(date(2026, 11, 16), hasta),
                date(2026, 11, 16),
                hasta,
                "RPA-00000001",
                AHORA,
                gerente,
            )
            return re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", contenido)))

        assert (
            "Registros incluidos: todos los comprendidos entre el 16/11/2026 00:00:00 y el "
            "23/11/2026 09:10:15." in incluidos(date(2026, 11, 23))
        )
        assert (
            "Registros incluidos: todos los comprendidos entre el 16/11/2026 00:00:00 y el "
            "22/11/2026 23:59:59." in incluidos(date(2026, 11, 22))
        )


# ############################################################################
# 4. LA TAREA: EL CORREO, LAS NOTIFICACIONES Y LAS FALLAS — D-1227 a D-1229
# ############################################################################


@pytest.mark.django_db
class TestLaTarea:
    def test_el_correo_y_la_notificacion(self, gerente, logs, anuncios, archivos_temporales):
        """[CP-2193]"""
        cache.set(tasks.MARCA_REPORTE, True, timeout=5 * 60)

        tasks.generar_reporte("2026-11-16", "2026-11-22", gerente.pk)

        reporte = ReporteAuditoria.objects.get()
        assert reporte.cod_reporte == "RPA-00000001"
        assert cache.get(tasks.MARCA_REPORTE) is None
        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Reporte de auditoría — 16/11/2026 al 22/11/2026"
        assert (
            "Se generó el reporte de auditoría RPA-00000001, del 16/11/2026 al 22/11/2026, a "
            "pedido de Gabriela Gómez. Lo encontrás adjunto y en la pantalla de reportes."
            in correo.body
        )
        [(nombre, contenido, tipo)] = correo.attachments
        assert (nombre, tipo) == ("RPA-00000001.pdf", "application/pdf")
        assert contenido == (archivos_temporales / reporte.archivo.name).read_bytes()
        [aviso] = avisos(anuncios, GENERADO)
        assert aviso["detalle"] == "RPA-00000001 (16/11/2026 al 22/11/2026)"
        assert aviso["exito"] is True
        assert del_gerente_solo_para_el_gerente(aviso, gerente)

    def test_si_falla_el_correo(self, gerente, logs, anuncios, archivos_temporales):
        """[CP-2194]"""
        cache.set(tasks.MARCA_REPORTE, True, timeout=5 * 60)

        with patch("django.core.mail.EmailMessage.send", side_effect=ConnectionError("sin red")):
            tasks.generar_reporte("2026-11-16", "2026-11-22", gerente.pk)

        reporte = ReporteAuditoria.objects.get()
        assert archivos_de_reportes(archivos_temporales) == ["RPA-00000001.pdf"]
        assert reporte.cod_reporte == "RPA-00000001"
        assert cache.get(tasks.MARCA_REPORTE) is None
        assert mail.outbox == []
        [aviso] = avisos(anuncios, SIN_ENVIAR)
        assert aviso["detalle"] == (
            "El reporte RPA-00000001 se guardó, pero no se pudo enviar por correo: consúltelo "
            "desde la pantalla de reportes."
        )
        assert del_gerente_solo_para_el_gerente(aviso, gerente)
        assert avisos(anuncios, GENERADO) == []

    def test_si_falla_la_generacion_en_la_tarea(self, gerente, logs, anuncios, archivos_temporales):
        """[CP-2195]"""
        cache.set(tasks.MARCA_REPORTE, True, timeout=5 * 60)

        with patch("weasyprint.HTML.write_pdf", side_effect=RuntimeError("falla el PDF")):
            tasks.generar_reporte("2026-11-16", "2026-11-22", gerente.pk)

        assert not ReporteAuditoria.objects.exists()
        assert archivos_de_reportes(archivos_temporales) == []
        assert cache.get(tasks.MARCA_REPORTE) is None
        [aviso] = avisos(anuncios, NO_GENERADO)
        assert aviso["detalle"] == NO_SE_PUDO
        assert del_gerente_solo_para_el_gerente(aviso, gerente)
        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Reporte de auditoría no generado — 16/11/2026 al 22/11/2026"
        assert NO_SE_PUDO in correo.body
        assert correo.attachments == []


# ############################################################################
# 5. EL RECORRIDO COMPLETO — D-1237
# ############################################################################


@pytest.mark.django_db
class TestElRecorrido:
    def test_recorrido_completo_de_cu_60(
        self, client, gerente, martin, anuncios, archivos_temporales
    ):
        """[CP-2198]"""
        from django.test import Client

        from apps.clientes.models import Cliente
        from apps.clientes.tests import test_vistas_abm as clientes
        from apps.usuarios.tests import test_sesion as sesion
        from apps.usuarios.tests.ayudantes import CONTRASENA

        # Antes: operaciones reales, por las pantallas, que dejan sus logs.
        sesion.entrar(Client(), "martin@gama.com", CONTRASENA)
        client.force_login(gerente)
        confirmacion = clientes.enviar(client, clientes.URL_CONFIRMAR_ALTA, clientes.DATOS_VALIDOS)
        clientes.enviar(client, clientes.URL_APLICAR_ALTA, clientes.ocultos(confirmacion))
        assert Cliente.objects.filter(dni_cliente="28456789").exists()
        inicio = LogAuditoria.objects.get(operacion="Inicio de sesión", usuario=martin)
        alta = LogAuditoria.objects.get(operacion="Alta de cliente")
        mail.outbox.clear()

        # Paso 1: la pestaña de reportes, con el botón "Generar reporte".
        pestana = client.get(reverse(URL_REPORTES)).content.decode()
        assert f'hx-get="{reverse(URL_NUEVO)}"' in pestana

        # Pasos 2 y 3: la ventana del rango, las fechas y "Aceptar".
        assert 'type="date"' in campo(pedir(client, URL_NUEVO), "fecha_inicio")
        confirmar = pedir(client, URL_CONFIRMAR, "2026-11-23", "2026-11-23")
        assert "¿Está seguro que desea generar un reporte de auditoría" in texto(confirmar)

        # Pasos 4 a 9: "Confirmar"; la tarea genera el reporte en el momento.
        respuesta = pedir(client, URL_APLICAR, "2026-11-23", "2026-11-23")
        assert respuesta.headers.get("HX-Redirect") == reverse(URL_REPORTES)
        lista = client.get(reverse(URL_REPORTES))
        assert (
            "Se está generando el reporte del 23/11/2026 al 23/11/2026. Cuando esté listo, le "
            "llegará por correo y aparecerá en esta lista." in texto(lista)
        )
        assert "RPA-00000001" in texto(lista)

        # La postcondición: el reporte registrado, con su PDF y sus logs.
        reporte = ReporteAuditoria.objects.get()
        contenido = (archivos_temporales / reporte.archivo.name).read_bytes()
        assert contenido.startswith(b"%PDF")
        incluidos = set(reporte.logs.values_list("log_id", flat=True))
        assert {inicio.pk, alta.pk} <= incluidos

        # El correo, con el PDF; la notificación; y el log del reporte.
        [correo] = mail.outbox
        assert correo.to == ["gerente@gama.com"]
        assert correo.subject == "Reporte de auditoría — 23/11/2026 al 23/11/2026"
        [(nombre, adjunto, _)] = correo.attachments
        assert (nombre, adjunto) == ("RPA-00000001.pdf", contenido)
        assert len(avisos(anuncios, GENERADO)) == 1
        log = LogAuditoria.objects.get(operacion=GENERADO)
        assert log.usuario == gerente
        assert log.instancia_posterior["reporte"]["cod_reporte"] == "RPA-00000001"
        assert log.pk not in incluidos
