"""
Pruebas del modelo del módulo de Auditoría — Gestión Gama.

Pruebas del modelo (paso 1 del plan): el log, con y sin usuario, y sus reglas;
el reporte, con sus logs, y sus reglas; y que ni los logs, ni los reportes, ni
sus vínculos se puedan modificar ni borrar, por el modelo, en lote ni con SQL
directo.

Fuentes: RNF-01 a RNF-03; CU-60, CU-63; CO-70; el modelo relacional
(log_auditoria, reporte_auditoria, log_reporte) y las decisiones del autor
D-1128 a D-1135.

"Validar" es la validación completa del modelo (full_clean): los errores se
verifican por el dato en el que se informan. "Guardar sin validar" escribe
directamente en la base, para verificar sus restricciones: cada valor que la
validación rechaza también lo rechaza la base (D-1135).

Los nombres nuevos: los modelos LogAuditoria (tipo_operacion, operacion,
modulo, fecha_hora, usuario, nombre_usuario, instancia_anterior,
instancia_posterior), ReporteAuditoria (cod_reporte, usuario,
fecha_hora_creacion, periodo_desde, periodo_hasta, archivo) y LogReporte (log,
reporte); los logs de un reporte, reporte.logs, y los reportes de un log,
log.reportes.
"""

from datetime import date

import pytest
from django.core.exceptions import ValidationError
from django.db import DatabaseError, IntegrityError, connection, transaction

from apps.auditoria.models import LogAuditoria, LogReporte, ReporteAuditoria

from .conftest import (
    LATEX_ANTES,
    LATEX_DESPUES,
    SESION,
    TORNILLOS,
    datos_log,
    datos_reporte,
    en_hora,
    guardar_log,
    guardar_reporte,
)

# El umbral de TOR001, antes y después de su modificación.
UMBRAL_ANTES = {"producto": dict(TORNILLOS)}
UMBRAL_DESPUES = {"producto": dict(TORNILLOS, umbral_minimo=50, estado_stock="Stock bajo")}

pytestmark = pytest.mark.django_db

INMUTABLE = "Los registros de auditoría no se modifican ni se borran."


def campos_con_error(instancia):
    """Valida la instancia, que debe rechazarse, y devuelve los datos con error."""
    with pytest.raises(ValidationError) as error:
        instancia.full_clean()
    return set(error.value.message_dict)


def rechaza_la_base(instancia, error=IntegrityError):
    """Guarda la instancia sin validar: la base debe rechazarla."""
    with pytest.raises(error), transaction.atomic():
        instancia.save()


def rechaza_el_modelo(accion):
    """La acción debe rechazarse con el error de los registros de auditoría (D-1131)."""
    with pytest.raises(ValidationError) as error:
        accion()
    assert error.value.messages == [INMUTABLE]


def rechaza_el_sql(sentencia, parametros):
    """La sentencia SQL directa debe rechazarla la base (D-1131)."""
    with pytest.raises(DatabaseError), transaction.atomic():
        with connection.cursor() as cursor:
            cursor.execute(sentencia, parametros)


def tabla(modelo):
    return connection.ops.quote_name(modelo._meta.db_table)


# ############################################################################
# 1. EL LOG — D-1129, D-1130
# ############################################################################


