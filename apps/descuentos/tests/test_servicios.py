"""
Pruebas de los puntos de contacto de descuentos con inventario — Gestión Gama.

Pruebas unitarias de las funciones de `apps/descuentos/servicios.py` que usa
inventario y que solo necesitan el modelo de descuentos (paso 2 del plan del
módulo): DEP-04, DEP-07c, DEP-07d y DEP-10. Y DEP-07a, que da la ventana del alta
automática del descuento por expiración (paso 9, D-216, D-220), y DEP-07b, que da
la ventana de la carga automática de los lotes (paso 11c, D-234, D-251). Y el
reparto de las unidades de un producto entre sus descuentos, que usa la venta
(paso 2 del plan de ventas, D-303, D-333).

Fuentes: los contratos de los puntos de contacto
(docs/Inventario/pruebas/Dependencias_externas_inventario.md), CU-03, CU-06,
CU-25, CU-91, CU-93, RNF-05, RNF-07 y las decisiones del autor D-71, D-72, D-77,
D-169 a D-178, D-241, D-251, D-256, D-260, D-303 y D-333.
"""

from datetime import date
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.contrib.sessions.middleware import SessionMiddleware
from django.urls import reverse
from freezegun import freeze_time

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo, Lote
from apps.descuentos.servicios import (
    descontar_lotes_por_fraccionamiento,
    descontar_unidades_de_lotes,
    descuentos_del_producto,
    devolver_unidades_a_lotes,
    quitar_de_descuentos,
    repartir_en_descuentos,
    solicitar_carga_de_lotes,
    solicitar_descuento_expiracion,
)
from apps.inventario.models import ProductoEmpaquetado, ProductoFraccionado
from apps.ventas.models import OrdenPago
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

from .conftest import HOY
from .test_models import en


def lotes(descuento):
    """Los lotes del descuento como pares (cantidad, días hasta el vencimiento)."""
    return [
        (lote.cant_unidades, (lote.fecha_expiracion - HOY).days)
        for lote in descuento.lotes.order_by("fecha_expiracion")
    ]


@pytest.fixture
def con_lotes(desc_expiracion):
    """El descuento de LAT004 (stock 30) con lotes de 10 (vence en 20 días) y 20 (en 60)."""
    desc_expiracion.asociar_lotes([(Decimal("10"), en(20)), (Decimal("20"), en(60))], fecha=HOY)
    return desc_expiracion


@pytest.fixture
def cemento_con_descuentos(fraccionado_por_peso):
    """
    CEM001 (12 bolsas de 25 kg) con descuento por expiración y lotes de 4 bolsas (vencen
    en 20 días) y 8 (en 60); su fraccionado CEM001F con su propio descuento por expiración.
    """
    paquete = fraccionado_por_peso.producto_origen
    desc_paquete = DescPorExpiracion.crear("Vto cemento", 30, 5, paquete)
    desc_paquete.asociar_lotes([(Decimal("4"), en(20)), (Decimal("8"), en(60))], fecha=HOY)
    desc_fraccionado = DescPorExpiracion.crear("Vto cemento suelto", 40, 5, fraccionado_por_peso)
    return paquete, desc_paquete, desc_fraccionado


# ############################################################################
# 15. QUITAR DE DESCUENTOS (DEP-04) — CU-03, CU-06, CU-93, D-169, D-171, D-175
# ############################################################################


class TestQuitarDeDescuentos:
    @pytest.mark.parametrize("producto_ya_dado_de_baja", [False, True])
    def test_da_de_baja_su_descuento_por_expiracion(
        self, con_lotes, paquete_expirable, producto_ya_dado_de_baja
    ):
        """[CP-338]"""
        if producto_ya_dado_de_baja:  # como lo llama inventario al dar de baja el producto
            ProductoEmpaquetado.objects.filter(pk=paquete_expirable.pk).update(baja=True)
            paquete_expirable.refresh_from_db()

        quitar_de_descuentos(paquete_expirable)

        con_lotes.refresh_from_db()
        assert con_lotes.baja is True
        assert con_lotes.lotes.count() == 2  # se conserva la trazabilidad

    def test_conserva_los_descuentos_por_plazo(self, desc_plazo, paquete):
        """[CP-339]"""
        quitar_de_descuentos(paquete)

        desc_plazo.refresh_from_db()
        assert desc_plazo.baja is False
        assert desc_plazo.estado_desc == "Activo"
        assert {p.pk for p in desc_plazo.productos.all()} == {paquete.pk}

    @pytest.mark.parametrize("caso", ["sin_descuentos", "expiracion_ya_dado_de_baja"])
    def test_sin_nada_que_dar_de_baja(self, request, paquete_expirable, caso):
        """[CP-340]"""
        if caso == "expiracion_ya_dado_de_baja":
            request.getfixturevalue("desc_expiracion").dar_baja()

        quitar_de_descuentos(paquete_expirable)  # no informa ningún error

        assert not DescPorExpiracion.objects.filter(baja=False).exists()


