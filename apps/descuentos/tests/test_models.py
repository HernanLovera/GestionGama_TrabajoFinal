"""
Pruebas del modelo del módulo de Descuentos — Gestión Gama.

Pruebas unitarias del modelo: cada una ejercita una operación de los DSD sobre la
base de prueba y verifica lo que queda registrado o el error que se informa, en
el dato que corresponde.

Fuentes: CU-87 a CU-93, CU-96 a CU-99 y CU-119; los contratos CO-97, CO-99,
CO-101, CO-102, CO-104 a CO-106, CO-108, CO-111, CO-112 y CO-135; sus DSD;
RNF-04, RNF-05 y RNF-07; el modelo relacional (Descuento, DescPorPlazo,
DescPorExpiracion, Producto_DescPlazo, Lote) y las decisiones del autor D-147 a
D-168, D-269, D-340 (la carga de lotes con ventas simultáneas, con dos
conexiones a la base) y D-410 a D-412 (la carga de lotes por fecha).

Las operaciones que dependen del día reciben la fecha como dato (HOY, en
conftest). Los errores se verifican por el dato en el que se informan, no por su
texto (D-83).
"""

import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core.exceptions import NON_FIELD_ERRORS, ValidationError
from django.db import IntegrityError, transaction
from django.utils import timezone

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo, Descuento, Lote
from apps.descuentos.servicios import (
    descontar_lotes_por_fraccionamiento,
    descontar_unidades_de_lotes,
)
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.ventas.models import Venta
from apps.ventas.tests.test_registro import en_otra_conexion
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

from .conftest import HOY

MANANA = HOY + timedelta(days=1)
A_LAS_1030 = timezone.make_aware(datetime(2026, 10, 18, 10, 30))


def campos_con_error(funcion, *args, **kwargs):
    """Ejecuta la operación, que debe rechazarse, y devuelve los datos con error."""
    with pytest.raises(ValidationError) as error:
        funcion(*args, **kwargs)
    return set(error.value.message_dict)


def en(dias):
    """La fecha dentro de `dias` días desde HOY."""
    return HOY + timedelta(days=dias)


# ############################################################################
# 1. ALTA DE DESCUENTO POR PLAZO — CU-87, CO-97 y su DSD, D-147 a D-151
# ############################################################################


class TestAltaDescPorPlazo:
    def test_alta_valida(self, paquete, otro_paquete):
        """[CP-282]"""
        descuento = DescPorPlazo.crear([paquete, otro_paquete], "Verano", 20, 1, 1, 31, 3)

        descuento.refresh_from_db()
        assert isinstance(descuento, Descuento)
        assert (descuento.nombre_desc, descuento.porcentaje_desc) == ("Verano", 20)
        assert (descuento.dia_inicio, descuento.mes_inicio) == (1, 1)
        assert (descuento.dia_finalizacion, descuento.mes_finalizacion) == (31, 3)
        assert descuento.estado_desc == "Activo"
        assert descuento.baja is False
        assert {p.pk for p in descuento.productos.all()} == {paquete.pk, otro_paquete.pk}

    @pytest.mark.parametrize(
        "cambio, campo",
        [
            ({"nombre_desc": ""}, "nombre_desc"),
            ({"nombre_desc": "x" * 51}, "nombre_desc"),
            ({"porcentaje_desc": None}, "porcentaje_desc"),
            ({"dia_inicio": None}, "dia_inicio"),
            ({"mes_inicio": None}, "mes_inicio"),
            ({"dia_finalizacion": None}, "dia_finalizacion"),
            ({"mes_finalizacion": None}, "mes_finalizacion"),
        ],
    )
    def test_datos_obligatorios(self, paquete, cambio, campo):
        """[CP-283]"""
        datos = dict(
            nombre_desc="Verano",
            porcentaje_desc=20,
            dia_inicio=1,
            mes_inicio=1,
            dia_finalizacion=31,
            mes_finalizacion=3,
        )
        datos.update(cambio)

        assert campo in campos_con_error(DescPorPlazo.crear, [paquete], **datos)
        assert not DescPorPlazo.objects.exists()

    @pytest.mark.parametrize("porcentaje", [0, 100, Decimal("10.5"), -5])
    def test_porcentaje_fuera_de_rango_o_no_entero(self, paquete, porcentaje):
        """[CP-284]"""
        errores = campos_con_error(DescPorPlazo.crear, [paquete], "Verano", porcentaje, 1, 1, 31, 3)

        assert "porcentaje_desc" in errores
        assert not DescPorPlazo.objects.exists()

    @pytest.mark.parametrize("porcentaje", [1, 99])
    def test_porcentaje_en_los_limites(self, paquete, porcentaje):
        """[CP-285]"""
        descuento = DescPorPlazo.crear([paquete], "Verano", porcentaje, 1, 1, 31, 3)

        assert descuento.porcentaje_desc == porcentaje

    @pytest.mark.parametrize(
        "fechas, campo",
        [
            ((31, 4, 30, 5), "dia_inicio"),  # el 31/04 no existe
            ((30, 2, 15, 3), "dia_inicio"),  # el 30/02 no existe
            ((32, 1, 15, 3), "dia_inicio"),
            ((0, 1, 15, 3), "dia_inicio"),
            ((15, 13, 15, 3), "mes_inicio"),
            ((15, 0, 15, 3), "mes_inicio"),
            ((1, 1, 31, 6), "dia_finalizacion"),  # el 31/06 no existe
            ((1, 1, 15, 13), "mes_finalizacion"),
        ],
    )
    def test_fechas_inexistentes(self, paquete, fechas, campo):
        """[CP-286]"""
        assert campo in campos_con_error(DescPorPlazo.crear, [paquete], "Verano", 20, *fechas)
        assert not DescPorPlazo.objects.exists()

    @pytest.mark.parametrize(
        "fechas",
        [
            (29, 2, 15, 3),  # el 29/02 existe (en los años bisiestos)
            (1, 12, 2, 10),  # cruza el fin de año
            (1, 12, 31, 1),
            (15, 5, 15, 5),  # un solo día
        ],
    )
    def test_fechas_validas(self, paquete, fechas):
        """[CP-287]"""
        descuento = DescPorPlazo.crear([paquete], "Verano", 20, *fechas)

        assert descuento.pk is not None

    def test_sin_productos(self, db):
        """[CP-288]"""
        assert "productos" in campos_con_error(DescPorPlazo.crear, [], "Verano", 20, 1, 1, 31, 3)
        assert not DescPorPlazo.objects.exists()

    def test_producto_dado_de_baja(self, paquete, otro_paquete):
        """[CP-289]"""
        ProductoEmpaquetado.objects.filter(pk=otro_paquete.pk).update(baja=True)
        otro_paquete.refresh_from_db()

        errores = campos_con_error(
            DescPorPlazo.crear, [paquete, otro_paquete], "Verano", 20, 1, 1, 31, 3
        )

        assert "productos" in errores
        assert not DescPorPlazo.objects.exists()


