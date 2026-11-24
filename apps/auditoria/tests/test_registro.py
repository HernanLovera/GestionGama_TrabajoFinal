"""
Pruebas de cómo se registran las operaciones (paso 2a de auditoría) — Gestión Gama.

Pruebas de integración de la función que registra el log, de la que arma la
instancia de un objeto y del registro desde ejecutar_operacion, con objetos de
los módulos existentes (la caja de tornillos TOR001, los usuarios) guardados
directamente en la base. El reloj, fijo. Los anuncios, en un oyente de prueba.

Fuentes: RNF-01, RNF-03 y las decisiones del autor D-1136 a D-1144
(docs/Auditoria/pruebas/PRUEBAS_auditoria_registro.md), con D-1129 y D-1130.

Los nombres nuevos: en apps.auditoria.servicios, registrar_log(operacion,
usuario=None, anterior=None, posterior=None), que devuelve el log;
instancia(objeto), el diccionario con los campos del objeto; y OPERACIONES, la
lista de las operaciones con su tipo y su módulo. En ejecutar_operacion, los
datos antes (cómo obtener la instancia anterior) y despues (cómo obtener la
posterior a partir del resultado).
"""

import json
from datetime import timedelta

import pytest
from django.core.exceptions import ValidationError
from freezegun import freeze_time

from apps.auditoria.models import LogAuditoria, ReporteAuditoria
from apps.auditoria.servicios import OPERACIONES, instancia, registrar_log
from apps.comun.operaciones import ejecutar_operacion, operacion_realizada
from apps.inventario.models import ProductoEmpaquetado
from apps.inventario.tests.conftest import (  # noqa: F401
    categoria,
    datos_paquete,
    formula,
    marca,
    modelo,
    paquete,
    tamano,
)

from .conftest import en_hora, guardar_reporte

pytestmark = pytest.mark.django_db

AHORA = en_hora(22, 11, 10)


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


def umbral(producto):
    return ProductoEmpaquetado.objects.get(pk=producto.pk).umbral_minimo


def modificar_umbral(usuario, producto, valor):
    """La modificación del umbral mínimo, con la instancia del producto antes y después."""
    return ejecutar_operacion(
        usuario,
        "Modificación de umbral mínimo",
        producto.nombre,
        producto.modificar_umbral,
        valor,
        antes=lambda: {"producto": instancia(producto)},
        despues=lambda resultado: {"producto": instancia(resultado)},
    )


# ############################################################################
# 1. REGISTRAR EL LOG — D-1136
# ############################################################################


class TestRegistrarElLog:
    def test_el_log_de_una_operacion_de_un_usuario(self, gerente):
        """[CP-2049]"""
        anterior = {"producto": {"cod_producto": "TOR001", "umbral_minimo": "10"}}
        posterior = {"producto": {"cod_producto": "TOR001", "umbral_minimo": "20"}}

        with freeze_time(AHORA):
            log = registrar_log("Modificación de umbral mínimo", gerente, anterior, posterior)

        guardado = LogAuditoria.objects.get()
        assert guardado == log
        assert (
            guardado.tipo_operacion,
            guardado.modulo,
            guardado.operacion,
            guardado.fecha_hora,
            guardado.usuario,
            guardado.nombre_usuario,
            guardado.instancia_anterior,
            guardado.instancia_posterior,
        ) == (
            "Modificación",
            "Inventario",
            "Modificación de umbral mínimo",
            AHORA,
            gerente,
            "Gabriela Gómez",
            anterior,
            posterior,
        )
        assert OPERACIONES["Modificación de umbral mínimo"] == ("Modificación", "Inventario")

    def test_el_log_de_una_operacion_del_sistema(self):
        """[CP-2050]"""
        anterior = {"producto": {"cod_producto": "TOR001"}}

        with freeze_time(en_hora(22, 11, 0, 5)):
            registrar_log("Vencimiento de lotes", None, anterior)

        log = LogAuditoria.objects.get()
        assert (
            log.tipo_operacion,
            log.modulo,
            log.operacion,
            log.fecha_hora,
            log.usuario,
            log.nombre_usuario,
            log.instancia_anterior,
            log.instancia_posterior,
        ) == (
            "Baja",
            "Inventario",
            "Vencimiento de lotes",
            en_hora(22, 11, 0, 5),
            None,
            "Sistema",
            anterior,
            None,
        )

    @pytest.mark.parametrize("operacion", ["Consulta de producto", "Correo no enviado"])
    def test_una_operacion_fuera_de_la_lista(self, gerente, operacion):
        """[CP-2051]"""
        with pytest.raises(ValueError) as error:
            registrar_log(operacion, gerente)

        assert str(error.value) == f"La operación {operacion} no está en la lista de auditoría."
        assert LogAuditoria.objects.count() == 0


# ############################################################################
# 2. LA INSTANCIA — D-1137 a D-1139
# ############################################################################