# ############################################################################
# 16. DESCONTAR UNIDADES DE LOS LOTES (DEP-07d) — RNF-05, D-77, D-172, D-175
# ############################################################################


class TestDescontarUnidadesDeLotes:
    def test_descuenta_desde_el_que_vence_primero(self, con_lotes, paquete_expirable):
        """[CP-341]"""
        descontar_unidades_de_lotes(paquete_expirable, Decimal("15"))

        assert lotes(con_lotes) == [(Decimal("15"), 60)]

    @pytest.mark.parametrize("caso", ["sin_descuento", "dado_de_baja"])
    def test_sin_descuento_vigente_no_hace_nada(self, request, paquete_expirable, caso):
        """[CP-342]"""
        if caso == "dado_de_baja":
            descuento = request.getfixturevalue("con_lotes")
            descuento.dar_baja()

        descontar_unidades_de_lotes(paquete_expirable, Decimal("15"))  # no informa ningún error

        if caso == "dado_de_baja":
            assert lotes(descuento) == [(Decimal("10"), 20), (Decimal("20"), 60)]

    def test_mas_de_lo_cargado_descuenta_lo_cargado(self, desc_expiracion, paquete_expirable):
        """[CP-343]"""
        desc_expiracion.lotes.create(cant_unidades=Decimal("10"), fecha_expiracion=en(20))

        descontar_unidades_de_lotes(paquete_expirable, Decimal("15"))  # no informa ningún error

        assert lotes(desc_expiracion) == []


# ############################################################################
# 17. LOTES AL FRACCIONAR (DEP-07c) — CU-25, CU-91 alternativa 1, D-71 a D-74,
#     D-173, D-175
# ############################################################################


class TestDescontarLotesPorFraccionamiento:
    def test_paquete_y_fraccionado_con_descuento(self, cemento_con_descuentos):
        """[CP-344]"""
        paquete, desc_paquete, _ = cemento_con_descuentos

        propuesta = descontar_lotes_por_fraccionamiento(paquete, 5)

        assert lotes(desc_paquete) == [(Decimal("7"), 60)]  # 4 + 1 de 8
        assert propuesta == [(en(20), Decimal("100")), (en(60), Decimal("25"))]

    def test_solo_el_paquete_con_descuento(self, cemento_con_descuentos):
        """[CP-345]"""
        paquete, desc_paquete, desc_fraccionado = cemento_con_descuentos
        desc_fraccionado.dar_baja()

        propuesta = descontar_lotes_por_fraccionamiento(paquete, 5)

        assert lotes(desc_paquete) == [(Decimal("7"), 60)]
        assert propuesta is None

    def test_solo_el_fraccionado_con_descuento(self, cemento_con_descuentos):
        """[CP-346]"""
        paquete, desc_paquete, _ = cemento_con_descuentos
        desc_paquete.dar_baja()

        propuesta = descontar_lotes_por_fraccionamiento(paquete, 5)

        assert propuesta == []  # carga manual
        assert lotes(desc_paquete) == [(Decimal("4"), 20), (Decimal("8"), 60)]

    def test_ninguno_con_descuento(self, paquete_expirable_por_peso):
        """[CP-347]"""
        assert descontar_lotes_por_fraccionamiento(paquete_expirable_por_peso, 5) is None

    def test_paquete_con_menos_lotes_cargados(self, cemento_con_descuentos):
        """[CP-348]"""
        paquete, desc_paquete, _ = cemento_con_descuentos
        desc_paquete.lotes.filter(fecha_expiracion=en(60)).delete()  # quedan 4 bolsas cargadas

        propuesta = descontar_lotes_por_fraccionamiento(paquete, 5)

        assert lotes(desc_paquete) == []
        assert propuesta == [(en(20), Decimal("100"))]

    def test_la_propuesta_tiene_dos_decimales_como_mucho(self, cemento_con_descuentos):
        """[CP-493]"""
        _, desc_paquete, desc_fraccionado = cemento_con_descuentos
        # El paquete como lo usa la pantalla, leído de la base: su contenido y sus
        # lotes tienen dos decimales (25.00, 4.00). El lote de 4 bolsas se toma
        # entero, así que su cantidad sale de la base.
        paquete = ProductoEmpaquetado.objects.get(pk=desc_paquete.producto_id)

        propuesta = descontar_lotes_por_fraccionamiento(paquete, 5)

        assert propuesta == [(en(20), Decimal("100")), (en(60), Decimal("25"))]
        for _, cantidad in propuesta:
            assert -cantidad.as_tuple().exponent <= 2  # como mucho dos decimales
        # Se puede guardar tal cual en el fraccionado (que recibió los 125 kg).
        ProductoFraccionado.objects.filter(pk=desc_fraccionado.producto_id).update(
            cant_stock=Decimal("125")
        )
        desc_fraccionado.asociar_lotes(
            [(cantidad, vence) for vence, cantidad in propuesta], fecha=HOY
        )
        assert lotes(desc_fraccionado) == [(Decimal("100"), 20), (Decimal("25"), 60)]


