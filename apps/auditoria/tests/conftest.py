"""
Fixtures de las pruebas del módulo de Auditoría — Gestión Gama.

Construidas a partir de la documentación del proyecto (RNF-01 a RNF-03, el
modelo relacional y las decisiones del autor registradas en
docs/Auditoria/pruebas/PRUEBAS_auditoria_modelos.md). Los logs y los reportes
se guardan directamente en la base, con sus datos ya válidos (D-1135). Los
archivos se guardan en una carpeta temporal, no en la del sistema.
"""

from datetime import date, datetime

import pytest
from django.utils import timezone

from apps.auditoria.models import LogAuditoria, LogReporte, ReporteAuditoria
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario

# Las instancias, con la forma que guardan las operaciones (respuesta 1187).
# La caja de tornillos de los datos de ejemplo, como queda después de su alta.
TORNILLOS = {
    "cod_producto": "TOR001",
    "nombre": "Caja de tornillos 6x40",
    "modelo": "B640",
    "marca": "Bahco",
    "categoria": "Fijaciones",
    "tamano": "6x40 mm",
    "tipo_medicion": "Unidades",
    "es_expirable": False,
    "precio_venta": "2240.00",
    "cant_stock": "40.00",
    "estado_stock": "Stock ideal",
    "baja": False,
    "tipo_producto": "Empaquetado",
    "precio_compra": "1000.00",
    "cant_paquete": "100.00",
    "es_fraccionable": False,
    "umbral_minimo": 10,
    "cant_reposicion": 20,
}
# La sesión que guarda el inicio de sesión (D-1182).
SESION = {"método": "Correo y contraseña", "dispositivo": "192.168.100.20"}
# El latex expirable, antes y después del vencimiento de su lote del 21/11.
LATEX_ANTES = dict(
    TORNILLOS,
    cod_producto="LAT004",
    nombre="Latex interior 4 L",
    es_expirable=True,
    cant_stock="30.00",
    lotes=[
        {"cant_unidades": "10.00", "fecha_expiracion": "2026-11-21"},
        {"cant_unidades": "20.00", "fecha_expiracion": "2027-01-15"},
    ],
)
LATEX_DESPUES = dict(
    LATEX_ANTES,
    cant_stock="20.00",
    lotes=[{"cant_unidades": "20.00", "fecha_expiracion": "2027-01-15"}],
)


def en_hora(dia, mes, hora, minuto=0):
    """Fecha y hora de 2026, en la zona horaria del sistema."""
    return timezone.make_aware(datetime(2026, mes, dia, hora, minuto))


def nombre_de(usuario):
    """El nombre que guarda el log: el del usuario, o "Sistema" sin usuario (D-1130)."""
    if usuario is None:
        return "Sistema"
    return f"{usuario.nombre_usuario} {usuario.apellido_usuario}"


def datos_log(usuario=None, **cambios):
    """
    Datos válidos del log del alta de TOR001 (Alta, Inventario), del 22/11/2026
    a las 10:00, sin instancia anterior y con la posterior (el producto, como lo
    guarda el alta); del usuario, o del sistema si no se indica.
    """
    datos = {
        "tipo_operacion": "Alta",
        "operacion": "Alta de producto",
        "modulo": "Inventario",
        "fecha_hora": en_hora(22, 11, 10),
        "usuario": usuario,
        "nombre_usuario": nombre_de(usuario),
        "instancia_anterior": None,
        "instancia_posterior": {"producto": dict(TORNILLOS)},
    }
    datos.update(cambios)
    return datos


def guardar_log(usuario=None, **cambios):
    """Guarda directamente en la base el log, con esos cambios."""
    return LogAuditoria.objects.create(**datos_log(usuario, **cambios))


def datos_reporte(usuario, numero=1, **cambios):
    """
    Datos válidos del reporte RPA-<numero> del usuario, creado el 22/11/2026 a
    las 11:00, del 22/11/2026 al 22/11/2026, con el archivo
    reportes/RPA-<numero>.pdf.
    """
    datos = {
        "cod_reporte": f"RPA-{numero:08d}",
        "usuario": usuario,
        "fecha_hora_creacion": en_hora(22, 11, 11),
        "periodo_desde": date(2026, 11, 22),
        "periodo_hasta": date(2026, 11, 22),
        "archivo": f"reportes/RPA-{numero:08d}.pdf",
    }
    datos.update(cambios)
    return datos


def guardar_reporte(usuario, logs=(), numero=1, **cambios):
    """Guarda directamente en la base el reporte, con sus logs."""
    reporte = ReporteAuditoria.objects.create(**datos_reporte(usuario, numero, **cambios))
    for log in logs:
        LogReporte.objects.create(log=log, reporte=reporte)
    return reporte


@pytest.fixture(autouse=True)
def archivos_temporales(settings, tmp_path):
    """Los archivos de las pruebas, en una carpeta temporal (D-1135)."""
    settings.MEDIA_ROOT = tmp_path
    return tmp_path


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
def cajero(db):
    """El empleado cajero1 (Ana Prueba)."""
    return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")


@pytest.fixture
def cuatro_logs(gerente):
    """
    Los logs de CP-2042: el alta de TOR001 (Alta, Inventario), la modificación
    de su umbral mínimo (Modificación, Inventario) y el inicio de sesión
    (Inicio de sesión, Usuarios), de la gerente; y el vencimiento de lotes
    (Baja, Inventario), del sistema.
    """
    return [
        guardar_log(gerente),
        guardar_log(
            gerente,
            tipo_operacion="Modificación",
            operacion="Modificación de umbral mínimo",
            fecha_hora=en_hora(22, 11, 10, 5),
            instancia_anterior={"producto": dict(TORNILLOS)},
            instancia_posterior={
                "producto": dict(TORNILLOS, umbral_minimo=50, estado_stock="Stock bajo")
            },
        ),
        guardar_log(
            gerente,
            tipo_operacion="Inicio de sesión",
            operacion="Inicio de sesión",
            modulo="Usuarios",
            fecha_hora=en_hora(22, 11, 9, 55),
            instancia_posterior={"sesión": dict(SESION)},
        ),
        guardar_log(
            None,
            tipo_operacion="Baja",
            operacion="Vencimiento de lotes",
            fecha_hora=en_hora(22, 11, 0, 5),
            instancia_anterior={"producto": dict(LATEX_ANTES)},
            instancia_posterior={"producto": dict(LATEX_DESPUES)},
        ),
    ]