class TestLaInstancia:
    def test_la_instancia_de_un_objeto(self, gerente, paquete):  # noqa: F811
        """[CP-2052]"""
        producto = ProductoEmpaquetado.objects.get(pk=paquete.pk)

        datos = instancia(producto)

        assert datos == {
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

        registrar_log("Alta de producto", gerente, posterior={"producto": datos})
        log = LogAuditoria.objects.get()
        assert log.instancia_anterior is None
        assert log.instancia_posterior == {"producto": datos}

    def test_los_datos_que_nunca_se_guardan(self, cajero):
        """[CP-2053]"""
        clave_cifrada = cajero.password
        anterior = instancia(cajero)
        cajero.id_google_usuario = "1234567890"
        cajero.save()
        posterior = instancia(cajero)

        with freeze_time(AHORA):
            registrar_log(
                "Vinculación con Google", cajero, {"usuario": anterior}, {"usuario": posterior}
            )

        log = LogAuditoria.objects.get()
        antes, despues = log.instancia_anterior["usuario"], log.instancia_posterior["usuario"]
        assert (antes["password"], despues["password"]) == ("(dato protegido)", "(dato protegido)")
        assert (antes["id_google_usuario"], despues["id_google_usuario"]) == (
            None,
            "(dato cambiado)",
        )
        guardado = json.dumps([log.instancia_anterior, log.instancia_posterior])
        assert clave_cifrada not in guardado
        assert "1234567890" not in guardado
        assert despues["correo_usuario"] == "cajero1@gama.com"

    def test_los_otros_datos_que_nunca_se_guardan(self, cajero):
        """[CP-2053]"""
        # La contraseña de un registro, la clave de cobro de una venta y el
        # código del enlace de una respuesta (respuesta 911), en los logs de las
        # operaciones que los guardan, con su forma (respuesta 1187).
        clave = "6f1c2d3e-0000-4000-8000-000000000001"
        registro = {
            "nombre_registro": "Lucía",
            "apellido_registro": "Fernández",
            "dni_registro": "33111222",
            "correo_registro": "lucia@gmail.com",
            "telefono_registro": "3874000000",
            "direccion_registro": "Calle de Prueba 100, Salta",
            "contrasena_registro": "pbkdf2$cifrada",
            "fecha_hora_registro": "2026-11-22T09:30:00-03:00",
            "estado": "Sin confirmar",
        }
        registrar_log(
            "Vencimiento de registro",
            None,
            {"registro": registro},
            {"registro": dict(registro, estado="Vencido")},
        )
        item = {
            "item_reserva": None,
            "producto": "TOR001 — Caja de tornillos 6x40",
            "descuento": None,
            "cantidad": "5.00",
            "precio_unit": "2240.00",
            "porcentaje_desc": 0,
            "sub_total": "11200.00",
            "descuento_monto": "0.00",
            "precio_total": "11200.00",
            "nombre_producto": "Caja de tornillos 6x40",
            "cod_producto": "TOR001",
            "tipo_producto": "Empaquetado",
        }
        registrar_log(
            "Registro de venta",
            cajero,
            {
                "producto": {
                    "cod_producto": "TOR001",
                    "nombre": "Caja de tornillos 6x40",
                    "cant_stock": "40.00",
                }
            },
            {
                "venta": {
                    "cod_venta": "VTA-00000001",
                    "cliente": None,
                    "usuario": "Ana Prueba",
                    "precio_total": "11200.00",
                    "metodo_de_pago": "Mercado Pago",
                    "clave_cobro": clave,
                    "estado": "Exitosa",
                    "items": [item],
                },
                "producto": {
                    "cod_producto": "TOR001",
                    "nombre": "Caja de tornillos 6x40",
                    "cant_stock": "35.00",
                },
            },
        )
        respuesta = {
            "proveedor": "Distribuidora Pérez S.R.L.",
            "consulta": "CON-00000001",
            "precio_total_consulta": None,
            "estado": "Pendiente",
            "codigo_enlace": "huella-perez",
            "enviado": True,
            "fecha_hora_respuesta": None,
            "productos": [
                {
                    "cod_producto": "TOR001",
                    "hay_disponible": None,
                    "precio_unit": None,
                    "precio_total": None,
                }
            ],
        }
        registrar_log(
            "Respuesta de consulta",
            None,
            {"respuesta": respuesta},
            {
                "respuesta": dict(
                    respuesta,
                    precio_total_consulta="19000.00",
                    estado="Respondida",
                    fecha_hora_respuesta="2026-11-22T10:00:00-03:00",
                    productos=[
                        {
                            "cod_producto": "TOR001",
                            "hay_disponible": True,
                            "precio_unit": "950.00",
                            "precio_total": "19000.00",
                        }
                    ],
                )
            },
        )

        vencimiento, venta, respondida = LogAuditoria.objects.order_by("pk")
        antes, despues = vencimiento.instancia_anterior, vencimiento.instancia_posterior
        assert antes["registro"]["contrasena_registro"] == "(dato protegido)"
        assert despues["registro"]["contrasena_registro"] == "(dato protegido)"
        assert despues["registro"]["estado"] == "Vencido"
        assert venta.instancia_posterior["venta"]["clave_cobro"] == "(dato protegido)"
        assert venta.instancia_posterior["venta"]["items"] == [item]
        antes, despues = respondida.instancia_anterior, respondida.instancia_posterior
        assert antes["respuesta"]["codigo_enlace"] == "(dato protegido)"
        assert despues["respuesta"]["codigo_enlace"] == "(dato protegido)"
        assert despues["respuesta"]["estado"] == "Respondida"
        assert despues["respuesta"]["productos"][0]["precio_unit"] == "950.00"
        guardado = json.dumps(
            [log.instancia_anterior for log in (vencimiento, venta, respondida)]
            + [log.instancia_posterior for log in (vencimiento, venta, respondida)]
        )
        for secreto in ("pbkdf2$cifrada", clave, "huella-perez"):
            assert secreto not in guardado

    def test_las_fechas_y_los_archivos(self, gerente, cajero):
        """[CP-2052]"""
        # Una fecha y hora, en la hora local (respuesta 911).
        cajero.last_login = en_hora(22, 11, 9, 30)
        cajero.save()
        # Leído de la base, que devuelve las fechas y horas en hora universal.
        cajero = type(cajero).objects.get(pk=cajero.pk)
        assert instancia(cajero)["last_login"] == "2026-11-22T09:30:00-03:00"

        # Un archivo, por su ruta; una fecha, en formato ISO; una referencia, por su nombre.
        datos = instancia(ReporteAuditoria.objects.get(pk=guardar_reporte(gerente).pk))
        assert datos["archivo"] == "reportes/RPA-00000001.pdf"
        assert datos["periodo_desde"] == "2026-11-22"
        assert datos["fecha_hora_creacion"] == "2026-11-22T11:00:00-03:00"
        assert datos["usuario"] == "Gabriela Gómez"


# ############################################################################
# 3. DESDE EJECUTAR_OPERACION — D-1144
# ############################################################################


class TestDesdeEjecutarOperacion:
    def test_la_operacion_y_su_log_juntos(self, gerente, paquete, anuncios):  # noqa: F811
        """[CP-2054]"""
        with freeze_time(AHORA):
            modificar_umbral(gerente, paquete, 20)

        assert umbral(paquete) == 20
        log = LogAuditoria.objects.get()
        assert (log.operacion, log.usuario, log.fecha_hora) == (
            "Modificación de umbral mínimo",
            gerente,
            AHORA,
        )
        assert log.instancia_anterior["producto"]["umbral_minimo"] == 10
        assert log.instancia_posterior["producto"]["umbral_minimo"] == 20
        assert log.instancia_posterior["producto"]["cod_producto"] == "TOR001"
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [
            ("Modificación de umbral mínimo", True)
        ]

    def test_si_el_log_falla_la_operacion_se_deshace(
        self, gerente, paquete, anuncios, monkeypatch  # noqa: F811
    ):
        """[CP-2055]"""

        def falla(*args, **kwargs):
            raise RuntimeError("no se pudo guardar el log")

        monkeypatch.setattr(LogAuditoria, "save", falla)

        with pytest.raises(RuntimeError):
            modificar_umbral(gerente, paquete, 20)

        assert umbral(paquete) == 10
        assert LogAuditoria.objects.count() == 0
        assert [(a["operacion"], a["exito"]) for a in anuncios] == [
            ("Modificación de umbral mínimo", False)
        ]

    def test_un_rechazo_por_datos_invalidos_no_deja_log(
        self, gerente, paquete, anuncios  # noqa: F811
    ):
        """[CP-2056]"""
        with pytest.raises(ValidationError):
            modificar_umbral(gerente, paquete, -5)

        assert umbral(paquete) == 10
        assert LogAuditoria.objects.count() == 0
        assert anuncios == []

    def test_un_rechazo_no_deshace_lo_guardado(self, gerente, paquete, anuncios):  # noqa: F811
        """[CP-2057]"""

        def guarda_y_rechaza():
            # Como la orden de pago que vence y después rechaza el pago (CP-752).
            ProductoEmpaquetado.objects.filter(pk=paquete.pk).update(umbral_minimo=15)
            raise ValidationError("El pago no se confirmó dentro del plazo.")

        with pytest.raises(ValidationError):
            ejecutar_operacion(
                gerente, "Modificación de umbral mínimo", paquete.nombre, guarda_y_rechaza
            )

        assert umbral(paquete) == 15
        assert LogAuditoria.objects.count() == 0
        assert anuncios == []

    def test_sin_instancias_el_log_queda_igual(self, gerente, paquete, anuncios):  # noqa: F811
        """[CP-2054]"""
        # Hasta que su módulo agregue las instancias (D-1144), la operación
        # deja su log sin ellas.
        with freeze_time(AHORA + timedelta(minutes=1)):
            ejecutar_operacion(
                gerente,
                "Modificación de umbral mínimo",
                paquete.nombre,
                paquete.modificar_umbral,
                15,
            )

        log = LogAuditoria.objects.get()
        assert (log.operacion, log.instancia_anterior, log.instancia_posterior) == (
            "Modificación de umbral mínimo",
            None,
            None,
        )
        assert umbral(paquete) == 15