# ############################################################################
# 18. DESCUENTOS DEL PRODUCTO (DEP-10) — CU-03 paso 2, D-141, D-174, D-175
# ############################################################################


class TestDescuentosDelProducto:
    @pytest.mark.parametrize(
        "expiracion_dado_de_baja, esperado",
        [
            (False, ["Invierno", "Verano", "Vencimiento latex"]),
            (True, ["Invierno", "Verano"]),
        ],
    )
    def test_nombres_de_sus_descuentos(
        self, paquete_expirable, desc_expiracion, expiracion_dado_de_baja, esperado
    ):
        """[CP-349]"""
        DescPorPlazo.crear([paquete_expirable], "Verano", 20, 1, 1, 31, 3)
        DescPorPlazo.crear([paquete_expirable], "Invierno", 10, 1, 6, 31, 8).desactivar()
        DescPorPlazo.crear([paquete_expirable], "Liquidación", 30, 1, 1, 31, 12).dar_baja()
        if expiracion_dado_de_baja:
            desc_expiracion.dar_baja()

        assert descuentos_del_producto(paquete_expirable) == esperado

    def test_sin_descuentos(self, paquete):
        """[CP-350]"""
        assert descuentos_del_producto(paquete) == []


# ############################################################################
# 14. PEDIDO DEL DESCUENTO POR EXPIRACIÓN (DEP-07a) — CU-90, D-216, D-220
# ############################################################################


class TestSolicitarDescuentoExpiracion:
    @pytest.mark.parametrize("rol", ["gerente", "empleado"])
    def test_con_el_permiso_devuelve_la_ventana_del_producto(self, paquete_expirable, rol):
        """[CP-424]"""
        rol_pk = {"gerente": 1, "empleado": 2}[rol]
        usuario = crear_usuario(
            roles=Rol.objects.filter(pk=rol_pk), correo_usuario=f"{rol}@gama.com"
        )

        direccion = solicitar_descuento_expiracion(usuario, paquete_expirable)

        assert direccion == reverse(
            "descuentos:alta_automatica_expiracion", args=[paquete_expirable.pk]
        )

    def test_sin_el_permiso_no_hay_ventana(self, paquete_expirable):
        """[CP-424]"""
        usuario = crear_usuario(
            roles=[rol_sin_permiso("descuentos.alta_descuento_expiracion")],
            correo_usuario="empleado@gama.com",
        )

        direccion = solicitar_descuento_expiracion(usuario, paquete_expirable)

        assert direccion is None


