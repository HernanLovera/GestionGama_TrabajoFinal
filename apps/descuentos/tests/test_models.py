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
from freezegun import freeze_time

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo, Descuento
from apps.inventario.models import Producto, ProductoEmpaquetado

from .conftest import HOY

NOTIFICAR_PROMOCION = "apps.clientes.servicios.notificar_promocion"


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
        assert not paquete_expirable.lotes.exists()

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
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(12))], fecha=HOY)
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
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        desc_expiracion.dar_baja()

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.baja is True
        assert desc_expiracion.producto.lotes.count() == 1  # los lotes son del producto

    def test_ya_dado_de_baja(self, desc_expiracion):
        """[CP-311]"""
        desc_expiracion.dar_baja()

        with pytest.raises(ValidationError):
            desc_expiracion.dar_baja()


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
        desc_expiracion.producto.cargar_lotes(
            [(cantidad, en(dias)) for dias in vencimientos], fecha=en(-30)
        )

        desc_expiracion.actualizar_estado(fecha=HOY)

        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == estado


# ############################################################################
# 13. UN LOTE VENCE AL TERMINAR EL DÍA DE SU FECHA — RNF-05, D-165
# ############################################################################


class TestVencimientoDeUnLote:
    def test_un_lote_vence_al_terminar_el_dia_de_su_fecha(self, desc_expiracion, paquete_expirable):
        """[CP-448]"""
        desc_expiracion.producto.cargar_lotes(
            [(Decimal("30"), en(5))], fecha=HOY
        )  # anticipación 10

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
        desc_expiracion.producto.cargar_lotes(
            [(Decimal("30"), en(5))], fecha=HOY
        )  # vence en 5 días
        desc_expiracion.dar_baja()

        assert Descuento.porcentaje_vigente(paquete_expirable, HOY) == 0

    def test_producto_dado_de_baja(self, desc_plazo, paquete, paquete_expirable, desc_expiracion):
        """[CP-351]"""
        desc_expiracion.producto.cargar_lotes(
            [(Decimal("30"), en(5))], fecha=HOY
        )  # vence en 5 días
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
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(20))], fecha=HOY)

        assert Descuento.porcentaje_vigente(paquete_expirable, HOY) == 0  # faltan 20
        assert Descuento.porcentaje_vigente(paquete_expirable, en(10)) == 25  # faltan 10

    def test_se_aplica_el_mayor(self, paquete_expirable, desc_expiracion):
        """[CP-334]"""
        DescPorPlazo.crear([paquete_expirable], "Plazo 10", 10, 1, 1, 31, 12)
        DescPorPlazo.crear([paquete_expirable], "Plazo 30", 30, 1, 1, 31, 12)
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(5))], fecha=HOY)  # 25 %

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
            # 2240,09 × 0,50 = 1120,045: la mitad sube a 1120,05 (redondeo comercial).
            (Decimal("1000.04"), 50, Decimal("1120.05")),
        ],
    )
    def test_precio_con_descuento(self, datos_paquete, precio_compra, porcentaje, esperado):
        """[CP-336]"""
        producto = ProductoEmpaquetado.crear(**dict(datos_paquete, precio_compra=precio_compra))
        DescPorPlazo.crear([producto], "Plazo", porcentaje, 1, 1, 31, 12)

        assert Descuento.precio_con_descuento(producto, HOY) == esperado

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
# UN DESCUENTO DADO DE BAJA NO CONGELA LOS LOTES — RNF-05, D-167, D-713, D-725
# ############################################################################


def guardados(producto):
    """Los lotes guardados del producto, como (cantidad, fecha)."""
    return [(lote.cant_unidades, lote.fecha_expiracion) for lote in producto.lotes.all()]


