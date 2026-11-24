"""
Pruebas del contenido y del PDF del reporte de auditoría (paso 5 de auditoría)
— Gestión Gama.

Pruebas de integración de las funciones del reporte con los logs guardados en
la base: los logs del período, el HTML del reporte (a partir del cual se arma
el PDF) y el PDF. El texto del PDF no se lee (no está instalado pypdf): se
verifica que sea un PDF y se cuentan sus páginas; los textos se leen del HTML
(D-1213), como en el PDF del informe de ventas.

Fuentes: CU-60, RNF-01, RNF-02 y las decisiones del autor D-1205 a D-1213
(docs/Auditoria/pruebas/PRUEBAS_auditoria_reporte_pdf.md), con el modelo del
autor (docs/Reporte_Auditoria_Modelo.pdf) y D-1198 a D-1200.

Los nombres nuevos: el módulo apps/auditoria/reporte.py, con
logs_del_periodo(desde, hasta), html_del_reporte(logs, desde, hasta, codigo,
fecha_hora, usuario) y pdf_del_reporte(html); y, en el HTML, la fila de cada
log (clase "log") y la de su detalle (clase "detalle"), las dos con el número
del log en data-log; en el detalle, cada instancia (clase "instancia") con su
identificación (clase "identificacion"), sus datos (clase "datos") y cada lista
(clase "lista"), con sus tablas (clase "chica").
"""

import html as html_lib
import re
from datetime import date

import pytest

from apps.auditoria.reporte import html_del_reporte, logs_del_periodo, pdf_del_reporte
from apps.informes.tests.test_pdf import paginas

from . import test_vistas_logs as pantalla
from .test_vistas_logs import PROTEGIDO, arbol, guardar, momento

DESDE, HASTA = date(2026, 11, 16), date(2026, 11, 22)
CODIGO = "RPA-00000001"
CAMBIADO = "(dato cambiado)"
NOTA = (
    "Ordenado por fecha y hora, del más antiguo al más reciente. En cada registro se muestran "
    "los datos que cambiaron (antes → después); en las altas y en los datos registrados una "
    "sola vez, todos sus datos."
)
# Los empleados de la pantalla de logs; la gerente es la del conftest.
martin = pantalla.martin
ana = pantalla.ana

SIN_LOGS = "Dentro de las fechas indicadas no ocurrieron interacciones en el sistema."


# ############################################################################
# LA LECTURA DEL HTML
# ############################################################################


def texto(fragmento):
    """El texto de un fragmento de HTML, sin etiquetas, con los espacios simples."""
    sin_estilos = re.sub(r"<(style|title)\b.*?</\1>", " ", fragmento, flags=re.S)
    sin_etiquetas = re.sub(r"<[^>]+>", " ", sin_estilos)
    return re.sub(r"\s+", " ", html_lib.unescape(sin_etiquetas)).strip()


def reporte(gerente, desde=DESDE, hasta=HASTA):
    """El HTML del reporte del período, pedido por la gerente el 23/11/2026 a las 09:10."""
    return html_del_reporte(
        logs_del_periodo(desde, hasta), desde, hasta, CODIGO, momento(23, 11, 9, 10), gerente
    )


def filas_de_logs(contenido):
    """Las filas de los logs, en su orden: el texto de sus celdas."""
    return [
        [celda.texto() for celda in fila.buscar("td")]
        for fila in arbol(contenido).buscar("tr", "log")
    ]


def el_detalle(contenido, numero):
    """El detalle del log con ese número."""
    [detalle] = [
        fila
        for fila in arbol(contenido).buscar("tr", "detalle")
        if fila.atributos.get("data-log") == str(numero)
    ]
    return detalle


