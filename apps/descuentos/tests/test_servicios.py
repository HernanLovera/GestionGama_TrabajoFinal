"""
Pruebas de los puntos de contacto de descuentos con inventario — Gestión Gama.

Pruebas unitarias de las funciones de `apps/descuentos/servicios.py` que usa
inventario y que solo necesitan el modelo de descuentos (paso 2 del plan del
módulo): DEP-04, DEP-10 y DEP-11 (D-717). Y DEP-07a, que da la ventana del alta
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

from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.descuentos.servicios import (
    actualizar_descuento_expiracion,
    descuentos_del_producto,
    quitar_de_descuentos,
    repartir_en_descuentos,
    solicitar_descuento_expiracion,
)
from apps.inventario.models import Lote, ProductoEmpaquetado
from apps.usuarios.tests.ayudantes import crear_usuario, rol_sin_permiso
from apps.roles.models import Rol

from .conftest import HOY
from .test_models import en


def lotes(descuento):
    """Los lotes del descuento como pares (cantidad, días hasta el vencimiento)."""
    return [
        (lote.cant_unidades, (lote.fecha_expiracion - HOY).days)
        for lote in descuento.producto.lotes.order_by("fecha_expiracion")
    ]


@pytest.fixture
def con_lotes(desc_expiracion):
    """El descuento de LAT004 (stock 30) con lotes de 10 (vence en 20 días) y 20 (en 60)."""
    desc_expiracion.producto.cargar_lotes(
        [(Decimal("10"), en(20)), (Decimal("20"), en(60))], fecha=HOY
    )
    return desc_expiracion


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
        assert con_lotes.producto.lotes.count() == 2  # los lotes son del producto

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
    desc_expiracion.producto.cargar_lotes(
        [(Decimal("6"), en(3)), (Decimal("24"), en(40))], fecha=HOY
    )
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
        desc_expiracion.producto.cargar_lotes(
            [(Decimal("6"), en(3)), (Decimal("24"), en(7))], fecha=HOY
        )

        assert partes(repartir_en_descuentos(desc_expiracion.producto, Decimal("10"), HOY)) == [
            ("Vencimiento latex", 10)
        ]

    def test_limites_de_la_anticipacion_y_lotes_vencidos(self, desc_expiracion):
        """[CP-600]"""
        # Lotes cargados dos días antes: el de 2 unidades venció ayer y sigue sin eliminar.
        desc_expiracion.producto.cargar_lotes(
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
        desc_expiracion.producto.cargar_lotes([(Decimal("30"), en(40))], fecha=HOY)

        assert partes(repartir_en_descuentos(desc_expiracion.producto, Decimal("10"), HOY)) == [
            (None, 10)
        ]

    def test_fraccionado_por_peso(self, fraccionado_por_peso):
        """[CP-604]"""
        descuento = DescPorExpiracion.crear("Vencimiento cemento", 15, 10, fraccionado_por_peso)
        descuento.producto.cargar_lotes(
            [(Decimal("2.5"), en(2)), (Decimal("35"), en(73))], fecha=HOY
        )

        assert partes(repartir_en_descuentos(fraccionado_por_peso, Decimal("4.25"), HOY)) == [
            ("Vencimiento cemento", Decimal("2.5")),
            (None, Decimal("1.75")),
        ]


# ############################################################################
# 31. EL PUNTO DE CONTACTO CON INVENTARIO (DEP-11) — RNF-05, RNF-06; D-455, D-717
# ############################################################################


class TestActualizarDescuentoExpiracion:
    def test_actualiza_el_descuento_del_producto(
        self, desc_expiracion, paquete_expirable, datos_paquete
    ):
        """[CP-1323]"""
        paquete_expirable.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)
        desc_expiracion.refresh_from_db()
        assert desc_expiracion.estado_desc == "Inactivo"
        tornillos = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Pegamento 1 L",
                cod_producto="TOR002",
                es_expirable=True,
                cant_stock=Decimal("10"),
            )
        )
        tornillos.cargar_lotes([(Decimal("10"), en(60))], fecha=HOY)

        def guardar(lotes):
            """Guarda los lotes de LAT004 sin las operaciones del producto."""
            Lote.objects.filter(producto_id=paquete_expirable.pk).delete()
            for cantidad, dias in lotes:
                Lote.objects.create(
                    producto=paquete_expirable,
                    cant_unidades=Decimal(cantidad),
                    fecha_expiracion=en(dias),
                )

        def estado():
            return DescPorExpiracion.objects.get(pk=desc_expiracion.pk).estado_desc

        with patch("apps.clientes.servicios.notificar_promocion") as notificar:
            # Paso 1: entra un lote en la anticipación.
            guardar([("10", 5), ("20", 60)])
            actualizar_descuento_expiracion(paquete_expirable, {en(60): Decimal("30")}, HOY)
            assert estado() == "Activo"
            assert notificar.call_count == 1

            # Paso 2: con los lotes actuales como los de antes, no se pide.
            actualizar_descuento_expiracion(
                paquete_expirable, {en(5): Decimal("10"), en(60): Decimal("20")}, HOY
            )
            assert estado() == "Activo"
            assert notificar.call_count == 1

            # Paso 3: sin los lotes de antes, solo el estado.
            guardar([("30", 60)])
            actualizar_descuento_expiracion(paquete_expirable, None, HOY)
            assert estado() == "Inactivo"
            assert notificar.call_count == 1

            # Paso 4: un producto sin descuento.
            actualizar_descuento_expiracion(tornillos, None, HOY)
            assert notificar.call_count == 1

            # Paso 5: un descuento dado de baja no cambia.
            desc_expiracion.dar_baja()
            guardar([("10", 5), ("20", 60)])
            actualizar_descuento_expiracion(paquete_expirable, {en(60): Decimal("30")}, HOY)
            assert estado() == "Inactivo"
            assert notificar.call_count == 1