# ############################################################################
# 2. MODIFICACIÓN DE DESCUENTO POR PLAZO — CU-88, CO-99 y su DSD
# ############################################################################


class TestModificarDescPorPlazo:
    def test_modificacion_valida(self, desc_plazo, paquete):
        """[CP-290]"""
        assert desc_plazo.modificar("Verano 2027", 35) is desc_plazo

        desc_plazo.refresh_from_db()
        assert (desc_plazo.nombre_desc, desc_plazo.porcentaje_desc) == ("Verano 2027", 35)
        assert (desc_plazo.dia_inicio, desc_plazo.mes_inicio) == (1, 1)
        assert (desc_plazo.dia_finalizacion, desc_plazo.mes_finalizacion) == (31, 3)
        assert {p.pk for p in desc_plazo.productos.all()} == {paquete.pk}

    @pytest.mark.parametrize(
        "nombre, porcentaje, campo",
        [
            ("", 35, "nombre_desc"),
            ("Verano", None, "porcentaje_desc"),
            ("Verano", 0, "porcentaje_desc"),
            ("Verano", 100, "porcentaje_desc"),
            ("Verano", Decimal("12.5"), "porcentaje_desc"),
        ],
    )
    def test_datos_invalidos(self, desc_plazo, nombre, porcentaje, campo):
        """[CP-291]"""
        assert campo in campos_con_error(desc_plazo.modificar, nombre, porcentaje)

        desc_plazo.refresh_from_db()
        assert (desc_plazo.nombre_desc, desc_plazo.porcentaje_desc) == ("Verano", 20)

    def test_dado_de_baja_no_se_modifica(self, desc_plazo):
        """[CP-292]"""
        desc_plazo.dar_baja()

        with pytest.raises(ValidationError):
            desc_plazo.modificar("Otro", 35)
        desc_plazo.refresh_from_db()
        assert desc_plazo.nombre_desc == "Verano"


# ############################################################################
# 3. ACTIVAR Y DESACTIVAR DESCUENTO POR PLAZO — CU-98, CU-99, CO-111, CO-112
# ############################################################################


class TestActivarDesactivarDescPorPlazo:
    def test_desactivar_y_activar(self, desc_plazo):
        """[CP-293]"""
        assert desc_plazo.desactivar() is desc_plazo
        desc_plazo.refresh_from_db()
        assert desc_plazo.estado_desc == "Inactivo"

        assert desc_plazo.activar() is desc_plazo
        desc_plazo.refresh_from_db()
        assert desc_plazo.estado_desc == "Activo"

    def test_activar_un_activo_o_desactivar_un_inactivo(self, desc_plazo):
        """[CP-294]"""
        with pytest.raises(ValidationError):
            desc_plazo.activar()
        desc_plazo.desactivar()
        with pytest.raises(ValidationError):
            desc_plazo.desactivar()
        desc_plazo.refresh_from_db()
        assert desc_plazo.estado_desc == "Inactivo"

    @pytest.mark.parametrize("operacion", ["activar", "desactivar"])
    def test_dado_de_baja_no_cambia_de_estado(self, desc_plazo, operacion):
        """[CP-295]"""
        if operacion == "activar":
            desc_plazo.desactivar()
        estado = desc_plazo.estado_desc
        desc_plazo.dar_baja()

        with pytest.raises(ValidationError):
            getattr(desc_plazo, operacion)()
        desc_plazo.refresh_from_db()
        assert desc_plazo.estado_desc == estado


# ############################################################################
# 4. BAJA DE DESCUENTO POR PLAZO — CU-89, CO-101 y su DSD, D-150, D-163
# ############################################################################


class TestBajaDescPorPlazo:
    def test_baja_logica(self, desc_plazo, paquete):
        """[CP-296]"""
        desc_plazo.dar_baja()

        desc_plazo.refresh_from_db()
        assert desc_plazo.baja is True
        assert desc_plazo.nombre_desc == "Verano"
        assert {p.pk for p in desc_plazo.productos.all()} == {paquete.pk}  # trazabilidad

    def test_ya_dado_de_baja(self, desc_plazo):
        """[CP-297]"""
        desc_plazo.dar_baja()

        with pytest.raises(ValidationError):
            desc_plazo.dar_baja()


# ############################################################################
# 5. VIGENCIA DEL DESCUENTO POR PLAZO — RNF-04, CU-98 paso 3, D-151, D-152
# ############################################################################


class TestVigenciaDescPorPlazo:
    @pytest.mark.parametrize(
        "fechas, dia, vigente",
        [
            ((10, 3, 20, 3), date(2026, 3, 10), True),  # el día de inicio
            ((10, 3, 20, 3), date(2026, 3, 20), True),  # el día de finalización
            ((10, 3, 20, 3), date(2026, 3, 9), False),
            ((10, 3, 20, 3), date(2026, 3, 21), False),
            ((10, 3, 20, 3), date(2031, 3, 15), True),  # se repite todos los años
            ((1, 12, 31, 1), date(2026, 12, 15), True),  # cruza el fin de año
            ((1, 12, 31, 1), date(2027, 1, 15), True),
            ((1, 12, 31, 1), date(2026, 6, 15), False),
            ((1, 12, 31, 1), date(2026, 11, 30), False),
            ((1, 12, 31, 1), date(2027, 2, 1), False),
        ],
    )
    def test_aplica_en_la_fecha(self, paquete, fechas, dia, vigente):
        """[CP-298]"""
        descuento = DescPorPlazo.crear([paquete], "Temporada", 20, *fechas)

        assert descuento.aplica_en(dia) is vigente

    @pytest.mark.parametrize("caso", ["inactivo", "dado_de_baja"])
    def test_inactivo_o_dado_de_baja_no_aplica(self, desc_plazo, caso):
        """[CP-299]"""
        if caso == "inactivo":
            desc_plazo.desactivar()
        else:
            desc_plazo.dar_baja()

        assert desc_plazo.aplica_en(date(2026, 2, 15)) is False