class TestDescuentoDadoDeBajaYLotes:
    @pytest.mark.parametrize("operacion", ["aplicar", "precio", "cargar", "vender", "fraccionar"])
    def test_no_se_aplica_y_los_lotes_siguen_funcionando(
        self, desc_expiracion, paquete_expirable, paquete_expirable_por_peso, operacion
    ):
        """[CP-509]"""
        # El producto tiene un lote dentro de la anticipación: sin la baja, se aplicaría.
        if operacion == "fraccionar":
            producto = paquete_expirable_por_peso
            descuento = DescPorExpiracion.crear("Vto cemento", 30, 10, producto)
            producto.cargar_lotes([(Decimal("12"), en(3))], fecha=HOY)
        else:
            producto, descuento = paquete_expirable, desc_expiracion
            producto.cargar_lotes([(Decimal("30"), en(3))], fecha=HOY)
        descuento.dar_baja()
        descuento.refresh_from_db()
        estado = descuento.estado_desc

        if operacion == "aplicar":
            assert not descuento.aplica_en(HOY)
            assert Descuento.porcentaje_vigente(producto, HOY) == 0
        elif operacion == "precio":
            assert Descuento.precio_con_descuento(producto, HOY) == producto.precio_venta
        elif operacion == "cargar":
            producto.cargar_lotes([(Decimal("30"), en(9))], fecha=HOY)
            assert guardados(producto) == [(Decimal("30"), en(9))]
        elif operacion == "vender":
            producto.descontar_lotes(Decimal("5"), fecha=HOY)
            assert guardados(producto) == [(Decimal("25"), en(3))]
        else:
            _, _, propuesta = producto.fraccionar(2)
            assert propuesta == [(en(3), Decimal("50"))]

        descuento.refresh_from_db()
        assert (descuento.baja, descuento.estado_desc) == (True, estado)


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
# LOS DÍAS DE ANTICIPACIÓN HASTA 4.380 — D-701
# ############################################################################


@pytest.mark.django_db
class TestDiasDeAnticipacionHasta4380:
    def test_los_dias_de_anticipacion_hasta_4380(
        self, paquete_expirable, paquete_expirable_por_peso
    ):
        """[CP-1309]"""
        descuento = DescPorExpiracion.crear("Vto", 25, 4380, paquete_expirable)
        assert descuento.dias_anticipacion == 4380

        with pytest.raises(ValidationError) as rechazo:
            descuento.modificar("Vto", 25, 4381)
        assert rechazo.value.message_dict == {
            "dias_anticipacion": ["Los días de anticipación no pueden superar 4.380."]
        }

        with pytest.raises(ValidationError) as rechazo:
            DescPorExpiracion.crear("Otro", 25, 4381, paquete_expirable_por_peso)
        assert rechazo.value.message_dict == {
            "dias_anticipacion": ["Los días de anticipación no pueden superar 4.380."]
        }

        descuento.refresh_from_db()
        assert descuento.dias_anticipacion == 4380
        assert DescPorExpiracion.objects.count() == 1


# ############################################################################
# 31. LOS LOTES DEL PRODUCTO — CU-90, CU-119, RNF-05, RNF-06; D-455, D-725
# ############################################################################


class TestCrearConLotesDelProducto:
    def test_crear_un_descuento_para_un_producto_con_lotes(self, datos_paquete):
        """[CP-1324]"""

        def expirable(codigo, stock):
            return ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre=f"Latex {codigo}",
                    cod_producto=codigo,
                    es_expirable=True,
                    cant_stock=Decimal(stock),
                )
            )

        con_lote_cercano = expirable("LAT004", "30")
        con_lote_lejano = expirable("LAT005", "10")
        sin_lotes = expirable("LAT006", "0")
        con_lote_cercano.cargar_lotes([(Decimal("10"), en(5)), (Decimal("20"), en(60))], fecha=HOY)
        con_lote_lejano.cargar_lotes([(Decimal("10"), en(60))], fecha=HOY)

        with (
            patch(NOTIFICAR_PROMOCION) as notificar,
            freeze_time("2026-10-18 12:00:00"),
        ):
            activo = DescPorExpiracion.crear("Vto 4", 25, 10, con_lote_cercano)
            lejano = DescPorExpiracion.crear("Vto 5", 25, 10, con_lote_lejano)
            vacio = DescPorExpiracion.crear("Vto 6", 25, 10, sin_lotes)

        estados = [
            DescPorExpiracion.objects.get(pk=d.pk).estado_desc for d in (activo, lejano, vacio)
        ]
        assert estados == ["Activo", "Inactivo", "Inactivo"]
        assert [llamada.args[0].pk for llamada in notificar.call_args_list] == [activo.pk]

    def test_un_producto_que_ya_tuvo_un_descuento_dado_de_baja(
        self, desc_expiracion, paquete_expirable
    ):
        """[CP-1324] paso 4"""
        paquete_expirable.cargar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)
        desc_expiracion.dar_baja()

        with (
            patch(NOTIFICAR_PROMOCION) as notificar,
            freeze_time("2026-10-18 12:00:00"),
        ):
            nuevo = DescPorExpiracion.crear("Vencimiento latex nuevo", 15, 5, paquete_expirable)

        nuevo.refresh_from_db()
        assert nuevo.estado_desc == "Activo"  # el lote de 10 vence en 3 días
        assert [llamada.args[0].pk for llamada in notificar.call_args_list] == [nuevo.pk]
        assert Descuento.porcentaje_vigente(paquete_expirable, HOY) == 15
        assert paquete_expirable.unidades_por_cargar() == Decimal("0")