def lineas(contenido, numero):
    """
    Las instancias del detalle del log, en su orden: su identificación, sus
    datos (o None) y sus listas, cada una con su nombre y sus tablas.
    """
    leidas = []
    for instancia in el_detalle(contenido, numero).buscar(clase="instancia"):
        datos = instancia.buscar(clase="datos")
        listas = {}
        for lista in instancia.buscar(clase="lista"):
            nombre = lista.buscar("b")[0].texto().rstrip(":")
            listas[nombre] = [
                [
                    [celda.texto() for celda in fila.buscar() if celda.etiqueta in ("th", "td")]
                    for fila in tabla.buscar("tr")
                ]
                for tabla in lista.buscar("table", "chica")
            ]
        leidas.append(
            {
                "identificacion": instancia.buscar(clase="identificacion")[0].texto(),
                "datos": datos[0].texto() if datos else None,
                "listas": listas,
            }
        )
    return leidas


# ############################################################################
# LOS LOGS DE PRUEBA (sección 4 del documento)
# ############################################################################


def latex(stock, lotes):
    return {
        "cod_producto": "LAT001",
        "nombre": "Latex interior 4 L",
        "cant_stock": stock,
        "lotes": [{"cant_unidades": u, "fecha_expiracion": f} for u, f in lotes],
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


def clavos(compra, venta):
    return {
        "cod_producto": "CLV001",
        "nombre": "Caja de clavos 2 pulgadas",
        "marca": "Bahco",
        "precio_compra": compra,
        "precio_venta": venta,
        "cant_stock": "40.00",
        "baja": False,
    }


def a_granel(venta):
    return {
        "cod_producto": "CLV001F",
        "nombre": "Caja de clavos 2 pulgadas - a granel",
        "precio_venta": venta,
    }


def lucia(telefono, password, roles):
    return {
        "nombre_usuario": "Lucía",
        "apellido_usuario": "López",
        "correo_usuario": "lucia@gama.com",
        "telefono_usuario": telefono,
        "password": password,
        "estado": "Activo",
        "baja": False,
        "roles": roles,
    }


@pytest.fixture
def logs(gerente, martin, ana):
    """Los logs 120 a 130."""
    return [
        guardar(
            120,
            momento(15, 11, 23, 59, 59),
            "Inicio de sesión",
            ana,
            posterior={
                "sesión": {"método": "Correo y contraseña", "dispositivo": "192.168.100.25"}
            },
        ),
        guardar(
            121,
            momento(16, 11, 0, 0, 0),
            "Inicio de sesión",
            martin,
            posterior={
                "sesión": {"método": "Correo y contraseña", "dispositivo": "192.168.100.20"}
            },
        ),
        guardar(
            122,
            momento(16, 11, 8, 15, 40),
            "Alta de producto",
            gerente,
            posterior={
                "producto": {
                    "cod_producto": "PLO042",
                    "nombre": "Llave esférica 3/4 pulgada",
                    "marca": "FV",
                    "categoria": "Plomería",
                    "precio_compra": "12500.00",
                    "precio_venta": "18500.00",
                    "cant_stock": "0.00",
                    "baja": False,
                }
            },
        ),
        guardar(
            123,
            momento(16, 11, 9, 47, 55),
            "Registro de venta",
            ana,
            anterior={
                "producto 2": latex("40.00", [("15.00", "2026-11-25"), ("25.00", "2027-01-15")])
            },
            posterior={
                "venta": {
                    "cod_venta": "VTA-00000045",
                    "cliente": None,
                    "usuario": "Ana Ruiz",
                    "subtotal": "40990.00",
                    "descuento_total": "10080.00",
                    "precio_total": "30990.00",
                    "metodo_de_pago": "Efectivo",
                    "estado": "Exitosa",
                    "clave_cobro": PROTEGIDO,
                    "items": [
                        item("TOR001", "Tornillo 6 mm", "5.00", "150.00", 0, "750.00"),
                        item("LAT001", "Latex interior 4 L", "15.00", "2240.00", 30, "23520.00"),
                        item("LAT001", "Latex interior 4 L", "3.00", "2240.00", 0, "6720.00"),
                    ],
                },
                "producto 2": latex("22.00", [("22.00", "2027-01-15")]),
            },
        ),
        guardar(
            124,
            momento(16, 11, 11, 20, 18),
            "Modificación de producto",
            gerente,
            anterior={"producto": clavos("1000.00", "2240.00"), "fraccionado": a_granel("22.40")},
            posterior={"producto": clavos("1200.00", "2688.00"), "fraccionado": a_granel("26.88")},
        ),
        guardar(
            125,
            momento(16, 11, 13, 5, 44),
            "Sesión vencida",
            posterior={
                "sesión": {
                    "usuario": "Ana Ruiz",
                    "última actividad": "2026-11-16T11:05:44-03:00",
                    "vencimiento": "2026-11-16T13:05:44-03:00",
                }
            },
        ),
        guardar(126, momento(17, 11, 13, 2, 11), "Cierre de sesión", martin),
        guardar(
            127,
            momento(18, 11, 8, 30, 21),
            "Modificación de usuario",
            gerente,
            anterior={"usuario": lucia("3874000000", PROTEGIDO, ["Cajero", "Repositor"])},
            posterior={"usuario": lucia("3874111111", CAMBIADO, ["Cajero"])},
        ),
        guardar(
            128,
            momento(19, 11, 10, 5, 48),
            "Rechazo de registro",
            gerente,
            anterior={
                "registro": {
                    "nombre_registro": "Pablo",
                    "apellido_registro": "Díaz",
                    "dni_registro": "40111222",
                    "correo_registro": "pablo@gama.com",
                    "telefono_registro": "3875000000",
                    "direccion_registro": "Belgrano 350, Salta",
                    "contrasena_registro": PROTEGIDO,
                    "fecha_hora_registro": "2026-11-18T19:40:00-03:00",
                    "estado": "Pendiente",
                }
            },
        ),
        guardar(
            129,
            momento(22, 11, 23, 59, 59),
            "Inicio de sesión bloqueado",
            posterior={
                "bloqueo": {
                    "dispositivo": "192.168.100.31",
                    "correo": "martin@gama.com",
                    "intentos": 5,
                    "hasta": "2026-11-23T00:00:19-03:00",
                }
            },
        ),
        guardar(130, momento(23, 11, 0, 0, 0), "Cierre de sesión", ana),
    ]


# ############################################################################
# 1. EL ENCABEZADO, LOS LOGS Y LOS TEXTOS FIJOS — D-1205 a D-1207, D-1211
# ############################################################################


@pytest.mark.django_db
class TestElReporte:
    def test_el_encabezado_y_el_pie(self, gerente, logs):
        """[CP-2164]"""
        contenido = reporte(gerente)
        cuerpo = texto(contenido[contenido.index("<body") :])

        assert re.search(r'<img\b[^>]*src="file:[^"]*icono_gestiongama_1024\.png"', contenido)
        for frase in (
            "GAMA FERRETERÍA",
            "Dirección del local · CUIT 00-00000000-0 · Tel. (0000) 000-0000",
            "REPORTE DE AUDITORÍA",
            "Período: 16/11/2026 al 22/11/2026",
            "Generado por GestionGama+ · Solicitud manual · 23/11/2026 09:10 · "
            "Usuario: Gabriela Gómez",
        ):
            assert frase in cuerpo
        assert re.search(r'"Página "\s*counter\(page\)\s*" de "\s*counter\(pages\)', contenido)
        titulo = re.search(r"<title>(.*?)</title>", contenido, re.S).group(1)
        assert titulo.strip().startswith(CODIGO)
        assert CODIGO not in cuerpo

    def test_los_logs_del_periodo_y_su_orden(self, gerente, logs):
        """[CP-2165]"""
        guardar(
            131,
            momento(16, 11, 0, 0, 0),
            "Carga de lotes",
            posterior={"producto": {"cod_producto": "TOR001", "nombre": "Tornillo 6 mm"}},
        )

        assert [log.pk for log in logs_del_periodo(DESDE, HASTA)] == [
            121,
            131,
            122,
            123,
            124,
            125,
            126,
            127,
            128,
            129,
        ]
        contenido = reporte(gerente)
        assert "Detalle de registros" in texto(contenido)
        assert (
            "Registros incluidos: todos los comprendidos entre el 16/11/2026 00:00:00 y el "
            "22/11/2026 23:59:59." in texto(contenido)
        )
        [encabezados] = [
            [celda.texto() for celda in fila.buscar("th")]
            for fila in arbol(contenido).buscar("tr")
            if fila.buscar("th") and fila.buscar("th")[0].texto() == "ID del log"
        ]
        assert encabezados == [
            "ID del log",
            "Fecha",
            "Hora",
            "Tipo de operación",
            "Operación",
            "Módulo",
            "Usuario",
        ]
        filas = filas_de_logs(contenido)
        assert [fila[0] for fila in filas] == [
            "121",
            "131",
            "122",
            "123",
            "124",
            "125",
            "126",
            "127",
            "128",
            "129",
        ]
        assert filas[0] == [
            "121",
            "16/11/2026",
            "00:00:00",
            "Inicio de sesión",
            "Inicio de sesión",
            "Usuarios",
            "Martín Sosa",
        ]
        assert filas[1][6] == "Sistema"
        assert NOTA + " Fin del reporte: 10 registros." in texto(contenido)

    def test_un_periodo_sin_logs(self, gerente, logs):
        """[CP-2166]"""
        vacio = reporte(gerente, date(2026, 11, 1), date(2026, 11, 10))
        assert "Período: 01/11/2026 al 10/11/2026" in texto(vacio)
        assert SIN_LOGS in texto(vacio)
        assert "Fin del reporte: 0 registros." in texto(vacio)
        assert filas_de_logs(vacio) == []
        assert "ID del log" not in texto(vacio)
        assert "Ordenado por fecha y hora" not in texto(vacio)

        uno = reporte(gerente, date(2026, 11, 15), date(2026, 11, 15))
        assert [fila[0] for fila in filas_de_logs(uno)] == ["120"]
        assert "Fin del reporte: 1 registro." in texto(uno)
        assert SIN_LOGS not in texto(uno)


# ############################################################################
# 2. EL DETALLE DE CADA LOG — D-1208 a D-1210
# ############################################################################


@pytest.mark.django_db
class TestElDetalle:
    def test_un_log_sin_instancias(self, gerente, logs):
        """[CP-2167]"""
        assert el_detalle(reporte(gerente), 126).texto() == "Sin cambios de datos."

    def test_una_modificacion_solo_lo_que_cambio(self, gerente, logs):
        """[CP-2168]"""
        contenido = reporte(gerente)

        assert lineas(contenido, 124) == [
            {
                "identificacion": "Producto: CLV001 – Caja de clavos 2 pulgadas",
                "datos": "Precio de compra: 1.000,00 → 1.200,00 · "
                "Precio de venta: 2.240,00 → 2.688,00",
                "listas": {},
            },
            {
                "identificacion": "Fraccionado: CLV001F – Caja de clavos 2 pulgadas - a granel",
                "datos": "Precio de venta: 22,40 → 26,88",
                "listas": {},
            },
        ]
        assert "$" not in el_detalle(contenido, 124).texto()

        # Un producto renombrado: la identificación, con el nombre nuevo; el cambio, debajo.
        guardar(
            133,
            momento(20, 11, 11),
            "Modificación de producto",
            gerente,
            anterior={"producto": {"cod_producto": "CLV002", "nombre": 'Clavos 2"'}},
            posterior={
                "producto": {"cod_producto": "CLV002", "nombre": "Caja de clavos 2 pulgadas"}
            },
        )
        assert lineas(reporte(gerente), 133) == [
            {
                "identificacion": "Producto: CLV002 – Caja de clavos 2 pulgadas",
                "datos": 'Nombre: Clavos 2" → Caja de clavos 2 pulgadas',
                "listas": {},
            }
        ]

    def test_un_alta_todos_sus_datos(self, gerente, logs):
        """[CP-2169]"""
        venta, producto = lineas(reporte(gerente), 123)

        assert venta["identificacion"] == "Venta: VTA-00000045"
        assert venta["datos"] == (
            "Cliente: — · Usuario: Ana Ruiz · Subtotal: 40.990,00 · Descuento total: 10.080,00 · "
            "Precio total: 30.990,00 · Método de pago: Efectivo · Estado: Exitosa"
        )
        assert venta["listas"] == {
            "Items": [
                [
                    [
                        "Código del producto",
                        "Nombre del producto",
                        "Cantidad",
                        "Precio unitario",
                        "Porcentaje de descuento",
                        "Precio total",
                    ],
                    ["TOR001", "Tornillo 6 mm", "5,00", "150,00", "0", "750,00"],
                    ["LAT001", "Latex interior 4 L", "15,00", "2.240,00", "30", "23.520,00"],
                    ["LAT001", "Latex interior 4 L", "3,00", "2.240,00", "0", "6.720,00"],
                ]
            ]
        }
        assert producto["identificacion"] == "Producto 2: LAT001 – Latex interior 4 L"
        assert producto["datos"] == "Cantidad en stock: 40,00 → 22,00"

    def test_una_instancia_solo_en_antes(self, gerente, logs):
        """[CP-2170]"""
        assert lineas(reporte(gerente), 128) == [
            {
                "identificacion": "Registro: Pablo Díaz (pablo@gama.com)",
                "datos": "DNI: 40111222 · Teléfono: 3875000000 · Dirección: Belgrano 350, Salta · "
                "Fecha y hora de registro: 18/11/2026 19:40:00 · Estado: Pendiente",
                "listas": {},
            }
        ]

    def test_las_listas_y_los_datos_protegidos_que_cambian(self, gerente, logs):
        """[CP-2171]"""
        contenido = reporte(gerente)

        lotes = lineas(contenido, 123)[1]["listas"]["Lotes"]
        encabezados = ["Cantidad de unidades", "Fecha de vencimiento"]
        assert lotes == [
            [encabezados, ["15,00", "25/11/2026"], ["25,00", "15/01/2027"]],
            [encabezados, ["22,00", "15/01/2027"]],
        ]
        [lista] = [
            lista.texto()
            for lista in el_detalle(contenido, 123).buscar(clase="lista")
            if lista.texto().startswith("Lotes:")
        ]
        assert lista.index("25/11/2026") < lista.index("→") < lista.index("22,00")

        assert lineas(contenido, 127) == [
            {
                "identificacion": "Usuario: Lucía López (lucia@gama.com)",
                "datos": f"Teléfono: 3874000000 → 3874111111 · Contraseña: {PROTEGIDO} → "
                f"{CAMBIADO} · Roles: Cajero, Repositor → Cajero",
                "listas": {},
            }
        ]

    def test_las_instancias_sin_identificacion(self, gerente, logs):
        """[CP-2172]"""
        guardar(
            132,
            momento(20, 11, 10),
            "Modificación de fórmula de cálculo",
            gerente,
            # Como lo guarda la modificación de la fórmula (respuesta 1190).
            anterior={"fórmula": {"iva": 21, "ganancia": 40}},
            posterior={"fórmula": {"iva": 21, "ganancia": 45}, "productos recalculados": 1492},
        )
        contenido = reporte(gerente)

        def solo(numero):
            return [
                (linea["identificacion"], linea["datos"]) for linea in lineas(contenido, numero)
            ]

        assert solo(121) == [
            ("Sesión", "Método: Correo y contraseña · Dispositivo: 192.168.100.20")
        ]
        assert solo(125) == [
            (
                "Sesión",
                "Usuario: Ana Ruiz · Última actividad: 16/11/2026 11:05:44 · "
                "Vencimiento: 16/11/2026 13:05:44",
            )
        ]
        assert solo(129) == [
            (
                "Bloqueo",
                "Dispositivo: 192.168.100.31 · Correo: martin@gama.com · Intentos: 5 · "
                "Hasta: 23/11/2026 00:00:19",
            )
        ]
        assert solo(132) == [
            ("Fórmula", "Ganancia (%): 40 → 45"),
            ("Datos de la operación", "Productos recalculados: 1492"),
        ]

    def test_la_identificacion_de_cada_instancia(self, gerente):
        """[CP-2173]"""
        instancias = [
            ("Alta de marca", {"marca": {"nombre": "Bahco", "baja": False}}),
            (
                "Alta de categoría",
                {"categoría": {"nombre": "Plomería", "padre": None, "baja": False}},
            ),
            (
                "Alta de descuento por plazo",
                {"descuento": {"nombre_desc": "Liquidación de invierno", "porcentaje_desc": 15}},
            ),
            (
                "Alta de descuento por expiración",
                {
                    "descuento por expiración 2": {
                        "nombre_desc": "Leche de vencimiento cercano",
                        "porcentaje_desc": 30,
                    }
                },
            ),
            (
                "Nueva reserva",
                {
                    "reserva": {"cod_reserva": "RVA-00000012", "cliente": "Jorge Paz"},
                    "enlace": {
                        "cliente": "Jorge Paz",
                        "descuento": "Liquidación de invierno",
                        "codigo_enlace": PROTEGIDO,
                    },
                },
            ),
            (
                "Alta de cliente",
                {
                    "cliente": {
                        "nombre_cliente": "Jorge",
                        "apellido_cliente": "Paz",
                        "dni_cliente": "30111222",
                        "correo_cliente": "jorge@correo.com",
                    }
                },
            ),
            (
                "Baja de rol",
                {
                    "rol": {"nombre_rol": "Cajero", "permisos": []},
                    "usuario 3": {
                        "nombre_usuario": "Martín",
                        "apellido_usuario": "Sosa",
                        "correo_usuario": "martin@gama.com",
                    },
                },
            ),
            (
                "Alta de proveedor",
                {
                    "proveedor": {
                        "nombre_proveedor": "Distribuidora Pérez",
                        "correo_proveedor": "ventas@perez.com",
                    }
                },
            ),
            (
                "Respuesta de consulta",
                {
                    "consulta": {"cod_consulta": "CON-00000003", "estado": "Respondida"},
                    "respuesta": {
                        "proveedor": "Distribuidora Pérez",
                        "consulta": "CON-00000003",
                        "estado": "Respondida",
                    },
                },
            ),
            (
                "Pedido de mercancía",
                {"pedido": {"cod_pedido": "PED-00000007", "proveedor": "Distribuidora Pérez"}},
            ),
            (
                "Informe de ventas generado",
                {
                    "informe": {
                        "cod_informe": "INF-00000004",
                        "periodo_desde": "2026-05-01",
                        "periodo_hasta": "2026-10-31",
                    }
                },
            ),
            (
                "Actualización de catálogo",
                {
                    "catálogo": {
                        "proveedor": "Distribuidora Pérez",
                        "filas": [
                            {
                                "cod_prod_prov": "LT-01/b",
                                "cod_producto": "CLV001",
                                "nombre_producto": "Caja de clavos 2 pulgadas",
                                "precio_compra": "990.00",
                            }
                        ],
                    },
                    "modelo": {"baja": False},
                },
            ),
            (
                "Alta de cliente",
                {
                    "cliente": {
                        "nombre_cliente": "Ana",
                        "apellido_cliente": "Gil",
                        "correo_cliente": None,
                    }
                },
            ),
            (
                "Nueva reserva",
                {"enlace": {"cliente": "Jorge Paz", "descuento": None}},
            ),
        ]
        for numero, (operacion, posterior) in enumerate(instancias, start=140):
            guardar(
                numero, momento(18, 11, 10, numero - 140), operacion, gerente, posterior=posterior
            )
        contenido = reporte(gerente)

        identificaciones = [
            linea["identificacion"]
            for numero in range(140, 154)
            for linea in lineas(contenido, numero)
        ]
        assert identificaciones == [
            "Marca: Bahco",
            "Categoría: Plomería",
            "Descuento: Liquidación de invierno",
            "Descuento por expiración 2: Leche de vencimiento cercano",
            "Reserva: RVA-00000012",
            "Enlace: Jorge Paz – Liquidación de invierno",
            "Cliente: Jorge Paz (jorge@correo.com)",
            "Rol: Cajero",
            "Usuario 3: Martín Sosa (martin@gama.com)",
            "Proveedor: Distribuidora Pérez",
            "Consulta: CON-00000003",
            "Respuesta: Distribuidora Pérez – CON-00000003",
            "Pedido: PED-00000007",
            "Informe: INF-00000004",
            "Catálogo: Distribuidora Pérez",
            "Modelo",
            "Cliente: Ana Gil",
            "Enlace: Jorge Paz",
        ]
        assert lineas(contenido, 146)[0]["datos"] == "Permisos: —"

    def test_nada_se_recorta(self, gerente):
        """[CP-2174]"""
        codigos = [f"TOR{numero:03d}" for numero in range(1, 13)]
        nombres = [f"producto {n}" if n > 1 else "producto" for n in range(1, 13)]
        anterior = {
            nombre: {"cod_producto": codigo, "nombre": f"Tornillo {codigo}", "cant_stock": "10.00"}
            for nombre, codigo in zip(nombres, codigos)
        }
        posterior = {
            "pedido": {
                "cod_pedido": "PED-00000008",
                "productos": [
                    {"cod_producto": codigo, "cantidad": 5, "precio_total_compra": "5000.00"}
                    for codigo in codigos
                ],
            },
            **{nombre: dict(datos, cant_stock="15.00") for nombre, datos in anterior.items()},
        }
        guardar(
            160, momento(19, 11, 10), "Llegada de pedido", anterior=anterior, posterior=posterior
        )
        contenido = reporte(gerente)

        pedido, *productos = lineas(contenido, 160)
        assert [len(tabla) for tabla in pedido["listas"]["Productos"]] == [13]
        assert [producto["identificacion"] for producto in productos] == [
            f"{'Producto' if n == 1 else f'Producto {n}'}: {codigo} – Tornillo {codigo}"
            for n, codigo in zip(range(1, 13), codigos)
        ]
        assert all(p["datos"] == "Cantidad en stock: 10,00 → 15,00" for p in productos)
        assert " más" not in el_detalle(contenido, 160).texto()

    def test_un_log_de_la_formula_en_el_reporte(self, gerente):
        """[CP-2247]"""
        # Como lo guarda la modificación de la fórmula (D-1147).
        guardar(
            131,
            momento(20, 11, 18),
            "Modificación de fórmula de cálculo",
            gerente,
            anterior={"fórmula": {"iva": 21, "ganancia": 103}},
            posterior={"fórmula": {"iva": 21, "ganancia": 110}, "productos recalculados": 1492},
        )

        contenido = reporte(gerente, date(2026, 11, 20), date(2026, 11, 20))

        assert [(linea["identificacion"], linea["datos"]) for linea in lineas(contenido, 131)] == [
            ("Fórmula", "Ganancia (%): 103 → 110"),
            ("Datos de la operación", "Productos recalculados: 1492"),
        ]


# ############################################################################
# 3. EL PDF — D-1213
# ############################################################################


@pytest.mark.django_db
class TestElPdf:
    def test_el_pdf(self, gerente, martin, logs):
        """[CP-2175]"""
        corto = pdf_del_reporte(reporte(gerente))
        assert corto.startswith(b"%PDF")
        assert paginas(corto) == 1

        for hora in range(80):
            guardar(
                200 + hora,
                momento(17 + hora // 24, 11, hora % 24),
                "Inicio de sesión",
                martin,
                posterior={
                    "sesión": {"método": "Correo y contraseña", "dispositivo": "192.168.100.20"}
                },
            )
        largo = pdf_del_reporte(reporte(gerente))
        assert largo.startswith(b"%PDF")
        assert paginas(largo) > 1