# ############################################################################
# 6. ALTA DE DESCUENTO POR EXPIRACIÓN — CU-90, CU-119, CO-102, CO-135 y sus DSD,
#    D-153, D-154, D-164
# ############################################################################


class TestAltaDescPorExpiracion:
    def test_alta_valida(self, paquete_expirable):
        """[CP-300]"""
        descuento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, paquete_expirable)

        descuento.refresh_from_db()
        assert isinstance(descuento, Descuento)
        assert (descuento.nombre_desc, descuento.porcentaje_desc) == ("Vencimiento latex", 25)
        assert descuento.dias_anticipacion == 10
        assert descuento.producto.pk == paquete_expirable.pk
        assert descuento.estado_desc == "Inactivo"  # sin lotes, no se aplica
        assert descuento.baja is False
        assert not descuento.lotes.exists()

    def test_fraccionado_expirable(self, paquete_expirable_por_peso):
        """[CP-301]"""
        fraccionado = paquete_expirable_por_peso.producto_fraccionado

        descuento = DescPorExpiracion.crear("Vencimiento cemento suelto", 30, 5, fraccionado)

        assert descuento.producto.pk == fraccionado.pk

    @pytest.mark.parametrize(
        "nombre, porcentaje, dias, campo",
        [
            ("", 25, 10, "nombre_desc"),
            ("x" * 51, 25, 10, "nombre_desc"),
            ("Vto", None, 10, "porcentaje_desc"),
            ("Vto", 0, 10, "porcentaje_desc"),
            ("Vto", 100, 10, "porcentaje_desc"),
            ("Vto", Decimal("2.5"), 10, "porcentaje_desc"),
            ("Vto", 25, None, "dias_anticipacion"),
            ("Vto", 25, 1, "dias_anticipacion"),
            ("Vto", 25, 0, "dias_anticipacion"),
            ("Vto", 25, Decimal("2.5"), "dias_anticipacion"),
        ],
    )
    def test_datos_invalidos(self, paquete_expirable, nombre, porcentaje, dias, campo):
        """[CP-302]"""
        errores = campos_con_error(
            DescPorExpiracion.crear, nombre, porcentaje, dias, paquete_expirable
        )

        assert campo in errores
        assert not DescPorExpiracion.objects.exists()

    def test_dias_de_anticipacion_minimos(self, paquete_expirable):
        """[CP-303]"""
        assert DescPorExpiracion.crear("Vto", 25, 2, paquete_expirable).dias_anticipacion == 2

    @pytest.mark.parametrize("caso", ["sin_producto", "no_expirable", "dado_de_baja"])
    def test_producto_no_admitido(self, request, paquete_expirable, caso):
        """[CP-304]"""
        if caso == "sin_producto":
            producto = None
        elif caso == "no_expirable":
            producto = request.getfixturevalue("paquete")
        else:
            ProductoEmpaquetado.objects.filter(pk=paquete_expirable.pk).update(baja=True)
            producto = paquete_expirable
            producto.refresh_from_db()

        assert "producto" in campos_con_error(DescPorExpiracion.crear, "Vto", 25, 10, producto)
        assert not DescPorExpiracion.objects.exists()

    def test_un_solo_descuento_vigente_por_producto(self, desc_expiracion, paquete_expirable):
        """[CP-305]"""
        errores = campos_con_error(DescPorExpiracion.crear, "Otro", 30, 5, paquete_expirable)
        assert "producto" in errores

        desc_expiracion.dar_baja()  # con el anterior dado de baja, se admite otro
        nuevo = DescPorExpiracion.crear("Otro", 30, 5, paquete_expirable)
        assert nuevo.pk != desc_expiracion.pk


# ############################################################################
# 7. MODIFICACIÓN DE DESCUENTO POR EXPIRACIÓN — CU-92, CO-108 y su DSD, D-155
# ############################################################################


class TestModificarDescPorExpiracion:
    def test_modificacion_valida(self, desc_expiracion):
        """[CP-306]"""
        assert desc_expiracion.modificar("Vto latex", 40, 15, fecha=HOY) is desc_expiracion

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.nombre_desc == "Vto latex"
        assert (desc_expiracion.porcentaje_desc, desc_expiracion.dias_anticipacion) == (40, 15)

    def test_la_nueva_anticipacion_actualiza_el_estado(self, desc_expiracion):
        """[CP-307]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(12))], fecha=HOY)
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == "Inactivo"  # 12 días > 10 de anticipación

        desc_expiracion.modificar("Vencimiento latex", 25, 12, fecha=HOY)

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == "Activo"  # 12 días = 12 de anticipación

    @pytest.mark.parametrize(
        "nombre, porcentaje, dias, campo",
        [
            ("", 25, 10, "nombre_desc"),
            ("Vto", 100, 10, "porcentaje_desc"),
            ("Vto", 25, 1, "dias_anticipacion"),
            ("Vto", 25, None, "dias_anticipacion"),
        ],
    )
    def test_datos_invalidos(self, desc_expiracion, nombre, porcentaje, dias, campo):
        """[CP-308]"""
        assert campo in campos_con_error(desc_expiracion.modificar, nombre, porcentaje, dias)

        desc_expiracion.refresh_from_db()
        assert (desc_expiracion.porcentaje_desc, desc_expiracion.dias_anticipacion) == (25, 10)

    def test_dado_de_baja_no_se_modifica(self, desc_expiracion):
        """[CP-309]"""
        desc_expiracion.dar_baja()

        with pytest.raises(ValidationError):
            desc_expiracion.modificar("Otro", 30, 5)


# ############################################################################
# 8. BAJA DE DESCUENTO POR EXPIRACIÓN — CU-93, D-163, D-164
# ############################################################################


class TestBajaDescPorExpiracion:
    def test_baja_logica(self, desc_expiracion):
        """[CP-310]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        desc_expiracion.dar_baja()

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.baja is True
        assert desc_expiracion.lotes.count() == 1  # se conserva la trazabilidad

    def test_ya_dado_de_baja(self, desc_expiracion):
        """[CP-311]"""
        desc_expiracion.dar_baja()

        with pytest.raises(ValidationError):
            desc_expiracion.dar_baja()