class TestSolicitarCargaDeLotes:
    @pytest.fixture
    def pedido(self, rf, db):
        """El pedido de la pantalla que provocó el aumento, de un empleado con sesión."""
        pedido = rf.post("/")
        SessionMiddleware(lambda request: None).process_request(pedido)
        pedido.user = crear_usuario(
            roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com"
        )
        return pedido

    def test_con_unidades_por_cargar_devuelve_la_ventana(self, pedido, desc_expiracion):
        """[CP-476]"""
        # LAT004 tiene 30 unidades en stock y su descuento no tiene lotes.
        direccion = solicitar_carga_de_lotes(pedido, desc_expiracion.producto)

        assert direccion == reverse("descuentos:cargar_lotes", args=[desc_expiracion.pk])

    @pytest.mark.parametrize(
        "caso", ["sin_descuento", "dado_de_baja", "sin_permiso", "todo_cargado"]
    )
    def test_cuando_no_corresponde_no_hay_ventana(self, pedido, paquete_expirable, caso):
        """[CP-476]"""
        if caso != "sin_descuento":
            descuento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, paquete_expirable)
        if caso == "dado_de_baja":
            descuento.dar_baja()
        elif caso == "todo_cargado":
            descuento.asociar_lotes([(Decimal("30"), en(60))])

        if caso == "sin_permiso":
            pedido.user.roles.set([rol_sin_permiso("descuentos.cargar_lotes")])

        direccion = solicitar_carga_de_lotes(pedido, paquete_expirable)

        assert direccion is None

    def test_con_una_propuesta_lleva_a_la_ventana_de_la_propuesta(self, pedido, desc_expiracion):
        """[CP-483]"""
        propuesta = [(en(20), Decimal("30"))]

        direccion = solicitar_carga_de_lotes(pedido, desc_expiracion.producto, propuesta)

        assert direccion == reverse("descuentos:propuesta_lotes", args=[desc_expiracion.pk])

    def test_sin_propuesta_lleva_a_la_carga(self, pedido, desc_expiracion):
        """[CP-483]"""
        # El fraccionado tiene descuento, pero no hubo lotes que descontar del paquete.
        direccion = solicitar_carga_de_lotes(pedido, desc_expiracion.producto, [])

        assert direccion == reverse("descuentos:cargar_lotes", args=[desc_expiracion.pk])


# ############################################################################
# 24. REPARTO DE LAS UNIDADES ENTRE LOS DESCUENTOS — RNF-04, RNF-05, D-303, D-333
# ############################################################################


def partes(reparto):
    """Las partes del reparto como pares (nombre del descuento o None, cantidad)."""
    return [
        (descuento.nombre_desc if descuento else None, cantidad) for descuento, cantidad in reparto
    ]


def primavera(producto):
    """Descuento por plazo "Primavera" del 20 %, del 21/09 al 20/12, sobre el producto."""
    return DescPorPlazo.crear([producto], "Primavera", 20, 21, 9, 20, 12)


@pytest.fixture
def latex_con_lotes(desc_expiracion):
    """
    "Vencimiento latex" (25 %, 10 días de anticipación) de LAT004 (stock 30), con el
    lote A de 6 unidades (vence en 3 días) y el B de 24 (en 40).
    """
    desc_expiracion.asociar_lotes([(Decimal("6"), en(3)), (Decimal("24"), en(40))], fecha=HOY)
    return desc_expiracion.producto