class TestElLog:
    def test_guardar_logs(self, gerente):
        """[CP-2042]"""
        alta = LogAuditoria(**datos_log(gerente))
        modificacion = LogAuditoria(
            **datos_log(
                gerente,
                tipo_operacion="Modificación",
                operacion="Modificación de umbral mínimo",
                instancia_anterior=UMBRAL_ANTES,
                instancia_posterior=UMBRAL_DESPUES,
            )
        )
        sesion = LogAuditoria(
            **datos_log(
                gerente,
                tipo_operacion="Inicio de sesión",
                operacion="Inicio de sesión",
                modulo="Usuarios",
                instancia_posterior={"sesión": dict(SESION)},
            )
        )
        del_sistema = LogAuditoria(
            **datos_log(
                None,
                tipo_operacion="Baja",
                operacion="Vencimiento de lotes",
                instancia_anterior={"producto": dict(LATEX_ANTES)},
                instancia_posterior={"producto": dict(LATEX_DESPUES)},
            )
        )
        for log in (alta, modificacion, sesion, del_sistema):
            log.full_clean()
            log.save()

        guardados = list(LogAuditoria.objects.order_by("pk"))
        assert [log.pk for log in guardados] == sorted(log.pk for log in guardados)
        assert [
            (
                log.tipo_operacion,
                log.operacion,
                log.modulo,
                log.fecha_hora,
                log.usuario,
                log.nombre_usuario,
                log.instancia_anterior,
                log.instancia_posterior,
            )
            for log in guardados
        ] == [
            (
                "Alta",
                "Alta de producto",
                "Inventario",
                en_hora(22, 11, 10),
                gerente,
                "Gabriela Gómez",
                None,
                {"producto": TORNILLOS},
            ),
            (
                "Modificación",
                "Modificación de umbral mínimo",
                "Inventario",
                en_hora(22, 11, 10),
                gerente,
                "Gabriela Gómez",
                UMBRAL_ANTES,
                UMBRAL_DESPUES,
            ),
            (
                "Inicio de sesión",
                "Inicio de sesión",
                "Usuarios",
                en_hora(22, 11, 10),
                gerente,
                "Gabriela Gómez",
                None,
                {"sesión": SESION},
            ),
            (
                "Baja",
                "Vencimiento de lotes",
                "Inventario",
                en_hora(22, 11, 10),
                None,
                "Sistema",
                {"producto": LATEX_ANTES},
                {"producto": LATEX_DESPUES},
            ),
        ]

        # Los tipos y los módulos se muestran con su nombre completo, con tildes
        # (respuesta 894).
        assert [log.get_tipo_operacion_display() for log in guardados] == [
            "Alta",
            "Modificación",
            "Inicio de sesión",
            "Baja",
        ]
        assert LogAuditoria.Tipo.labels == [
            "Alta",
            "Baja",
            "Modificación",
            "Inicio de sesión",
            "Cierre de sesión",
        ]
        assert LogAuditoria.Modulo.labels == [
            "Inventario",
            "Descuentos",
            "Ventas",
            "Clientes",
            "Usuarios",
            "Roles",
            "Proveedores",
            "Pedidos",
            "Informes",
            "Auditoría",
        ]

    @pytest.mark.parametrize(
        ("cambios", "dato"),
        [
            ({"tipo_operacion": "Consulta"}, "tipo_operacion"),
            ({"modulo": "Contabilidad"}, "modulo"),
            ({"operacion": ""}, "operacion"),
            ({"usuario": None, "nombre_usuario": "Gabriela Gómez"}, "nombre_usuario"),
        ],
    )
    def test_las_reglas_del_log(self, gerente, cambios, dato):
        """[CP-2043]"""
        cambios = dict(cambios)
        log = LogAuditoria(**datos_log(cambios.pop("usuario", gerente), **cambios))

        # Paso 1: el modelo lo rechaza, en el dato que corresponde.
        assert dato in campos_con_error(log)

        # Paso 2: la base también.
        rechaza_la_base(log)
        assert LogAuditoria.objects.count() == 0

    def test_el_log_de_un_usuario_que_se_borra(self, cajero):
        """[CP-2044]"""
        log = guardar_log(
            cajero,
            tipo_operacion="Inicio de sesión",
            operacion="Inicio de sesión",
            modulo="Usuarios",
            instancia_posterior={"sesión": dict(SESION)},
        )
        numero = cajero.pk

        cajero.delete()

        log = LogAuditoria.objects.get(pk=log.pk)
        assert (log.usuario_id, log.nombre_usuario) == (numero, "Ana Prueba")
        assert (log.operacion, log.tipo_operacion) == ("Inicio de sesión", "Inicio de sesión")


# ############################################################################
# 2. EL REPORTE — D-1133
# ############################################################################