# ############################################################################
# 9. CARGA DE LOTES — CU-91, CO-104 a CO-106 y sus DSD, RNF-05, RNF-07,
#    D-156 a D-160
# ############################################################################


class TestCargaDeLotes:
    def test_unidades_por_cargar(self, desc_expiracion):
        """[CP-312]"""
        assert desc_expiracion.unidades_por_cargar() == Decimal("30")

        desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        assert desc_expiracion.unidades_por_cargar() == Decimal("0")

    def test_carga_valida(self, desc_expiracion):
        """[CP-313]"""
        lotes = desc_expiracion.asociar_lotes(
            [(Decimal("10"), en(5)), (Decimal("20"), en(60))], fecha=HOY
        )

        guardados = list(desc_expiracion.lotes.order_by("fecha_expiracion"))
        assert [(lote.cant_unidades, lote.fecha_expiracion) for lote in guardados] == [
            (Decimal("10"), en(5)),
            (Decimal("20"), en(60)),
        ]
        assert len(lotes) == 2
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == "Activo"  # un lote vence en 5 días

    def test_la_carga_deja_solo_los_lotes_de_la_lista(self, desc_expiracion):
        """[CP-314]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        desc_expiracion.asociar_lotes([(Decimal("15"), en(40)), (Decimal("15"), en(80))], fecha=HOY)

        assert sorted(lote.fecha_expiracion for lote in desc_expiracion.lotes.all()) == [
            en(40),
            en(80),
        ]
        assert Lote.objects.count() == 2

    @pytest.mark.parametrize(
        "lotes, campo",
        [
            ([(Decimal("0"), en(60)), (Decimal("30"), en(60))], "cant_unidades"),
            ([(Decimal("-1"), en(60)), (Decimal("31"), en(60))], "cant_unidades"),
            ([(Decimal("2.5"), en(60)), (Decimal("27.5"), en(60))], "cant_unidades"),
            ([(None, en(60)), (Decimal("30"), en(60))], "cant_unidades"),
            ([(Decimal("30"), HOY - timedelta(days=1))], "fecha_expiracion"),
            ([(Decimal("30"), None)], "fecha_expiracion"),
        ],
    )
    def test_lote_invalido(self, desc_expiracion, lotes, campo):
        """[CP-315]"""
        assert campo in campos_con_error(desc_expiracion.asociar_lotes, lotes, fecha=HOY)
        assert not Lote.objects.exists()

    def test_fecha_minima_hoy(self, desc_expiracion):
        """[CP-316]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), HOY)], fecha=HOY)

        assert desc_expiracion.lotes.get().fecha_expiracion == HOY

    @pytest.mark.parametrize(
        "lotes",
        [
            [(Decimal("20"), en(60))],  # faltan 10
            [(Decimal("20"), en(60)), (Decimal("15"), en(90))],  # sobran 5
            [],
        ],
    )
    def test_el_total_debe_ser_el_stock(self, desc_expiracion, lotes):
        """[CP-317]"""
        assert "__all__" in campos_con_error(desc_expiracion.asociar_lotes, lotes, fecha=HOY)
        assert not Lote.objects.exists()

    def test_si_falla_quedan_los_lotes_anteriores(self, desc_expiracion):
        """[CP-318]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        with pytest.raises(ValidationError):
            desc_expiracion.asociar_lotes([(Decimal("10"), en(40))], fecha=HOY)

        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in desc_expiracion.lotes.all()
        ] == [(Decimal("30"), en(60))]

    def test_fraccionado_por_peso_admite_decimales(self, fraccionado_por_peso):
        """[CP-319]"""
        descuento = DescPorExpiracion.crear("Vto suelto", 30, 5, fraccionado_por_peso)

        descuento.asociar_lotes([(Decimal("12.25"), en(30)), (Decimal("25.25"), en(60))], fecha=HOY)
        assert descuento.lotes.count() == 2

        errores = campos_con_error(
            descuento.asociar_lotes,
            [(Decimal("12.255"), en(30)), (Decimal("25.245"), en(60))],
            fecha=HOY,
        )
        assert "cant_unidades" in errores  # más de dos decimales

    def test_empaquetado_por_peso_se_carga_en_paquetes_enteros(self, paquete_expirable_por_peso):
        """[CP-320]"""
        descuento = DescPorExpiracion.crear("Vto cemento", 30, 5, paquete_expirable_por_peso)

        errores = campos_con_error(
            descuento.asociar_lotes, [(Decimal("5.5"), en(30)), (Decimal("6.5"), en(60))], fecha=HOY
        )
        assert "cant_unidades" in errores

    def test_dado_de_baja_no_carga_lotes(self, desc_expiracion):
        """[CP-321]"""
        desc_expiracion.dar_baja()

        with pytest.raises(ValidationError):
            desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)
        assert not Lote.objects.exists()


# ############################################################################
# 10. ESTADO DEL DESCUENTO POR EXPIRACIÓN — RNF-05, CO-108, D-155, D-156
# ############################################################################


class TestEstadoDescPorExpiracion:
    @pytest.mark.parametrize(
        "vencimientos, estado",
        [
            ([10], "Activo"),  # faltan 10 días, igual a la anticipación
            ([9], "Activo"),
            ([11], "Inactivo"),
            ([60, 8], "Activo"),  # basta con un lote dentro de la anticipación
            ([60, 90], "Inactivo"),
        ],
    )
    def test_actualizar_estado(self, desc_expiracion, vencimientos, estado):
        """[CP-322]"""
        cantidad = Decimal("30") / len(vencimientos)
        desc_expiracion.asociar_lotes(
            [(cantidad, en(dias)) for dias in vencimientos], fecha=en(-30)
        )

        desc_expiracion.actualizar_estado(fecha=HOY)

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == estado


# ############################################################################
# 11. DESCUENTO DE UNIDADES DE LOS LOTES — RNF-05, DSD CO-29, D-71, D-77, D-161
# ############################################################################


class TestDescontarLotes:
    @pytest.fixture
    def con_lotes(self, desc_expiracion):
        """Lotes de 10 (vence en 20 días) y de 20 unidades (vence en 60)."""
        desc_expiracion.asociar_lotes([(Decimal("20"), en(60)), (Decimal("10"), en(20))], fecha=HOY)
        return desc_expiracion

    def test_descuenta_desde_el_que_vence_primero(self, con_lotes):
        """[CP-323]"""
        descontados = con_lotes.descontar_lotes(Decimal("15"), fecha=HOY)

        assert descontados == [(en(20), Decimal("10")), (en(60), Decimal("5"))]
        assert [(lote.cant_unidades, lote.fecha_expiracion) for lote in con_lotes.lotes.all()] == [
            (Decimal("15"), en(60))
        ]

    @pytest.mark.parametrize(
        "cantidad, quedan",
        [
            (Decimal("10"), [(Decimal("20"), 60)]),  # justo un lote
            (Decimal("4"), [(Decimal("6"), 20), (Decimal("20"), 60)]),
            (Decimal("30"), []),  # todo
        ],
    )
    def test_cantidades(self, con_lotes, cantidad, quedan):
        """[CP-324]"""
        con_lotes.descontar_lotes(cantidad, fecha=HOY)

        assert sorted(
            (lote.cant_unidades, lote.fecha_expiracion) for lote in con_lotes.lotes.all()
        ) == [(c, en(d)) for c, d in quedan]

    def test_mas_de_lo_cargado(self, con_lotes):
        """[CP-325]"""
        with pytest.raises(ValidationError):
            con_lotes.descontar_lotes(Decimal("31"), fecha=HOY)

        assert sum(lote.cant_unidades for lote in con_lotes.lotes.all()) == Decimal("30")

    def test_el_estado_se_actualiza(self, desc_expiracion):
        """[CP-326]"""
        desc_expiracion.asociar_lotes([(Decimal("10"), en(5)), (Decimal("20"), en(60))], fecha=HOY)
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == "Activo"

        desc_expiracion.descontar_lotes(Decimal("10"), fecha=HOY)  # se vende el lote próximo

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == "Inactivo"


# ############################################################################
# 12. PROPUESTA DE LOTES DEL FRACCIONADO — CU-91 alternativa 1, DSD CO-29, D-72
# ############################################################################


class TestPropuestaDeLotes:
    def test_un_lote_por_cada_lote_descontado(self, fraccionado_por_peso):
        """[CP-327]"""
        descuento = DescPorExpiracion.crear("Vto suelto", 30, 5, fraccionado_por_peso)
        descontados = [(en(20), Decimal("1")), (en(60), Decimal("2"))]  # en paquetes

        propuesta = descuento.calcular_propuesta_lotes(descontados, Decimal("25"))

        assert propuesta == [(en(20), Decimal("25")), (en(60), Decimal("50"))]
        assert not Lote.objects.exists()  # no se guarda


# ############################################################################
# 13. LOTES VENCIDOS — RNF-05, D-162
# ############################################################################


class TestLotesVencidos:
    def test_quitar_lotes_vencidos(self, desc_expiracion, paquete_expirable, avisos_de_inventario):
        """[CP-328]"""
        desc_expiracion.asociar_lotes(
            [(Decimal("5"), en(3)), (Decimal("10"), en(5)), (Decimal("15"), en(60))], fecha=HOY
        )

        # A los 5 días se elimina el de 3; el de 5 vence ese día y sigue (D-235).
        desc_expiracion.quitar_lotes_vencidos(fecha=en(5))

        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in desc_expiracion.lotes.all()
        ] == [(Decimal("10"), en(5)), (Decimal("15"), en(60))]
        paquete_expirable.refresh_from_db()
        assert paquete_expirable.cant_stock == Decimal("25")  # 30 - 5

        # Al día siguiente se elimina también el de 5.
        desc_expiracion.quitar_lotes_vencidos(fecha=en(6))

        assert [
            (lote.cant_unidades, lote.fecha_expiracion) for lote in desc_expiracion.lotes.all()
        ] == [(Decimal("15"), en(60))]
        paquete_expirable.refresh_from_db()
        assert paquete_expirable.cant_stock == Decimal("15")  # 25 - 10
        # Las unidades vencidas ya salieron de sus lotes: inventario no le avisa a
        # descuentos que las descuente otra vez (DEP-07d).
        avisos_de_inventario.descontar_unidades_de_lotes.assert_not_called()
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == "Inactivo"

    def test_sin_lotes_vencidos_no_cambia_nada(self, desc_expiracion, paquete_expirable):
        """[CP-329]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        desc_expiracion.quitar_lotes_vencidos(fecha=HOY)

        assert desc_expiracion.lotes.count() == 1
        paquete_expirable.refresh_from_db()
        assert paquete_expirable.cant_stock == Decimal("30")

    def test_un_lote_vence_al_terminar_el_dia_de_su_fecha(self, desc_expiracion, paquete_expirable):
        """[CP-448]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(5))], fecha=HOY)  # anticipación 10

        # El día del vencimiento el lote todavía existe y el descuento se aplica.
        assert Descuento.porcentaje_vigente(paquete_expirable, en(5)) == 25
        desc_expiracion.actualizar_estado(fecha=en(5))
        assert desc_expiracion.estado_desc == "Activo"
        # Al día siguiente ya venció: no cuenta, aunque la tarea todavía no lo haya
        # eliminado.
        assert Descuento.porcentaje_vigente(paquete_expirable, en(6)) == 0
        desc_expiracion.actualizar_estado(fecha=en(6))
        assert desc_expiracion.estado_desc == "Inactivo"


# ############################################################################
# 14. MEJOR DESCUENTO Y PRECIO CON DESCUENTO — RNF-04, CU-96, CU-97, D-165, D-166
# ############################################################################


class TestMejorDescuento:
    def test_sin_descuentos(self, paquete):
        """[CP-330]"""
        assert Descuento.porcentaje_vigente(paquete, HOY) == 0
        assert Descuento.precio_con_descuento(paquete, HOY) == Decimal("2240.00")

    def test_plazo_vigente_y_fuera_de_rango(self, desc_plazo, paquete):
        """[CP-331]"""
        assert Descuento.porcentaje_vigente(paquete, date(2026, 2, 15)) == 20
        assert Descuento.porcentaje_vigente(paquete, date(2026, 6, 15)) == 0

    @pytest.mark.parametrize("caso", ["inactivo", "dado_de_baja"])
    def test_plazo_inactivo_o_dado_de_baja(self, desc_plazo, paquete, caso):
        """[CP-332]"""
        desc_plazo.desactivar() if caso == "inactivo" else desc_plazo.dar_baja()

        assert Descuento.porcentaje_vigente(paquete, date(2026, 2, 15)) == 0

    def test_expiracion_dado_de_baja(self, desc_expiracion, paquete_expirable):
        """[CP-332]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(5))], fecha=HOY)  # vence en 5 días
        desc_expiracion.dar_baja()

        assert Descuento.porcentaje_vigente(paquete_expirable, HOY) == 0

    def test_producto_dado_de_baja(self, desc_plazo, paquete, paquete_expirable, desc_expiracion):
        """[CP-351]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(5))], fecha=HOY)  # vence en 5 días
        ProductoEmpaquetado.objects.filter(pk__in=[paquete.pk, paquete_expirable.pk]).update(
            baja=True
        )
        paquete.refresh_from_db()
        paquete_expirable.refresh_from_db()

        # Sus descuentos siguen vigentes, pero a un producto dado de baja no se le aplican.
        assert Descuento.porcentaje_vigente(paquete, date(2026, 2, 15)) == 0
        assert Descuento.porcentaje_vigente(paquete_expirable, HOY) == 0

    def test_expiracion_segun_sus_lotes(self, desc_expiracion, paquete_expirable):
        """[CP-333]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(20))], fecha=HOY)

        assert Descuento.porcentaje_vigente(paquete_expirable, HOY) == 0  # faltan 20
        assert Descuento.porcentaje_vigente(paquete_expirable, en(10)) == 25  # faltan 10

    def test_se_aplica_el_mayor(self, paquete_expirable, desc_expiracion):
        """[CP-334]"""
        DescPorPlazo.crear([paquete_expirable], "Plazo 10", 10, 1, 1, 31, 12)
        DescPorPlazo.crear([paquete_expirable], "Plazo 30", 30, 1, 1, 31, 12)
        desc_expiracion.asociar_lotes([(Decimal("30"), en(5))], fecha=HOY)  # 25 %

        assert Descuento.porcentaje_vigente(paquete_expirable, HOY) == 30

    def test_otro_producto_no_recibe_el_descuento(self, desc_plazo, otro_paquete):
        """[CP-335]"""
        assert Descuento.porcentaje_vigente(otro_paquete, date(2026, 2, 15)) == 0

    @pytest.mark.parametrize(
        "precio_compra, porcentaje, esperado",
        [
            (Decimal("1000.00"), 25, Decimal("1680.00")),  # 2240,00 - 25 %
            (Decimal("551.14"), 15, Decimal("1049.37")),  # 1234,55 × 0,85 = 1049,3675
            (Decimal("446.49"), 15, Decimal("850.12")),  # 1000,14 × 0,85 = 850,119
            (Decimal("625.00"), 10, Decimal("1260.00")),  # 1400,00 × 0,90
        ],
    )
    def test_precio_con_descuento(self, datos_paquete, precio_compra, porcentaje, esperado):
        """[CP-336]"""
        producto = ProductoEmpaquetado.crear(**dict(datos_paquete, precio_compra=precio_compra))
        DescPorPlazo.crear([producto], "Plazo", porcentaje, 1, 1, 31, 12)

        assert Descuento.precio_con_descuento(producto, HOY) == esperado

    def test_redondeo_comercial(self, datos_paquete):
        """[CP-337]"""
        # 2240,09 × 0,50 = 1120,045: la mitad sube a 1120,05 (no queda en 1120,04).
        producto = ProductoEmpaquetado.crear(
            **dict(datos_paquete, precio_compra=Decimal("1000.04"))
        )
        DescPorPlazo.crear([producto], "Plazo", 50, 1, 1, 31, 12)

        assert producto.precio_venta == Decimal("2240.09")
        assert Descuento.precio_con_descuento(producto, HOY) == Decimal("1120.05")

    def test_precio_rebajado_con_el_porcentaje_del_descuento(
        self, datos_paquete, desc_expiracion, paquete_expirable
    ):
        """[CP-369]"""
        producto = ProductoEmpaquetado.crear(
            **dict(datos_paquete, precio_compra=Decimal("1000.04"))
        )
        plazo = DescPorPlazo.crear([producto], "Plazo", 50, 1, 1, 31, 12).desactivar()

        # Con el porcentaje del propio descuento, se aplique o no: los dos están inactivos.
        assert plazo.precio_rebajado(producto) == Decimal("1120.05")  # 1120,045: la mitad sube
        assert desc_expiracion.precio_rebajado(paquete_expirable) == Decimal("1680.00")