class TestRepartirEnDescuentos:
    def test_sin_descuentos_una_parte_sin_descuento(self, paquete):
        """[CP-593]"""
        assert partes(repartir_en_descuentos(paquete, Decimal("5"), HOY)) == [(None, 5)]

    @pytest.mark.parametrize(
        "caso", ["fuera_de_plazo", "desactivado", "dado_de_baja", "producto_dado_de_baja"]
    )
    def test_plazos_que_no_se_aplican(self, paquete, caso):
        """[CP-594]"""
        if caso == "fuera_de_plazo":
            DescPorPlazo.crear([paquete], "Verano", 20, 1, 1, 31, 3)
        else:
            descuento = primavera(paquete)
            if caso == "desactivado":
                descuento.desactivar()
            elif caso == "dado_de_baja":
                descuento.dar_baja()
            else:
                ProductoEmpaquetado.objects.filter(pk=paquete.pk).update(baja=True)
                paquete.refresh_from_db()

        assert partes(repartir_en_descuentos(paquete, Decimal("5"), HOY)) == [(None, 5)]

    def test_un_plazo_vigente_alcanza_a_todas_las_unidades(self, paquete):
        """[CP-595]"""
        primavera(paquete)

        assert partes(repartir_en_descuentos(paquete, Decimal("5"), HOY)) == [("Primavera", 5)]

    def test_entre_dos_plazos_se_aplica_el_de_mayor_porcentaje(self, paquete):
        """[CP-596]"""
        primavera(paquete)
        DescPorPlazo.crear([paquete], "Liquidación", 35, 1, 10, 31, 10)

        assert partes(repartir_en_descuentos(paquete, Decimal("5"), HOY)) == [("Liquidación", 5)]

    @pytest.mark.parametrize("primero", ["Primavera", "Octubre"])
    def test_con_el_mismo_porcentaje_se_aplica_el_creado_primero(self, paquete, primero):
        """[CP-597]"""
        crear = {
            "Primavera": lambda: primavera(paquete),
            "Octubre": lambda: DescPorPlazo.crear([paquete], "Octubre", 20, 1, 10, 31, 10),
        }
        crear[primero]()
        crear["Octubre" if primero == "Primavera" else "Primavera"]()

        assert partes(repartir_en_descuentos(paquete, Decimal("5"), HOY)) == [(primero, 5)]

    def test_la_expiracion_alcanza_solo_a_los_lotes_por_vencer(self, latex_con_lotes):
        """[CP-598]"""
        assert partes(repartir_en_descuentos(latex_con_lotes, Decimal("10"), HOY)) == [
            ("Vencimiento latex", 6),
            (None, 4),
        ]

    def test_el_resto_lleva_el_mejor_plazo(self, latex_con_lotes):
        """[CP-598]"""
        primavera(latex_con_lotes)

        assert partes(repartir_en_descuentos(latex_con_lotes, Decimal("10"), HOY)) == [
            ("Vencimiento latex", 6),
            ("Primavera", 4),
        ]

    def test_menos_unidades_que_las_del_lote_por_vencer(self, latex_con_lotes):
        """[CP-598]"""
        assert partes(repartir_en_descuentos(latex_con_lotes, Decimal("4"), HOY)) == [
            ("Vencimiento latex", 4)
        ]

    def test_todas_en_lotes_por_vencer_una_sola_parte(self, desc_expiracion):
        """[CP-599]"""
        desc_expiracion.asociar_lotes([(Decimal("6"), en(3)), (Decimal("24"), en(7))], fecha=HOY)

        assert partes(repartir_en_descuentos(desc_expiracion.producto, Decimal("10"), HOY)) == [
            ("Vencimiento latex", 10)
        ]

    def test_limites_de_la_anticipacion_y_lotes_vencidos(self, desc_expiracion):
        """[CP-600]"""
        # Lotes cargados dos días antes: el de 2 unidades venció ayer y sigue sin eliminar.
        desc_expiracion.asociar_lotes(
            [
                (Decimal("2"), en(-1)),
                (Decimal("3"), en(0)),
                (Decimal("4"), en(10)),
                (Decimal("21"), en(11)),
            ],
            fecha=en(-2),
        )

        assert partes(repartir_en_descuentos(desc_expiracion.producto, Decimal("12"), HOY)) == [
            ("Vencimiento latex", 7),
            (None, 5),
        ]

    def test_un_plazo_mayor_alcanza_a_todas_las_unidades(self, latex_con_lotes):
        """[CP-601]"""
        DescPorPlazo.crear([latex_con_lotes], "Liquidación", 35, 1, 10, 31, 10)

        assert partes(repartir_en_descuentos(latex_con_lotes, Decimal("10"), HOY)) == [
            ("Liquidación", 10)
        ]

    def test_con_el_mismo_porcentaje_predomina_la_expiracion(self, latex_con_lotes):
        """[CP-602]"""
        DescPorPlazo.crear([latex_con_lotes], "Otoño", 25, 1, 10, 31, 10)

        assert partes(repartir_en_descuentos(latex_con_lotes, Decimal("10"), HOY)) == [
            ("Vencimiento latex", 6),
            ("Otoño", 4),
        ]

    def test_expiracion_dada_de_baja_no_se_aplica(self, latex_con_lotes):
        """[CP-603]"""
        DescPorExpiracion.objects.get(producto=latex_con_lotes).dar_baja()

        assert partes(repartir_en_descuentos(latex_con_lotes, Decimal("10"), HOY)) == [(None, 10)]

    def test_expiracion_sin_lotes_por_vencer_no_se_aplica(self, desc_expiracion):
        """[CP-603]"""
        desc_expiracion.asociar_lotes([(Decimal("30"), en(40))], fecha=HOY)

        assert partes(repartir_en_descuentos(desc_expiracion.producto, Decimal("10"), HOY)) == [
            (None, 10)
        ]

    def test_fraccionado_por_peso(self, fraccionado_por_peso):
        """[CP-604]"""
        descuento = DescPorExpiracion.crear("Vencimiento cemento", 15, 10, fraccionado_por_peso)
        descuento.asociar_lotes([(Decimal("2.5"), en(2)), (Decimal("35"), en(73))], fecha=HOY)

        assert partes(repartir_en_descuentos(fraccionado_por_peso, Decimal("4.25"), HOY)) == [
            ("Vencimiento cemento", Decimal("2.5")),
            (None, Decimal("1.75")),
        ]