# ############################################################################
# 32. CAJA BLANCA: UN DESCUENTO DADO DE BAJA MIENTRAS TANTO — D-914, D-915
# ############################################################################


class TestDadoDeBajaMientrasTanto:
    @pytest.mark.parametrize("operacion", ["modificar", "activar", "desactivar"])
    def test_un_plazo_dado_de_baja_mientras_tanto(self, desc_plazo, operacion):
        """[CP-1636]"""
        if operacion == "activar":
            DescPorPlazo.objects.filter(pk=desc_plazo.pk).update(estado_desc="Inactivo")
        # La pantalla lo leyó; antes de guardar, otro usuario lo da de baja.
        leido = DescPorPlazo.objects.get(pk=desc_plazo.pk)
        DescPorPlazo.objects.get(pk=desc_plazo.pk).dar_baja()

        with pytest.raises(ValidationError) as excinfo:
            if operacion == "modificar":
                leido.modificar("Verano 2027", 25)
            else:
                getattr(leido, operacion)()

        assert excinfo.value.messages == ["El descuento está dado de baja."]
        guardado = DescPorPlazo.objects.get(pk=desc_plazo.pk)
        assert guardado.baja is True
        assert (guardado.nombre_desc, guardado.porcentaje_desc) == ("Verano", 20)

    def test_un_vencimiento_dado_de_baja_mientras_tanto(self, desc_expiracion):
        """[CP-1637]"""
        leido = DescPorExpiracion.objects.get(pk=desc_expiracion.pk)
        DescPorExpiracion.objects.get(pk=desc_expiracion.pk).dar_baja()

        with pytest.raises(ValidationError) as excinfo:
            leido.modificar("Vencimiento latex 2027", 30, 12)

        assert excinfo.value.messages == ["El descuento está dado de baja."]
        guardado = DescPorExpiracion.objects.get(pk=desc_expiracion.pk)
        assert guardado.baja is True
        datos = (guardado.nombre_desc, guardado.porcentaje_desc, guardado.dias_anticipacion)
        assert datos == ("Vencimiento latex", 25, 10)

    @pytest.mark.parametrize("tipo", ["plazo", "expiracion"])
    def test_la_baja_conserva_lo_que_otro_modifico_mientras_tanto(
        self, desc_plazo, desc_expiracion, tipo
    ):
        """[CP-1638]"""
        modelo, original = (
            (DescPorPlazo, desc_plazo) if tipo == "plazo" else (DescPorExpiracion, desc_expiracion)
        )
        leido = modelo.objects.get(pk=original.pk)
        otro = modelo.objects.get(pk=original.pk)
        if tipo == "plazo":
            otro.modificar("Nuevo nombre", 30)
        else:
            otro.modificar("Nuevo nombre", 30, 12)

        leido.dar_baja()

        guardado = modelo.objects.get(pk=original.pk)
        assert guardado.baja is True
        assert (guardado.nombre_desc, guardado.porcentaje_desc) == ("Nuevo nombre", 30)