class TestElReporte:
    def test_guardar_un_reporte_con_sus_logs(self, gerente, cuatro_logs):
        """[CP-2045]"""
        reporte = ReporteAuditoria(**datos_reporte(gerente))
        reporte.full_clean()
        reporte.save()
        for log in cuatro_logs:
            vinculo = LogReporte(log=log, reporte=reporte)
            vinculo.full_clean()
            vinculo.save()

        reporte = ReporteAuditoria.objects.get(pk=reporte.pk)
        assert (
            reporte.cod_reporte,
            reporte.usuario,
            reporte.fecha_hora_creacion,
            reporte.periodo_desde,
            reporte.periodo_hasta,
            reporte.archivo.name,
        ) == (
            "RPA-00000001",
            gerente,
            en_hora(22, 11, 11),
            date(2026, 11, 22),
            date(2026, 11, 22),
            "reportes/RPA-00000001.pdf",
        )
        assert {v.log for v in reporte.logs.all()} == set(cuatro_logs)
        for log in cuatro_logs:
            assert [v.reporte for v in log.reportes.all()] == [reporte]

    @pytest.mark.parametrize(
        ("cambios", "dato"),
        [
            ({"cod_reporte": "RPA-1"}, "cod_reporte"),
            ({"cod_reporte": "INF-00000001"}, "cod_reporte"),
            (
                {"periodo_desde": date(2026, 11, 23), "periodo_hasta": date(2026, 11, 22)},
                "periodo_hasta",
            ),
            ({"archivo": ""}, "archivo"),
        ],
    )
    def test_las_reglas_del_reporte(self, gerente, cambios, dato):
        """[CP-2046]"""
        reporte = ReporteAuditoria(**datos_reporte(gerente, **cambios))

        # Paso 1: el modelo lo rechaza, en el dato que corresponde.
        assert dato in campos_con_error(reporte)

        # Paso 2: la base también.
        rechaza_la_base(reporte)
        assert ReporteAuditoria.objects.count() == 0

    def test_el_codigo_repetido_el_log_repetido_y_un_solo_dia(self, gerente, cuatro_logs):
        """[CP-2046]"""
        # Válido en el límite: desde y hasta el mismo día (el de los datos).
        reporte = ReporteAuditoria(**datos_reporte(gerente))
        reporte.full_clean()
        reporte.save()

        # Un segundo RPA-00000001.
        repetido = ReporteAuditoria(**datos_reporte(gerente))
        assert "cod_reporte" in campos_con_error(repetido)
        rechaza_la_base(repetido)

        # El mismo log dos veces en el reporte.
        LogReporte.objects.create(log=cuatro_logs[0], reporte=reporte)
        dos_veces = LogReporte(log=cuatro_logs[0], reporte=reporte)
        with pytest.raises(ValidationError):
            dos_veces.full_clean()
        rechaza_la_base(dos_veces)

        assert ReporteAuditoria.objects.count() == 1
        assert LogReporte.objects.count() == 1


# ############################################################################
# 3. NADA SE MODIFICA NI SE BORRA — D-1131
# ############################################################################


class TestNadaSeModificaNiSeBorra:
    def test_un_log_no_se_modifica_ni_se_borra(self, gerente):
        """[CP-2047]"""
        log = guardar_log(gerente)

        # Paso 1: por el modelo.
        log.operacion = "Modificación de producto"
        rechaza_el_modelo(log.save)
        rechaza_el_modelo(log.delete)

        # Paso 2: en lote.
        rechaza_el_modelo(lambda: LogAuditoria.objects.update(operacion="Otra"))
        rechaza_el_modelo(LogAuditoria.objects.all().delete)
        log.operacion = "Otra"
        rechaza_el_modelo(lambda: LogAuditoria.objects.bulk_update([log], ["operacion"]))

        # Paso 3: con SQL directo.
        rechaza_el_sql(f"UPDATE {tabla(LogAuditoria)} SET operacion = %s", ["Otra"])
        rechaza_el_sql(f"DELETE FROM {tabla(LogAuditoria)} WHERE id = %s", [log.pk])

        log = LogAuditoria.objects.get(pk=log.pk)
        assert (log.operacion, log.nombre_usuario) == ("Alta de producto", "Gabriela Gómez")
        assert LogAuditoria.objects.count() == 1

    def test_un_reporte_y_sus_vinculos_no_se_modifican_ni_se_borran(self, gerente, cuatro_logs):
        """[CP-2048]"""
        reporte = guardar_reporte(gerente, logs=cuatro_logs)
        vinculo = reporte.logs.first()

        # Paso 1: por el modelo.
        reporte.periodo_desde = date(2026, 11, 1)
        rechaza_el_modelo(reporte.save)
        rechaza_el_modelo(reporte.delete)
        rechaza_el_modelo(vinculo.delete)
        vinculo.log = cuatro_logs[1]
        rechaza_el_modelo(vinculo.save)

        # Paso 2: en lote.
        rechaza_el_modelo(lambda: ReporteAuditoria.objects.update(periodo_desde=date(2026, 11, 1)))
        rechaza_el_modelo(ReporteAuditoria.objects.all().delete)
        rechaza_el_modelo(lambda: LogReporte.objects.update(log=cuatro_logs[1]))
        rechaza_el_modelo(LogReporte.objects.all().delete)

        # Paso 3: con SQL directo.
        rechaza_el_sql(
            f"UPDATE {tabla(ReporteAuditoria)} SET periodo_desde = %s", [date(2026, 11, 1)]
        )
        rechaza_el_sql(f"DELETE FROM {tabla(ReporteAuditoria)} WHERE id = %s", [reporte.pk])
        rechaza_el_sql(f"DELETE FROM {tabla(LogReporte)} WHERE reporte_id = %s", [reporte.pk])

        reporte = ReporteAuditoria.objects.get(pk=reporte.pk)
        assert reporte.periodo_desde == date(2026, 11, 22)
        assert {v.log for v in reporte.logs.all()} == set(cuatro_logs)
