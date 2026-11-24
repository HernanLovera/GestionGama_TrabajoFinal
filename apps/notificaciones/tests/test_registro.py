"""
Pruebas del registro de las notificaciones (paso 4 de notificaciones) — Gestión Gama.

Pruebas del receptor de los anuncios de las operaciones: se envía el anuncio
como lo envía el sistema (la señal operacion_realizada) y se verifica la
notificación y sus copias. Además, dos operaciones reales de punta a punta (el
alta de una marca desde su pantalla y la tarea del vencimiento de lotes), los
resguardos (una operación que se deshace y una falla al crear la notificación),
que ningún anuncio lleve solo_gerente y el botón del panel. Las notificaciones
se crean al confirmarse la transacción: las pruebas ejecutan esas tareas con
django_capture_on_commit_callbacks.

Fuentes: CU-116, CU-117, RNF-10 y las decisiones del autor D-1262 a D-1269
(docs/Notificaciones/pruebas/PRUEBAS_notificaciones_registro.md), con D-1255 a
D-1259.

Sin nombres nuevos del código: las pruebas usan la señal y las tablas que ya
existen (operacion_realizada, Notificacion, UsuarioNotificacion) y las
direcciones del panel.
"""

import ast
import html
import logging
import re
from datetime import date, datetime
from decimal import Decimal
from pathlib import Path

import pytest
from django.conf import settings
from django.db import transaction
from django.urls import reverse
from django.utils import timezone
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria
from apps.comun.operaciones import operacion_realizada
from apps.inventario.models import Marca, ProductoEmpaquetado
from apps.inventario.tasks import revisar_lotes
from apps.inventario.tests import conftest as inventario
from apps.notificaciones.models import Notificacion, UsuarioNotificacion
from apps.roles.models import Rol
from apps.usuarios.models import Usuario
from apps.usuarios.tests.ayudantes import crear_usuario

pytestmark = pytest.mark.django_db

PERSONAL = "Personal"
GESTION = "Gestión"
AHORA = timezone.make_aware(datetime(2026, 11, 23, 12))

# Los datos del producto, de las pruebas de inventario.
formula = inventario.formula
categoria = inventario.categoria
marca = inventario.marca
modelo = inventario.modelo
tamano = inventario.tamano
datos_paquete = inventario.datos_paquete


# ---------------------------------------------------------------------------- ayudas


def anunciar(operacion, detalle, usuario=None, exito=True, error=None):
    """Anuncia la operación como lo hace el sistema."""
    operacion_realizada.send_robust(
        sender=None,
        usuario=usuario,
        operacion=operacion,
        detalle=detalle,
        exito=exito,
        error=None if exito else error,
    )


def copias(notificacion):
    """Las copias de la notificación: (correo, canal, leída)."""
    return sorted(
        (d.usuario.correo_usuario, d.canal, d.leida)
        for d in UsuarioNotificacion.objects.filter(notificacion=notificacion)
    )


def la_notificacion():
    """La única notificación guardada."""
    [notificacion] = Notificacion.objects.all()
    return notificacion


def punto(client):
    """La consulta del punto, como la hace HTMX."""
    return client.get(reverse("notificaciones:punto"), HTTP_HX_REQUEST="true").content.decode()


def alta_de_marca(client, nombre):
    """El alta de una marca desde el inventario, como la pide la pantalla."""
    return client.post(
        reverse("inventario:crear_clasificacion", args=["marca"]),
        {"nombre": nombre},
        HTTP_HX_REQUEST="true",
    )


# ---------------------------------------------------------------------------- datos


@pytest.fixture
def reloj():
    """La hora del sistema: el 23/11/2026 a las 12:00."""
    with freeze_time(AHORA) as congelado:
        yield congelado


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
def usuarios(gerente, martin):
    """Los de la sección 1: la gerente, Martín y Ana, activos; Lucía, dada de baja."""
    crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Ana",
        apellido_usuario="Ruiz",
        correo_usuario="ana@gama.com",
    )
    crear_usuario(
        roles=Rol.objects.filter(pk=2),
        nombre_usuario="Lucía",
        apellido_usuario="López",
        correo_usuario="lucia@gama.com",
        estado=Usuario.Estado.INACTIVO,
        baja=True,
    )
    return {"gerente": gerente, "martin": martin}


TODOS = [
    ("ana@gama.com", PERSONAL, False),
    ("gerente@gama.com", GESTION, False),
    ("gerente@gama.com", PERSONAL, False),
    ("martin@gama.com", PERSONAL, False),
]


# ############################################################################
# 1. EL RECEPTOR — D-1262, D-1263
# ############################################################################