# ############################################################################
# LOTES DE UN DESCUENTO DADO DE BAJA — RNF-05, D-167, D-175, D-269
# ############################################################################


def guardados(descuento):
    """Los lotes guardados del descuento, como (cantidad, fecha)."""
    return [(lote.cant_unidades, lote.fecha_expiracion) for lote in descuento.lotes.all()]


class TestLotesDeUnDescuentoDadoDeBaja:
    @pytest.fixture
    def dado_de_baja(self, desc_expiracion):
        """
        "Vencimiento latex" (10 días) de LAT004 (stock 30), con lotes de 10 (vence en
        3 días, dentro de la anticipación) y 20 (en 60), dado de baja.
        """
        desc_expiracion.asociar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)
        desc_expiracion.dar_baja()
        return desc_expiracion

    def test_un_lote_vencido_no_se_elimina_ni_descuenta_stock(
        self, dado_de_baja, paquete_expirable
    ):
        """[CP-507]"""
        dado_de_baja.quitar_lotes_vencidos(fecha=en(10))  # el lote de 3 días ya venció

        assert guardados(dado_de_baja) == [(Decimal("10"), en(3)), (Decimal("20"), en(60))]
        paquete_expirable.refresh_from_db()
        assert paquete_expirable.cant_stock == Decimal("30")

    def test_sus_lotes_no_se_descuentan(self, dado_de_baja):
        """[CP-508]"""
        assert dado_de_baja.descontar_lotes(Decimal("5"), fecha=HOY) == []

        assert guardados(dado_de_baja) == [(Decimal("10"), en(3)), (Decimal("20"), en(60))]

    @pytest.mark.parametrize("operacion", ["aplicar", "precio", "cargar", "vender", "fraccionar"])
    def test_sus_lotes_no_afectan_al_sistema(
        self, desc_expiracion, paquete_expirable, paquete_expirable_por_peso, operacion
    ):
        """[CP-509]"""
        # El descuento tiene un lote dentro de la anticipación: sin la baja, se aplicaría.
        if operacion == "fraccionar":
            producto = paquete_expirable_por_peso
            descuento = DescPorExpiracion.crear("Vto cemento", 30, 10, producto)
            descuento.asociar_lotes([(Decimal("12"), en(3))], fecha=HOY)
        else:
            producto, descuento = paquete_expirable, desc_expiracion
            descuento.asociar_lotes([(Decimal("30"), en(3))], fecha=HOY)
        antes = guardados(descuento)
        descuento.dar_baja()

        if operacion == "aplicar":
            assert not descuento.aplica_en(HOY)
            assert Descuento.porcentaje_vigente(producto, HOY) == 0
        elif operacion == "precio":
            assert Descuento.precio_con_descuento(producto, HOY) == producto.precio_venta
        elif operacion == "cargar":
            with pytest.raises(ValidationError):
                descuento.asociar_lotes([(Decimal("30"), en(9))], fecha=HOY)
        elif operacion == "vender":  # una disminución de stock (DEP-07d)
            assert descontar_unidades_de_lotes(producto, Decimal("5")) == []
        else:  # fraccionar el paquete (DEP-07c)
            assert descontar_lotes_por_fraccionamiento(producto, 2) is None

        assert guardados(descuento) == antes

    def test_un_descuento_nuevo_del_producto_no_cuenta_sus_lotes(
        self, dado_de_baja, paquete_expirable
    ):
        """[CP-510]"""
        nuevo = DescPorExpiracion.crear("Vencimiento latex nuevo", 15, 5, paquete_expirable)

        assert not nuevo.lotes.exists()
        assert nuevo.unidades_por_cargar() == Decimal("30")
        # Con un lote que vence en 3 días, el viejo (10 días) aplicaría; el nuevo (5
        # días), también, pero solo cuenta su propio porcentaje cuando tenga lotes.
        assert Descuento.porcentaje_vigente(paquete_expirable, HOY) == 0
        nuevo.asociar_lotes([(Decimal("30"), en(4))], fecha=HOY)
        assert Descuento.porcentaje_vigente(paquete_expirable, HOY) == 15


