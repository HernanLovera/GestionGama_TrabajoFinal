"""
La prueba de cierre del paso 2 de auditoría — Gestión Gama.

Cada operación de la lista de auditoría tiene un caso que verifica su log. La
tabla dice cuál; la prueba controla que tenga exactamente las operaciones de la
lista y que cada caso exista en alguna prueba del proyecto. Si se agrega una
operación a la lista sin su caso, falla.

Fuentes: RNF-01 y la decisión del autor D-1180
(docs/Auditoria/pruebas/PRUEBAS_auditoria_informes.md), con D-1136.
"""

import re
from pathlib import Path

from apps.auditoria.servicios import OPERACIONES

APPS = Path(__file__).resolve().parents[2]

# El caso que verifica el log de cada operación.
CASOS = {
    # Inventario (paso 2b)
    "Alta de categoría": "CP-2058",
    "Alta de marca": "CP-2058",
    "Alta de modelo": "CP-2058",
    "Alta de tamaño": "CP-2058",
    "Baja de categoría": "CP-2059",
    "Baja de marca": "CP-2059",
    "Baja de modelo": "CP-2059",
    "Baja de tamaño": "CP-2059",
    "Alta de producto": "CP-2060",
    "Modificación de producto": "CP-2061",
    "Baja de producto": "CP-2062",
    "Fraccionamiento de producto": "CP-2063",
    "Modificación de umbral mínimo": "CP-2064",
    "Carga de lotes": "CP-2065",
    "Modificación de lotes": "CP-2066",
    "Vencimiento de lotes": "CP-2067",
    "Modificación de fórmula de cálculo": "CP-2068",
    "Modificación de precio en masa": "CP-2259",
    # Descuentos (paso 2b)
    "Alta de descuento por plazo": "CP-2070",
    "Modificación de descuento por plazo": "CP-2071",
    "Baja de descuento por plazo": "CP-2072",
    "Activación de descuento por plazo": "CP-2073",
    "Desactivación de descuento por plazo": "CP-2073",
    "Alta de descuento por expiración": "CP-2074",
    "Modificación de descuento por expiración": "CP-2075",
    "Baja de descuento por expiración": "CP-2076",
    "Inicio de descuento por expiración": "CP-2077",
    "Fin de descuento por expiración": "CP-2077",
    # Ventas (paso 2c)
    "Registro de venta": "CP-2080",
    "Anulación de venta": "CP-2083",
    "Confirmación de reserva": "CP-2084",
    "Cancelación de reserva": "CP-2087",
    "Cancelación automática de reserva": "CP-2088",
    "Pago sin registrar": "CP-2320",
    # Clientes (paso 2c)
    "Alta de cliente": "CP-2090",
    "Modificación de cliente": "CP-2091",
    "Baja de cliente": "CP-2092",
    "Reactivación de cliente": "CP-2092",
    "Nueva reserva": "CP-2093",
    # Usuarios (paso 2d)
    "Solicitud de registro": "CP-2098",
    "Confirmación de correo": "CP-2100",
    "Vencimiento de registro": "CP-2103",
    "Alta de usuario": "CP-2105",
    "Rechazo de registro": "CP-2106",
    "Modificación de usuario": "CP-2107",
    "Modificación de roles": "CP-2108",
    "Baja de usuario": "CP-2109",
    "Reactivación de usuario": "CP-2109",
    "Vinculación con Google": "CP-2110",
    # Sesiones (paso 3)
    "Inicio de sesión": "CP-2139",
    "Inicio de sesión bloqueado": "CP-2141",
    "Cierre de sesión": "CP-2143",
    "Sesión vencida": "CP-2144",
    # Roles (paso 2d)
    "Alta de rol": "CP-2111",
    "Modificación de rol": "CP-2112",
    "Baja de rol": "CP-2113",
    # Proveedores (paso 2e)
    "Alta de proveedor": "CP-2115",
    "Modificación de proveedor": "CP-2116",
    "Baja de proveedor": "CP-2116",
    "Actualización de catálogo": "CP-2117",
    "Modificación manual de catálogo": "CP-2119",
    "Aplicación de precio de compra": "CP-2120",
    "Consulta de disponibilidad": "CP-2121",
    "Reposición automática": "CP-2122",
    "Respuesta de consulta": "CP-2123",
    "Cierre de consulta": "CP-2123",
    "Consulta finalizada": "CP-2126",
    # Pedidos (paso 2e)
    "Pedido de mercancía": "CP-2127",
    "Pedido de reposición automática": "CP-2130",
    "Llegada de pedido": "CP-2131",
    "Rechazo de pedido": "CP-2132",
    # Informes (paso 2f)
    "Informe mensual generado": "CP-2135",
    "Informe de ventas generado": "CP-2136",
    # Auditoría (paso 6)
    "Reporte de auditoría generado": "CP-2190",
}


def casos_de_las_pruebas():
    """Los casos que nombran las pruebas del proyecto, como "[CP-2058]"."""
    casos = set()
    for archivo in APPS.glob("*/tests/test_*.py"):
        casos.update(re.findall(r"\[(CP-\d+)\]", archivo.read_text(encoding="utf-8")))
    return casos


def test_cada_operacion_tiene_un_caso_que_verifica_su_log():
    """[CP-2138]"""
    existentes = casos_de_las_pruebas()

    sin_caso = sorted(set(OPERACIONES) - set(CASOS))
    fuera_de_la_lista = sorted(set(CASOS) - set(OPERACIONES))
    casos_inexistentes = sorted(
        f"{operacion}: {caso}" for operacion, caso in CASOS.items() if caso not in existentes
    )

    assert (sin_caso, fuera_de_la_lista, casos_inexistentes) == ([], [], [])