class TestElReceptor:
    def test_la_notificacion_de_una_operacion_de_un_usuario(
        self, usuarios, reloj, django_capture_on_commit_callbacks
    ):
        """[CP-2228]"""
        martin = usuarios["martin"]
        with django_capture_on_commit_callbacks(execute=True):
            anunciar("Alta de producto", "Caja de tornillos 6x40", martin)

        notificacion = la_notificacion()
        assert (
            notificacion.mensaje,
            notificacion.operacion,
            notificacion.usuario,
            notificacion.nombre_usuario,
            notificacion.exito,
            notificacion.fecha_hora,
        ) == (
            "Alta de producto: Caja de tornillos 6x40 (Martín Sosa).",
            "Alta de producto",
            martin,
            "Martín Sosa",
            True,
            AHORA,
        )
        assert copias(notificacion) == [
            ("gerente@gama.com", GESTION, False),
            ("martin@gama.com", PERSONAL, False),
        ]

    def test_la_notificacion_de_una_operacion_del_sistema(
        self, usuarios, reloj, django_capture_on_commit_callbacks
    ):
        """[CP-2229]"""
        with django_capture_on_commit_callbacks(execute=True):
            anunciar("Cancelación automática de reserva", "RES-00000012 (pasaron 48 horas)")

        notificacion = la_notificacion()
        assert (
            notificacion.mensaje,
            notificacion.usuario,
            notificacion.nombre_usuario,
            notificacion.exito,
        ) == (
            "Cancelación automática de reserva: RES-00000012 (pasaron 48 horas).",
            None,
            "Sistema",
            True,
        )
        assert copias(notificacion) == TODOS

    def test_la_notificacion_de_una_falla(
        self, usuarios, reloj, django_capture_on_commit_callbacks
    ):
        """[CP-2230]"""
        with django_capture_on_commit_callbacks(execute=True):
            anunciar(
                "Llegada de pedido",
                "PED-00000044 de Bulonera Central: 120 unidades",
                usuarios["martin"],
                exito=False,
                error="la base de datos no responde",
            )

        notificacion = la_notificacion()
        assert notificacion.mensaje == (
            "No se pudo completar: Llegada de pedido: PED-00000044 de Bulonera Central: "
            "120 unidades (Martín Sosa)."
        )
        assert "la base de datos no responde" not in notificacion.mensaje
        assert notificacion.exito is False
        assert copias(notificacion) == [
            ("gerente@gama.com", GESTION, False),
            ("martin@gama.com", PERSONAL, False),
        ]

    def test_las_operaciones_sin_notificacion_y_fuera_de_la_tabla(
        self, usuarios, reloj, django_capture_on_commit_callbacks, caplog
    ):
        """[CP-2231]"""
        # Paso 1: una operación de "nadie".
        with django_capture_on_commit_callbacks(execute=True):
            anunciar("Inicio de sesión", "Martín Sosa inició sesión.", usuarios["martin"])
        assert Notificacion.objects.count() == 0

        # Paso 2: una operación que no está en la tabla.
        with caplog.at_level(logging.WARNING):
            with django_capture_on_commit_callbacks(execute=True):
                anunciar("Alta de herramienta", "Martillo", usuarios["martin"])
        assert Notificacion.objects.count() == 0
        assert UsuarioNotificacion.objects.count() == 0
        assert any(
            "Alta de herramienta" in registro.getMessage()
            for registro in caplog.records
            if registro.levelno >= logging.WARNING
        )
        # Solo el aviso: la reconoce y la saltea, no falla (respuesta 1148).
        assert not [r for r in caplog.records if r.levelno >= logging.ERROR]

    def test_un_detalle_que_ya_termina_en_punto(
        self, usuarios, reloj, django_capture_on_commit_callbacks
    ):
        """[CP-2238]"""
        with django_capture_on_commit_callbacks(execute=True):
            anunciar(
                "Inicio de sesión bloqueado",
                "5 intentos fallidos desde el dispositivo 192.168.100.20, "
                "con el correo juan@gama.com.",
            )

        assert la_notificacion().mensaje == (
            "Inicio de sesión bloqueado: 5 intentos fallidos desde el dispositivo "
            "192.168.100.20, con el correo juan@gama.com."
        )


# ############################################################################
# 2. LOS RESGUARDOS — D-1264
# ############################################################################