# ############################################################################
# 23. OPCIONES EN LA BASE — MR (enum estado_desc), D-329
# ############################################################################


class TestOpcionesEnLaBase:
    @pytest.mark.parametrize("estado", ["Pausado", ""])
    def test_la_base_rechaza_un_estado_invalido(self, desc_plazo, estado):
        """[CP-592] paso 1"""
        with pytest.raises(IntegrityError), transaction.atomic():
            Descuento.objects.filter(pk=desc_plazo.pk).update(estado_desc=estado)

    @pytest.mark.parametrize("estado", ["Activo", "Inactivo"])
    def test_la_base_acepta_cada_estado(self, desc_plazo, estado):
        """[CP-592] paso 2"""
        Descuento.objects.filter(pk=desc_plazo.pk).update(estado_desc=estado)
        assert Descuento.objects.get(pk=desc_plazo.pk).estado_desc == estado


# ############################################################################
# 25. CARGA DE LOTES CON VENTAS SIMULTÁNEAS — CU-91, CO-106, CU-76, D-160, D-340
# ############################################################################


def stock_de(descuento):
    """El stock del producto del descuento, leído de la base."""
    return Producto.objects.get(pk=descuento.producto_id).cant_stock


@pytest.mark.django_db(transaction=True)
class TestCargaDeLotesConVentas:
    """
    La venta y los lotes son reales: en esta sección no se simula el aviso de
    inventario a descuentos. La reposición automática se simula (D-43).
    """

    @pytest.fixture(autouse=True)
    def avisos_de_inventario(self):
        """Reemplaza al de conftest: inventario descuenta de los lotes de verdad."""
        with patch("apps.inventario.models.iniciar_reposicion_automatica"):
            yield

    @pytest.fixture
    def cajero(self, db):
        return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")

    @pytest.fixture
    def con_lote(self, desc_expiracion):
        """LAT004 con stock 30 y un lote de 30 que vence el 17/12/2026."""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(60))], fecha=HOY)
        return desc_expiracion

    def test_la_carga_espera_a_la_venta_y_se_rechaza(self, con_lote, cajero):
        """[CP-629]"""
        _, items = Venta.armar([("LAT004", Decimal("5"))], fecha=HOY)

        with transaction.atomic():
            Venta.registrar(cajero, items, "Efectivo", None, fecha_hora=A_LAS_1030)
            hilo, carga = en_otra_conexion(
                lambda: con_lote.asociar_lotes([(Decimal("30"), en(70))], fecha=HOY)
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert isinstance(carga.get("error"), ValidationError)
        assert set(carga["error"].message_dict) == {NON_FIELD_ERRORS}
        assert re.search(r"\b25\b", " ".join(carga["error"].messages))
        assert Venta.objects.count() == 1
        assert stock_de(con_lote) == Decimal("25")
        assert guardados(con_lote) == [(Decimal("25"), en(60))]

    def test_la_venta_espera_a_la_carga(self, con_lote, cajero):
        """[CP-630]"""
        _, items = Venta.armar([("LAT004", Decimal("5"))], fecha=HOY)

        with transaction.atomic():
            con_lote.asociar_lotes([(Decimal("10"), en(40)), (Decimal("20"), en(80))], fecha=HOY)
            hilo, venta = en_otra_conexion(
                lambda: Venta.registrar(cajero, items, "Efectivo", None, fecha_hora=A_LAS_1030)
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in venta
        assert stock_de(con_lote) == Decimal("25")
        assert guardados(con_lote) == [(Decimal("5"), en(40)), (Decimal("20"), en(80))]

    def test_la_carga_compara_con_el_stock_de_la_base(self, con_lote, cajero):
        """[CP-631]"""
        leido = DescPorExpiracion.objects.get(pk=con_lote.pk)
        assert leido.producto.obtener_inst_hija.cant_stock == Decimal("30")
        _, items = Venta.armar([("LAT004", Decimal("5"))], fecha=HOY)
        Venta.registrar(cajero, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        with pytest.raises(ValidationError) as error:
            leido.asociar_lotes([(Decimal("30"), en(70))], fecha=HOY)

        assert set(error.value.message_dict) == {NON_FIELD_ERRORS}
        assert re.search(r"\b25\b", " ".join(error.value.messages))
        assert guardados(con_lote) == [(Decimal("25"), en(60))]


# ############################################################################
# 27. CARGA DE LOTES POR FECHA — CU-91, CO-106, D-160, D-410 a D-412
# ############################################################################


def por_fecha(descuento):
    """Los lotes guardados del descuento, como {fecha: (identificador, cantidad)}."""
    return {lote.fecha_expiracion: (lote.pk, lote.cant_unidades) for lote in descuento.lotes.all()}


def con_lotes(descuento, lotes):
    """Guarda los lotes directamente en la base, como pares (cantidad, fecha)."""
    for cantidad, fecha in lotes:
        Lote.objects.create(
            descuento=descuento, cant_unidades=Decimal(cantidad), fecha_expiracion=fecha
        )
    return por_fecha(descuento)


class TestCargaDeLotesPorFecha:
    def test_conserva_los_lotes_que_no_cambian(self, desc_expiracion):
        """[CP-805]"""
        antes = con_lotes(desc_expiracion, [("10", en(20)), ("10", en(40)), ("10", en(60))])

        devueltos = desc_expiracion.asociar_lotes(
            [(Decimal("10"), en(20)), (Decimal("15"), en(40)), (Decimal("5"), en(80))], fecha=HOY
        )

        despues = por_fecha(desc_expiracion)
        # Devuelve los lotes como quedaron en la base.
        assert {
            lote.fecha_expiracion: (lote.pk, lote.cant_unidades) for lote in devueltos
        } == despues
        assert sorted(despues) == [en(20), en(40), en(80)]
        assert despues[en(20)] == antes[en(20)]  # el mismo lote A, con sus 10
        assert despues[en(40)] == (antes[en(40)][0], Decimal("15"))  # el mismo lote B
        assert despues[en(80)][1] == Decimal("5")
        assert despues[en(80)][0] not in {pk for pk, _ in antes.values()}  # un lote nuevo
        assert not Lote.objects.filter(pk=antes[en(60)][0]).exists()  # C se eliminó
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == "Inactivo"

    @pytest.mark.parametrize("dias", [40, 60], ids=["fecha_nueva", "fecha_guardada"])
    def test_dos_lotes_con_la_misma_fecha(self, desc_expiracion, dias):
        """[CP-806]"""
        antes = con_lotes(desc_expiracion, [("30", en(60))])

        with pytest.raises(ValidationError) as error:
            desc_expiracion.asociar_lotes(
                [(Decimal("20"), en(dias)), (Decimal("10"), en(dias))], fecha=HOY
            )

        assert set(error.value.message_dict) == {NON_FIELD_ERRORS}
        assert error.value.messages == ["Hay dos lotes con la misma fecha de vencimiento."]
        assert por_fecha(desc_expiracion) == antes

    def test_la_base_no_admite_dos_lotes_con_la_misma_fecha(self, desc_expiracion, datos_paquete):
        """[CP-807]"""
        antes = con_lotes(desc_expiracion, [("30", en(60))])
        esmalte = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Esmalte sintetico 1 L",
                cod_producto="LAT005",
                es_expirable=True,
                cant_stock=Decimal("10"),
            )
        )
        otro = DescPorExpiracion.crear("Vencimiento esmalte", 20, 5, esmalte)

        with pytest.raises(IntegrityError), transaction.atomic():
            Lote.objects.create(
                descuento=desc_expiracion, cant_unidades=Decimal("5"), fecha_expiracion=en(60)
            )
        assert por_fecha(desc_expiracion) == antes

        Lote.objects.create(descuento=otro, cant_unidades=Decimal("10"), fecha_expiracion=en(60))
        assert otro.lotes.count() == 1

    @pytest.mark.parametrize("dias_b", [40, 50], ids=["sin_cambios", "con_cambios"])
    def test_un_lote_vencido_que_no_cambia_rechaza_la_carga(self, desc_expiracion, dias_b):
        """[CP-808]"""
        ayer = HOY - timedelta(days=1)
        antes = con_lotes(desc_expiracion, [("10", ayer), ("20", en(40))])

        errores = campos_con_error(
            desc_expiracion.asociar_lotes,
            [(Decimal("10"), ayer), (Decimal("20"), en(dias_b))],
            fecha=HOY,
        )

        assert "fecha_expiracion" in errores
        assert por_fecha(desc_expiracion) == antes

    @pytest.mark.parametrize(
        "lotes, campo",
        [
            (
                [(Decimal("15"), en(20)), (Decimal("20"), en(40)), (Decimal("5"), en(80))],
                NON_FIELD_ERRORS,
            ),
            ([(Decimal("10"), en(20)), (Decimal("0"), en(80))], "cant_unidades"),
        ],
        ids=["sobran_unidades", "cantidad_invalida"],
    )
    def test_una_carga_rechazada_no_aplica_ningun_cambio(self, desc_expiracion, lotes, campo):
        """[CP-809]"""
        antes = con_lotes(desc_expiracion, [("10", en(20)), ("20", en(40))])

        with pytest.raises(ValidationError) as error:
            desc_expiracion.asociar_lotes(lotes, fecha=HOY)

        assert campo in error.value.message_dict
        if campo == NON_FIELD_ERRORS:
            assert re.search(r"\b30\b", " ".join(error.value.messages))
        assert por_fecha(desc_expiracion) == antes
        assert not desc_expiracion.lotes.filter(fecha_expiracion=en(80)).exists()