# ############################################################################
# 26. DEVOLVER UNIDADES A LOS LOTES (paso 8 de ventas) — RNF-05, RNF-07,
#     D-269, D-340, D-371, D-375
# ############################################################################


class TestDevolverUnidadesALotes:
    """El 27/10/2026, con LAT001 (stock 10) y "Liquidación látex" (30 %, 5 días)."""

    @pytest.fixture(autouse=True)
    def reloj(self):
        with freeze_time("2026-10-27 13:30:00"):  # 10:30 en la hora local
            yield

    @pytest.fixture
    def latex(self, datos_paquete):
        return ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Látex interior 4 L",
                cod_producto="LAT001",
                es_expirable=True,
                cant_stock=Decimal("10"),
            )
        )

    @pytest.fixture
    def liquidacion(self, latex):
        """Con solo el lote B de 10, que vence el 06/12/2026: inactivo."""
        descuento = DescPorExpiracion.crear("Liquidación látex", 30, 5, latex)
        descuento.asociar_lotes([(Decimal("10"), date(2026, 12, 6))], fecha=date(2026, 10, 27))
        return descuento

    def test_suma_al_lote_o_lo_vuelve_a_crear(self, latex, liquidacion):
        """[CP-738]"""
        assert liquidacion.estado_desc == "Inactivo"

        devolver_unidades_a_lotes(
            latex, [(date(2026, 10, 30), Decimal("6")), (date(2026, 12, 6), Decimal("4"))]
        )

        assert fechas_y_cantidades(liquidacion) == [
            (date(2026, 10, 30), 6),
            (date(2026, 12, 6), 14),
        ]
        liquidacion.refresh_from_db()
        assert liquidacion.estado_desc == "Activo"

        devolver_unidades_a_lotes(latex, [(date(2026, 10, 20), Decimal("2"))])

        assert fechas_y_cantidades(liquidacion)[0] == (date(2026, 10, 20), 2)
        assert ProductoEmpaquetado.objects.get(pk=latex.pk).cant_stock == 10

    def test_sin_un_descuento_vigente_no_toca_los_lotes(self, latex, liquidacion, datos_paquete):
        """[CP-739]"""
        tornillo = ProductoEmpaquetado.crear(**datos_paquete)
        liquidacion.dar_baja()

        devolver_unidades_a_lotes(latex, [(date(2026, 10, 30), Decimal("6"))])
        devolver_unidades_a_lotes(tornillo, [(date(2026, 10, 30), Decimal("2"))])

        assert fechas_y_cantidades(liquidacion) == [(date(2026, 12, 6), 10)]
        assert Lote.objects.count() == 1
        assert ProductoEmpaquetado.objects.get(pk=latex.pk).cant_stock == 10
        assert ProductoEmpaquetado.objects.get(pk=tornillo.pk).cant_stock == 40


class TestCargaDeLotesConOrdenesVencidas:
    def test_la_carga_vence_primero_las_ordenes(self, datos_paquete):
        """[CP-740]"""
        with (
            patch("apps.inventario.models.iniciar_reposicion_automatica"),
            freeze_time("2026-10-27 13:30:00") as reloj,  # 10:30 en la hora local
        ):
            cajero = crear_usuario(
                roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com"
            )
            latex = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Látex interior 4 L",
                    cod_producto="LAT001",
                    es_expirable=True,
                    cant_stock=Decimal("16"),
                )
            )
            descuento = DescPorExpiracion.crear("Liquidación látex", 30, 5, latex)
            descuento.asociar_lotes(
                [(Decimal("6"), date(2026, 10, 30)), (Decimal("10"), date(2026, 12, 6))]
            )
            orden = OrdenPago.crear(cajero, [("LAT001", Decimal("6"))], "")
            assert ProductoEmpaquetado.objects.get(pk=latex.pk).cant_stock == 10

            reloj.move_to("2026-10-27 13:36:00")
            DescPorExpiracion.objects.get(pk=descuento.pk).asociar_lotes(
                [(Decimal("16"), date(2026, 12, 10))]
            )

        assert OrdenPago.objects.get(pk=orden.pk).estado == "Vencida"
        assert ProductoEmpaquetado.objects.get(pk=latex.pk).cant_stock == 16
        assert fechas_y_cantidades(descuento) == [(date(2026, 12, 10), 16)]


def fechas_y_cantidades(descuento):
    """Los lotes del descuento como pares (fecha de vencimiento, cantidad)."""
    return [
        (lote.fecha_expiracion, lote.cant_unidades)
        for lote in descuento.lotes.order_by("fecha_expiracion")
    ]