class TestLosResguardos:
    def test_las_notificaciones_y_la_transaccion_de_la_operacion(
        self, usuarios, reloj, django_capture_on_commit_callbacks
    ):
        """[CP-2232]"""
        # Paso 1: la operación se deshace.
        with django_capture_on_commit_callbacks(execute=True):
            with pytest.raises(RuntimeError), transaction.atomic():
                anunciar("Alta de producto", "Caja de tornillos 6x40", usuarios["martin"])
                raise RuntimeError("se deshace")

        assert Notificacion.objects.count() == 0
        assert UsuarioNotificacion.objects.count() == 0

        # Pasos 2 y 3: antes de confirmarse, todavía no hay notificación.
        with django_capture_on_commit_callbacks(execute=True):
            with transaction.atomic():
                anunciar("Alta de producto", "Caja de tornillos 6x40", usuarios["martin"])
                assert Notificacion.objects.count() == 0
        assert la_notificacion().operacion == "Alta de producto"
        assert len(copias(la_notificacion())) == 2

    def test_una_falla_al_crear_la_notificacion(
        self, client, usuarios, reloj, django_capture_on_commit_callbacks, caplog, monkeypatch
    ):
        """[CP-2233]"""

        def falla(*args, **kwargs):
            raise RuntimeError("no se pudo guardar la notificación")

        monkeypatch.setattr(Notificacion, "save", falla)
        client.force_login(usuarios["martin"])

        with caplog.at_level(logging.ERROR):
            with django_capture_on_commit_callbacks(execute=True):
                respuesta = alta_de_marca(client, "Bahco")

        assert respuesta.status_code == 200
        assert 'Marca "Bahco" registrada con éxito.' in html.unescape(respuesta.content.decode())
        assert Marca.objects.filter(nombre="Bahco").exists()
        assert LogAuditoria.objects.filter(operacion="Alta de marca").count() == 1
        assert Notificacion.objects.count() == 0
        assert any(registro.levelno >= logging.ERROR for registro in caplog.records)


# ############################################################################
# 3. DE PUNTA A PUNTA — D-1262 a D-1265
# ############################################################################


class TestDePuntaAPunta:
    def test_el_alta_de_una_marca(
        self, client, usuarios, reloj, django_capture_on_commit_callbacks
    ):
        """[CP-2234]"""
        # Paso 1: Martín da de alta la marca.
        client.force_login(usuarios["martin"])
        with django_capture_on_commit_callbacks(execute=True):
            alta_de_marca(client, "Bahco")

        notificacion = la_notificacion()
        assert notificacion.mensaje == "Alta de marca: Bahco (Martín Sosa)."
        assert copias(notificacion) == [
            ("gerente@gama.com", GESTION, False),
            ("martin@gama.com", PERSONAL, False),
        ]

        # Paso 2: el punto de Martín y el de la gerente.
        assert 'data-pendientes="1"' in punto(client)
        client.force_login(usuarios["gerente"])
        del_gerente = punto(client)
        assert 'data-pendientes="0"' in del_gerente
        assert "Gestión (1)" in del_gerente

    def test_el_vencimiento_de_lotes(
        self, usuarios, datos_paquete, django_capture_on_commit_callbacks
    ):
        """[CP-2235]"""
        with freeze_time("2026-11-20 10:00:00-03:00"):
            latex = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Latex interior 4 L",
                    cod_producto="LAT004",
                    es_expirable=True,
                    cant_stock=Decimal("30"),
                )
            )
            latex.cargar_lotes(
                [(Decimal("10"), date(2026, 11, 21)), (Decimal("20"), date(2027, 1, 15))]
            )

        with freeze_time("2026-11-22 00:05:00-03:00"):
            with django_capture_on_commit_callbacks(execute=True):
                revisar_lotes(fecha=date(2026, 11, 22))

        notificacion = la_notificacion()
        assert notificacion.mensaje == (
            'Vencimiento de lotes: "Latex interior 4 L": 10 unidades vencidas.'
        )
        assert notificacion.nombre_usuario == "Sistema"
        assert copias(notificacion) == TODOS


# ############################################################################
# 4. SOLO_GERENTE Y EL BOTÓN — D-1266, D-1267
# ############################################################################


class TestSoloGerenteYElBoton:
    def test_ningun_anuncio_lleva_solo_gerente(self):
        """[CP-2236]"""
        con_el_dato = []
        for archivo in sorted((Path(settings.BASE_DIR) / "apps").glob("**/*.py")):
            if "tests" in archivo.parts:
                continue
            arbol = ast.parse(archivo.read_text(encoding="utf-8"))
            for nodo in ast.walk(arbol):
                if isinstance(nodo, ast.keyword) and nodo.arg == "solo_gerente":
                    con_el_dato.append(f"{archivo.name}:{nodo.value.lineno}")
        assert con_el_dato == []

    def test_el_punto_despues_de_cada_pedido(self, client, martin):
        """[CP-2237]"""
        client.force_login(martin)
        contenido = client.get(reverse("inventario:inventario")).content.decode()

        boton = re.search(r'<button\b[^>]*id="btn-notificaciones"[^>]*>', contenido).group(0)
        disparadores = re.search(r'hx-trigger="([^"]*)"', boton).group(1)
        # Al terminar cada pedido de la página, salvo los del propio botón.
        assert re.search(r"htmx:afterRequest\[[^\]]+\] from:body", disparadores)
        condicion = re.search(r"htmx:afterRequest\[([^\]]+)\]", disparadores).group(1)
        assert "btn-notificaciones" in condicion or "this" in condicion
        # Las del paso 2 siguen.
        assert "load" in disparadores
        assert re.search(r"every 10s\[[^\]]*visibilityState[^\]]*\]", disparadores)
        assert re.search(r"visibilitychange\[[^\]]*visibilityState[^\]]*\]", disparadores)
