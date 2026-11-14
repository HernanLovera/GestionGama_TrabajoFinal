"""
Pruebas de los lotes del producto — Gestión Gama.

Escritas bajo TDD, únicamente a partir de la documentación del proyecto: CU-25,
CU-90, CU-91 y CU-119 (TF del 13/11/2026), CO-104 a CO-106 y sus DSD, RNF-05,
RNF-07, el modelo relacional (Lote) y las decisiones del autor D-710 a D-724
(docs/Inventario/pruebas/PRUEBAS_inventario_modelos.md, sección 25).

Los lotes son del producto expirable, tenga o no descuento por expiración. Los
casos que venían del documento de descuentos conservan su número (D-723).

Las operaciones que dependen del día reciben la fecha como dato (HOY). Los
errores se verifican por el dato en el que se informan (D-37, D-83).
"""

import re
from datetime import date, datetime, timedelta
from decimal import Decimal
from unittest.mock import patch

import pytest
from django.core.exceptions import NON_FIELD_ERRORS, ValidationError
from django.db import IntegrityError, connection, transaction
from django.db.migrations.executor import MigrationExecutor
from django.utils import timezone
from freezegun import freeze_time

from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Lote,
    Marca,
    Modelo,
    Producto,
    ProductoEmpaquetado,
    Tamano,
)
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.ventas.models import OrdenPago, Venta
from apps.ventas.tests.test_registro import en_otra_conexion

pytestmark = pytest.mark.django_db

HOY = date(2026, 10, 18)
A_LAS_1030 = timezone.make_aware(datetime(2026, 10, 18, 10, 30))

# Puntos de contacto con otros módulos: se reemplazan donde inventario los usa.
AVISO_A_DESCUENTOS = "apps.inventario.models.actualizar_descuento_expiracion"  # DEP-11
REPOSICION = "apps.inventario.models.iniciar_reposicion_automatica"  # DEP-05
NOTIFICAR_PROMOCION = "apps.clientes.servicios.notificar_promocion"


def en(dias):
    """La fecha dentro de `dias` días desde HOY."""
    return HOY + timedelta(days=dias)


def campos_con_error(funcion, *args, **kwargs):
    """Ejecuta la operación, que debe rechazarse, y devuelve los datos con error."""
    with pytest.raises(ValidationError) as error:
        funcion(*args, **kwargs)
    return set(error.value.message_dict)


def lotes_de(producto):
    """Los lotes del producto leídos de la base, como (cantidad, fecha)."""
    return [
        (lote.cant_unidades, lote.fecha_expiracion)
        for lote in Lote.objects.filter(producto_id=producto.pk).order_by("fecha_expiracion")
    ]


def por_fecha(producto):
    """Los lotes del producto, como {fecha: (identificador, cantidad)}."""
    return {
        lote.fecha_expiracion: (lote.pk, lote.cant_unidades)
        for lote in Lote.objects.filter(producto_id=producto.pk)
    }


def guardar_lotes(producto, lotes):
    """Guarda los lotes directamente en la base, como pares (cantidad, fecha)."""
    for cantidad, fecha in lotes:
        Lote.objects.create(
            producto=producto, cant_unidades=Decimal(cantidad), fecha_expiracion=fecha
        )
    return por_fecha(producto)


def stock_de(producto):
    """El stock del producto, leído de la base."""
    return Producto.objects.get(pk=producto.pk).cant_stock


def cambiar_stock(producto, cantidad):
    """Cambia el stock como lo hace un proceso del sistema (una venta, un pedido; D-179)."""
    producto.cant_stock = cantidad
    producto.save()


@pytest.fixture(autouse=True)
def sin_reposicion():
    """La reposición automática (DEP-05) se simula: estas pruebas no la ejercitan (D-43)."""
    with patch(REPOSICION) as simulador:
        yield simulador


@pytest.fixture
def datos_paquete(db):
    """Datos válidos del alta de un empaquetado. Precio de compra 1000 → venta 2240,00."""
    FormulaCalculo.obtener_formula()
    return {
        "nombre": "Caja de tornillos 6x40",
        "cod_producto": "TOR001",
        "marca": Marca.objects.create(nombre="Bahco"),
        "modelo": Modelo.objects.create(nombre="B640"),
        "categoria": Categoria.objects.create(nombre="Fijaciones"),
        "tamano": Tamano.objects.create(nombre="6x40 mm"),
        "tipo_medicion": "Unidades",
        "precio_compra": Decimal("1000.00"),
        "es_fraccionable": False,
        "es_expirable": False,
        "cant_paquete": Decimal("100"),
        "cant_reposicion": 20,
        "cant_stock": Decimal("40"),
        "umbral_minimo": 10,
    }


@pytest.fixture
def paquete(datos_paquete):
    """Empaquetado no expirable TOR001, stock 40."""
    return ProductoEmpaquetado.crear(**datos_paquete)


@pytest.fixture
def latex(datos_paquete):
    """Empaquetado expirable LAT004 "Latex interior 4 L" (por unidades), stock 30."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("30"),
        )
    )


@pytest.fixture
def cemento(datos_paquete):
    """
    CEM001, bolsa de cemento de 25 kg expirable y fraccionable, 12 bolsas; su
    fraccionado CEM001F se mide por peso y empieza sin stock.
    """
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Bolsa de cemento 25 kg",
            cod_producto="CEM001",
            tipo_medicion="Peso",
            cant_paquete=Decimal("25"),
            es_expirable=True,
            es_fraccionable=True,
            cod_fraccionable="CEM001F",
            cant_stock=Decimal("12"),
            umbral_minimo=5,
        )
    )


@pytest.fixture
def cemento_suelto(cemento):
    """El fraccionado expirable CEM001F (por peso), con 37,5 kg en stock."""
    fraccionado = cemento.producto_fraccionado
    type(fraccionado).objects.filter(pk=fraccionado.pk).update(cant_stock=Decimal("37.5"))
    fraccionado.refresh_from_db()
    return fraccionado


@pytest.fixture
def vencimiento_latex(latex):
    """Descuento por expiración "Vencimiento latex" de LAT004: 25 %, 10 días de anticipación."""
    return DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)


# ############################################################################
# ESTRUCTURA DEL LOTE — MR Lote, D-710
# ############################################################################


class TestEstructuraDelLote:
    def test_atributos_de_lote(self, latex):
        """[CP-1314]"""
        producto = Lote._meta.get_field("producto")
        assert producto.related_model is Producto
        assert producto.null is False
        assert producto.remote_field.related_name == "lotes"
        cantidad = Lote._meta.get_field("cant_unidades")
        assert (cantidad.max_digits, cantidad.decimal_places) == (8, 2)
        assert Lote._meta.get_field("fecha_expiracion").get_internal_type() == "DateField"
        assert not any(
            campo.is_relation and campo.related_model is not Producto
            for campo in Lote._meta.get_fields()
        )

        # Se ordenan por vencimiento.
        guardar_lotes(latex, [("20", en(60)), ("10", en(20))])
        assert [lote.fecha_expiracion for lote in latex.lotes.all()] == [en(20), en(60)]

        # Borrar físicamente el producto borra sus lotes.
        Producto.objects.filter(pk=latex.pk).delete()
        assert not Lote.objects.exists()


# ############################################################################
# CARGA DE LOTES — CU-91, CO-104 a CO-106, RNF-05, RNF-07; D-156 a D-160, D-711
# ############################################################################


class TestCargaDeLotes:
    def test_unidades_por_cargar(self, latex):
        """[CP-312]"""
        assert latex.unidades_por_cargar() == Decimal("30")

        latex.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        assert latex.unidades_por_cargar() == Decimal("0")

    def test_carga_valida(self, latex, vencimiento_latex):
        """[CP-313]"""
        assert vencimiento_latex.estado_desc == "Inactivo"

        devueltos = latex.cargar_lotes([(Decimal("10"), en(5)), (Decimal("20"), en(60))], fecha=HOY)

        assert lotes_de(latex) == [(Decimal("10"), en(5)), (Decimal("20"), en(60))]
        assert len(devueltos) == 2
        vencimiento_latex.refresh_from_db()
        assert vencimiento_latex.estado_desc == "Activo"  # un lote vence en 5 días

    def test_la_carga_deja_solo_los_lotes_de_la_lista(self, latex):
        """[CP-314]"""
        latex.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        latex.cargar_lotes([(Decimal("15"), en(40)), (Decimal("15"), en(80))], fecha=HOY)

        assert [fecha for _, fecha in lotes_de(latex)] == [en(40), en(80)]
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
    def test_lote_invalido(self, latex, lotes, campo):
        """[CP-315]"""
        assert campo in campos_con_error(latex.cargar_lotes, lotes, fecha=HOY)
        assert not Lote.objects.exists()

    def test_fecha_minima_hoy(self, latex):
        """[CP-316]"""
        latex.cargar_lotes([(Decimal("30"), HOY)], fecha=HOY)

        assert lotes_de(latex) == [(Decimal("30"), HOY)]

    @pytest.mark.parametrize(
        "lotes",
        [
            [(Decimal("20"), en(60))],  # faltan 10
            [(Decimal("20"), en(60)), (Decimal("15"), en(90))],  # sobran 5
            [],
        ],
    )
    def test_el_total_debe_ser_el_stock(self, latex, lotes):
        """[CP-317]"""
        assert NON_FIELD_ERRORS in campos_con_error(latex.cargar_lotes, lotes, fecha=HOY)
        assert not Lote.objects.exists()

    def test_si_falla_quedan_los_lotes_anteriores(self, latex):
        """[CP-318]"""
        latex.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        with pytest.raises(ValidationError):
            latex.cargar_lotes([(Decimal("10"), en(40))], fecha=HOY)

        assert lotes_de(latex) == [(Decimal("30"), en(60))]

    def test_fraccionado_por_peso_admite_decimales(self, cemento_suelto):
        """[CP-319]"""
        cemento_suelto.cargar_lotes(
            [(Decimal("12.25"), en(30)), (Decimal("25.25"), en(60))], fecha=HOY
        )
        assert len(lotes_de(cemento_suelto)) == 2

        errores = campos_con_error(
            cemento_suelto.cargar_lotes,
            [(Decimal("12.255"), en(30)), (Decimal("25.245"), en(60))],
            fecha=HOY,
        )
        assert "cant_unidades" in errores  # más de dos decimales

    def test_empaquetado_por_peso_se_carga_en_paquetes_enteros(self, cemento):
        """[CP-320]"""
        errores = campos_con_error(
            cemento.cargar_lotes, [(Decimal("5.5"), en(30)), (Decimal("6.5"), en(60))], fecha=HOY
        )
        assert "cant_unidades" in errores

    def test_un_producto_dado_de_baja_o_no_expirable_no_carga_lotes(self, latex, paquete):
        """[CP-321]"""
        ProductoEmpaquetado.objects.filter(pk=latex.pk).update(baja=True)
        latex.refresh_from_db()

        with pytest.raises(ValidationError) as error:
            latex.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)
        assert error.value.message_dict == {NON_FIELD_ERRORS: ["El producto está dado de baja."]}

        with pytest.raises(ValidationError) as error:
            paquete.cargar_lotes([(Decimal("40"), en(60))], fecha=HOY)
        assert error.value.message_dict == {NON_FIELD_ERRORS: ["El producto no es expirable."]}

        assert not Lote.objects.exists()


# ############################################################################
# DESCONTAR UNIDADES DE LOS LOTES — RNF-05, DSD CO-29; D-71, D-77, D-161, D-714
# ############################################################################


class TestDescontarLotes:
    @pytest.fixture
    def con_lotes(self, latex):
        """LAT004 con lotes de 10 (vence en 20 días) y de 20 unidades (vence en 60)."""
        latex.cargar_lotes([(Decimal("20"), en(60)), (Decimal("10"), en(20))], fecha=HOY)
        return latex

    def test_descuenta_desde_el_que_vence_primero(self, con_lotes):
        """[CP-323]"""
        descontados = con_lotes.descontar_lotes(Decimal("15"), fecha=HOY)

        assert descontados == [(en(20), Decimal("10")), (en(60), Decimal("5"))]
        assert lotes_de(con_lotes) == [(Decimal("15"), en(60))]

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

        assert lotes_de(con_lotes) == [(c, en(d)) for c, d in quedan]

    def test_mas_de_lo_cargado_descuenta_lo_cargado(self, con_lotes):
        """[CP-325]"""
        descontados = con_lotes.descontar_lotes(Decimal("31"), fecha=HOY)

        assert descontados == [(en(20), Decimal("10")), (en(60), Decimal("20"))]
        assert lotes_de(con_lotes) == []

    def test_el_estado_del_descuento_se_actualiza(self, latex, vencimiento_latex):
        """[CP-326]"""
        latex.cargar_lotes([(Decimal("10"), en(5)), (Decimal("20"), en(60))], fecha=HOY)
        vencimiento_latex.refresh_from_db()
        assert vencimiento_latex.estado_desc == "Activo"

        latex.descontar_lotes(Decimal("10"), fecha=HOY)  # se vende el lote próximo

        vencimiento_latex.refresh_from_db()
        assert vencimiento_latex.estado_desc == "Inactivo"


# ############################################################################
# PROPUESTA DE LOTES DEL FRACCIONADO — CU-91 alternativa 1, DSD CO-29, D-72
# ############################################################################


class TestPropuestaDeLotes:
    def test_un_lote_por_cada_lote_descontado(self, cemento_suelto):
        """[CP-327]"""
        descontados = [(en(20), Decimal("1")), (en(60), Decimal("2"))]  # en paquetes

        propuesta = cemento_suelto.calcular_propuesta_lotes(descontados, Decimal("25"))

        assert propuesta == [(en(20), Decimal("25")), (en(60), Decimal("50"))]
        assert not Lote.objects.exists()  # no se guarda


# ############################################################################
# LOTES VENCIDOS — RNF-05, D-162, D-711
# ############################################################################


class TestLotesVencidos:
    def test_quitar_lotes_vencidos(self, latex, vencimiento_latex):
        """[CP-328]"""
        latex.cargar_lotes(
            [(Decimal("5"), en(3)), (Decimal("10"), en(5)), (Decimal("15"), en(60))], fecha=HOY
        )

        # A los 5 días se elimina el de 3; el de 5 vence ese día y sigue (D-235).
        latex.quitar_lotes_vencidos(fecha=en(5))

        assert lotes_de(latex) == [(Decimal("10"), en(5)), (Decimal("15"), en(60))]
        assert stock_de(latex) == Decimal("25")  # 30 - 5

        # Al día siguiente se elimina también el de 5. Las unidades vencidas no se
        # vuelven a descontar de los otros lotes.
        latex.quitar_lotes_vencidos(fecha=en(6))

        assert lotes_de(latex) == [(Decimal("15"), en(60))]
        assert stock_de(latex) == Decimal("15")  # 25 - 10
        vencimiento_latex.refresh_from_db()
        assert vencimiento_latex.estado_desc == "Inactivo"

    def test_sin_lotes_vencidos_no_cambia_nada(self, latex):
        """[CP-329]"""
        latex.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)

        latex.quitar_lotes_vencidos(fecha=HOY)

        assert lotes_de(latex) == [(Decimal("30"), en(60))]
        assert stock_de(latex) == Decimal("30")


# ############################################################################
# LOTES AL CAMBIAR EL STOCK — RNF-05, RNF-07; D-77, D-172, D-713, D-714, D-716
# ############################################################################


class TestDisminucionDeStock:
    def test_descuenta_de_los_lotes_sin_descuento(self, latex):
        """[CP-341]"""
        latex.cargar_lotes([(Decimal("10"), en(20)), (Decimal("20"), en(60))], fecha=HOY)

        cambiar_stock(latex, Decimal("15"))

        assert lotes_de(latex) == [(Decimal("15"), en(60))]

    def test_con_su_descuento_dado_de_baja_tambien_descuenta(self, latex, vencimiento_latex):
        """[CP-342]"""
        latex.cargar_lotes([(Decimal("10"), en(20)), (Decimal("20"), en(60))], fecha=HOY)
        vencimiento_latex.dar_baja()

        cambiar_stock(latex, Decimal("15"))

        assert lotes_de(latex) == [(Decimal("15"), en(60))]

    def test_una_disminucion_mayor_que_lo_cargado(self, latex):
        """[CP-343]"""
        guardar_lotes(latex, [("10", en(20))])  # quedan 20 por cargar

        cambiar_stock(latex, Decimal("15"))

        assert stock_de(latex) == Decimal("15")
        assert lotes_de(latex) == []


# ############################################################################
# LOTES AL FRACCIONAR — CU-25, CU-91 alternativa 1, CO-29; D-71, D-72, D-716
# ############################################################################


class TestLotesAlFraccionar:
    @pytest.mark.parametrize(
        "descuentos",
        ["ninguno", "los_dos", "dados_de_baja"],
    )
    def test_fraccionar_descuenta_y_propone(self, cemento, descuentos):
        """[CP-344] ninguno; [CP-345] los dos; [CP-346] dados de baja"""
        cemento.cargar_lotes([(Decimal("4"), en(20)), (Decimal("8"), en(60))], fecha=HOY)
        suelto = cemento.producto_fraccionado
        if descuentos != "ninguno":
            for producto in (cemento, suelto):
                descuento = DescPorExpiracion.crear("Vto", 20, 10, producto)
                if descuentos == "dados_de_baja":
                    descuento.dar_baja()

        _, _, propuesta = cemento.fraccionar(5)

        assert stock_de(cemento) == Decimal("7")
        assert lotes_de(cemento) == [(Decimal("7"), en(60))]
        assert stock_de(suelto) == Decimal("125")
        assert lotes_de(suelto) == []
        suelto.refresh_from_db()
        assert suelto.unidades_por_cargar() == Decimal("125")
        assert propuesta == [(en(20), Decimal("100")), (en(60), Decimal("25"))]

    def test_paquete_sin_lotes_cargados(self, cemento):
        """[CP-347]"""
        _, suelto, propuesta = cemento.fraccionar(5)

        assert propuesta == []
        assert propuesta is not None
        assert stock_de(cemento) == Decimal("7")
        assert lotes_de(cemento) == []
        assert stock_de(suelto) == Decimal("125")

    def test_paquete_con_menos_lotes_cargados(self, cemento):
        """[CP-348]"""
        guardar_lotes(cemento, [("4", en(20))])

        _, _, propuesta = cemento.fraccionar(5)

        assert stock_de(cemento) == Decimal("7")
        assert lotes_de(cemento) == []
        assert propuesta == [(en(20), Decimal("100"))]

    def test_la_propuesta_tiene_dos_decimales_como_mucho(self, cemento):
        """[CP-493]"""
        cemento.cargar_lotes([(Decimal("4"), en(20)), (Decimal("8"), en(60))], fecha=HOY)
        leido = ProductoEmpaquetado.objects.get(pk=cemento.pk)  # como la pantalla

        _, suelto, propuesta = leido.fraccionar(5)

        assert propuesta == [(en(20), Decimal("100")), (en(60), Decimal("25"))]
        assert all(-cantidad.as_tuple().exponent <= 2 for _, cantidad in propuesta)
        suelto.refresh_from_db()
        suelto.cargar_lotes([(cantidad, fecha) for fecha, cantidad in propuesta], fecha=HOY)
        assert lotes_de(suelto) == [(Decimal("100"), en(20)), (Decimal("25"), en(60))]


# ############################################################################
# LOTES DE UN PRODUCTO DADO DE BAJA — RNF-05, D-713, D-715
# ############################################################################


class TestLotesDeUnProductoDadoDeBaja:
    @pytest.fixture
    def dado_de_baja(self, latex):
        """LAT004 (stock 30) con lotes de 10 (vence en 3 días) y 20 (en 60), dado de baja."""
        latex.cargar_lotes([(Decimal("10"), en(3)), (Decimal("20"), en(60))], fecha=HOY)
        ProductoEmpaquetado.objects.filter(pk=latex.pk).update(baja=True)
        latex.refresh_from_db()
        return latex

    def test_sus_lotes_vencidos_no_se_eliminan(self, dado_de_baja):
        """[CP-507]"""
        dado_de_baja.quitar_lotes_vencidos(fecha=en(10))  # el lote de 3 días ya venció

        assert lotes_de(dado_de_baja) == [(Decimal("10"), en(3)), (Decimal("20"), en(60))]
        assert stock_de(dado_de_baja) == Decimal("30")

    def test_sus_lotes_no_se_descuentan_ni_se_devuelven(self, dado_de_baja):
        """[CP-508]"""
        assert dado_de_baja.descontar_lotes(Decimal("5"), fecha=HOY) == []
        dado_de_baja.descontar_del_lote(en(60), Decimal("2"))
        dado_de_baja.devolver_a_lotes([(en(60), Decimal("5"))])

        assert lotes_de(dado_de_baja) == [(Decimal("10"), en(3)), (Decimal("20"), en(60))]


# ############################################################################
# EL ADMIN DE LOS LOTES — D-279, D-720
# ############################################################################


class TestAdminDeLosLotes:
    def test_los_lotes_solo_se_consultan(self, latex):
        """[CP-529]"""
        from django.contrib import admin
        from django.test import RequestFactory

        latex.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)
        pedido = RequestFactory().get("/admin/")
        pedido.user = crear_usuario(
            roles=Rol.objects.filter(pk=1),
            correo_usuario="gerente@gama.com",
            is_staff=True,
            is_superuser=True,
        )
        lote_admin = admin.site._registry[Lote]
        lote = Lote.objects.get()

        assert lote_admin.has_view_permission(pedido)
        assert not lote_admin.has_change_permission(pedido, lote)
        assert not lote_admin.has_add_permission(pedido)
        assert not lote_admin.has_delete_permission(pedido, lote)
        assert {"producto", "cant_unidades", "fecha_expiracion"} <= set(
            lote_admin.get_list_display(pedido)
        )


# ############################################################################
# CARGA DE LOTES CON VENTAS SIMULTÁNEAS — CU-91, CO-106, CU-76; D-160, D-340
# ############################################################################


@pytest.mark.django_db(transaction=True)
class TestCargaDeLotesConVentas:
    @pytest.fixture
    def cajero(self, db):
        return crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")

    @pytest.fixture
    def con_lote(self, latex):
        """LAT004 con stock 30 y un lote de 30 que vence el 17/12/2026."""
        latex.cargar_lotes([(Decimal("30"), en(60))], fecha=HOY)
        return latex

    def test_la_carga_espera_a_la_venta_y_se_rechaza(self, con_lote, cajero):
        """[CP-629]"""
        _, items = Venta.armar([("LAT004", Decimal("5"))], fecha=HOY)

        with transaction.atomic():
            Venta.registrar(cajero, items, "Efectivo", None, fecha_hora=A_LAS_1030)
            hilo, carga = en_otra_conexion(
                lambda: con_lote.cargar_lotes([(Decimal("30"), en(70))], fecha=HOY)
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
        assert lotes_de(con_lote) == [(Decimal("25"), en(60))]

    def test_la_venta_espera_a_la_carga(self, con_lote, cajero):
        """[CP-630]"""
        _, items = Venta.armar([("LAT004", Decimal("5"))], fecha=HOY)

        with transaction.atomic():
            con_lote.cargar_lotes([(Decimal("10"), en(40)), (Decimal("20"), en(80))], fecha=HOY)
            hilo, venta = en_otra_conexion(
                lambda: Venta.registrar(cajero, items, "Efectivo", None, fecha_hora=A_LAS_1030)
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert "error" not in venta
        assert stock_de(con_lote) == Decimal("25")
        assert lotes_de(con_lote) == [(Decimal("5"), en(40)), (Decimal("20"), en(80))]

    def test_la_carga_compara_con_el_stock_de_la_base(self, con_lote, cajero):
        """[CP-631]"""
        leido = ProductoEmpaquetado.objects.get(pk=con_lote.pk)
        assert leido.cant_stock == Decimal("30")
        _, items = Venta.armar([("LAT004", Decimal("5"))], fecha=HOY)
        Venta.registrar(cajero, items, "Efectivo", None, fecha_hora=A_LAS_1030)

        with pytest.raises(ValidationError) as error:
            leido.cargar_lotes([(Decimal("30"), en(70))], fecha=HOY)

        assert set(error.value.message_dict) == {NON_FIELD_ERRORS}
        assert re.search(r"\b25\b", " ".join(error.value.messages))
        assert lotes_de(con_lote) == [(Decimal("25"), en(60))]


# ############################################################################
# DEVOLVER UNIDADES A LOS LOTES — RNF-05, RNF-07; D-375, D-713, D-715, D-717
# ############################################################################


DIA_27 = date(2026, 10, 27)


@pytest.fixture
def latex_27(datos_paquete):
    """LAT001 "Látex interior 4 L" (precio de compra 100 → venta 224,00), stock 10."""
    return ProductoEmpaquetado.crear(
        **dict(
            datos_paquete,
            nombre="Látex interior 4 L",
            cod_producto="LAT001",
            precio_compra=Decimal("100.00"),
            es_expirable=True,
            cant_stock=Decimal("10"),
        )
    )


class TestDevolverALosLotes:
    """El 27/10/2026, con LAT001 (stock 10)."""

    @pytest.fixture(autouse=True)
    def reloj(self):
        with freeze_time("2026-10-27 13:30:00"):  # 10:30 en la hora local
            yield

    def test_devolver_unidades_a_los_lotes(self, latex_27):
        """[CP-738]"""
        liquidacion = DescPorExpiracion.crear("Liquidación látex", 30, 5, latex_27)
        latex_27.cargar_lotes([(Decimal("10"), date(2026, 12, 6))], fecha=DIA_27)
        liquidacion.refresh_from_db()
        assert liquidacion.estado_desc == "Inactivo"

        with patch(NOTIFICAR_PROMOCION) as notificar:
            latex_27.devolver_a_lotes(
                [(date(2026, 10, 30), Decimal("6")), (date(2026, 12, 6), Decimal("4"))]
            )

            assert lotes_de(latex_27) == [
                (Decimal("6"), date(2026, 10, 30)),
                (Decimal("14"), date(2026, 12, 6)),
            ]
            liquidacion.refresh_from_db()
            assert liquidacion.estado_desc == "Activo"
            notificar.assert_not_called()

            latex_27.devolver_a_lotes([(date(2026, 10, 20), Decimal("2"))])

        assert (Decimal("2"), date(2026, 10, 20)) in lotes_de(latex_27)
        assert stock_de(latex_27) == Decimal("10")

    def test_devolver_sin_descuento_en_un_no_expirable_o_en_un_dado_de_baja(
        self, latex_27, paquete, datos_paquete
    ):
        """[CP-739]"""
        liquidacion = DescPorExpiracion.crear("Liquidación látex", 30, 5, latex_27)
        latex_27.cargar_lotes([(Decimal("10"), date(2026, 12, 6))], fecha=DIA_27)
        liquidacion.dar_baja()
        otro = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Látex exterior 4 L",
                cod_producto="LAT002",
                es_expirable=True,
                cant_stock=Decimal("5"),
            )
        )
        otro.cargar_lotes([(Decimal("5"), date(2026, 12, 6))], fecha=DIA_27)
        ProductoEmpaquetado.objects.filter(pk=otro.pk).update(baja=True)
        otro.refresh_from_db()

        latex_27.devolver_a_lotes([(date(2026, 10, 30), Decimal("6"))])
        paquete.devolver_a_lotes([(date(2026, 10, 30), Decimal("2"))])
        otro.devolver_a_lotes([(date(2026, 12, 6), Decimal("2"))])

        assert lotes_de(latex_27) == [
            (Decimal("6"), date(2026, 10, 30)),
            (Decimal("10"), date(2026, 12, 6)),
        ]
        assert lotes_de(paquete) == []
        assert lotes_de(otro) == [(Decimal("5"), date(2026, 12, 6))]
        assert (stock_de(latex_27), stock_de(paquete), stock_de(otro)) == (
            Decimal("10"),
            Decimal("40"),
            Decimal("5"),
        )


class TestCargaDeLotesConOrdenesVencidas:
    def test_la_carga_vence_primero_las_ordenes(self, datos_paquete):
        """[CP-740]"""
        with freeze_time("2026-10-27 13:30:00") as reloj:  # 10:30 en la hora local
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
            latex.cargar_lotes(
                [(Decimal("6"), date(2026, 10, 30)), (Decimal("10"), date(2026, 12, 6))]
            )
            orden = OrdenPago.crear(cajero, [("LAT001", Decimal("6"))], "")
            assert stock_de(latex) == Decimal("10")
            assert lotes_de(latex) == [(Decimal("10"), date(2026, 12, 6))]

            reloj.move_to("2026-10-27 13:36:00")
            ProductoEmpaquetado.objects.get(pk=latex.pk).cargar_lotes(
                [(Decimal("16"), date(2026, 12, 10))]
            )

        assert OrdenPago.objects.get(pk=orden.pk).estado == "Vencida"
        assert stock_de(latex) == Decimal("16")
        assert lotes_de(latex) == [(Decimal("16"), date(2026, 12, 10))]


# ############################################################################
# CARGA DE LOTES POR FECHA — CU-91, CO-106; D-160, D-410 a D-412, D-710
# ############################################################################


class TestCargaDeLotesPorFecha:
    def test_conserva_los_lotes_que_no_cambian(self, latex, vencimiento_latex):
        """[CP-805]"""
        antes = guardar_lotes(latex, [("10", en(20)), ("10", en(40)), ("10", en(60))])

        devueltos = latex.cargar_lotes(
            [(Decimal("10"), en(20)), (Decimal("15"), en(40)), (Decimal("5"), en(80))], fecha=HOY
        )

        despues = por_fecha(latex)
        assert {lote.fecha_expiracion: (lote.pk, lote.cant_unidades) for lote in devueltos} == (
            despues
        )
        assert sorted(despues) == [en(20), en(40), en(80)]
        assert despues[en(20)] == antes[en(20)]  # el mismo lote A, con sus 10
        assert despues[en(40)] == (antes[en(40)][0], Decimal("15"))  # el mismo lote B
        assert despues[en(80)][1] == Decimal("5")
        assert despues[en(80)][0] not in {pk for pk, _ in antes.values()}  # un lote nuevo
        assert not Lote.objects.filter(pk=antes[en(60)][0]).exists()  # C se eliminó
        vencimiento_latex.refresh_from_db()
        assert vencimiento_latex.estado_desc == "Inactivo"

    @pytest.mark.parametrize("dias", [40, 60], ids=["fecha_nueva", "fecha_guardada"])
    def test_dos_lotes_con_la_misma_fecha(self, latex, dias):
        """[CP-806]"""
        antes = guardar_lotes(latex, [("30", en(60))])

        with pytest.raises(ValidationError) as error:
            latex.cargar_lotes([(Decimal("20"), en(dias)), (Decimal("10"), en(dias))], fecha=HOY)

        assert error.value.message_dict == {
            NON_FIELD_ERRORS: ["Hay dos lotes con la misma fecha de vencimiento."]
        }
        assert por_fecha(latex) == antes

    def test_la_base_no_admite_dos_lotes_con_la_misma_fecha(self, latex, datos_paquete):
        """[CP-807]"""
        antes = guardar_lotes(latex, [("30", en(60))])
        esmalte = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Esmalte sintetico 1 L",
                cod_producto="LAT005",
                es_expirable=True,
                cant_stock=Decimal("10"),
            )
        )

        with pytest.raises(IntegrityError), transaction.atomic():
            Lote.objects.create(producto=latex, cant_unidades=Decimal("5"), fecha_expiracion=en(60))
        assert por_fecha(latex) == antes

        Lote.objects.create(producto=esmalte, cant_unidades=Decimal("10"), fecha_expiracion=en(60))
        assert len(lotes_de(esmalte)) == 1

    @pytest.mark.parametrize("dias_b", [40, 50], ids=["sin_cambios", "con_cambios"])
    def test_un_lote_vencido_que_no_cambia_rechaza_la_carga(self, latex, dias_b):
        """[CP-808]"""
        ayer = HOY - timedelta(days=1)
        antes = guardar_lotes(latex, [("10", ayer), ("20", en(40))])

        errores = campos_con_error(
            latex.cargar_lotes, [(Decimal("10"), ayer), (Decimal("20"), en(dias_b))], fecha=HOY
        )

        assert "fecha_expiracion" in errores
        assert por_fecha(latex) == antes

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
    def test_una_carga_rechazada_no_aplica_ningun_cambio(self, latex, lotes, campo):
        """[CP-809]"""
        antes = guardar_lotes(latex, [("10", en(20)), ("20", en(40))])

        with pytest.raises(ValidationError) as error:
            latex.cargar_lotes(lotes, fecha=HOY)

        assert campo in error.value.message_dict
        if campo == NON_FIELD_ERRORS:
            assert re.search(r"\b30\b", " ".join(error.value.messages))
        assert por_fecha(latex) == antes
        assert en(80) not in por_fecha(latex)


# ############################################################################
# EL AVISO A DESCUENTOS — DEP-11; D-48, D-717
# ############################################################################


class TestAvisoADescuentos:
    def test_las_operaciones_de_lotes_avisan_a_descuentos(self, latex):
        """[CP-1315]"""
        guardar_lotes(latex, [("10", en(5)), ("20", en(60))])

        with patch(AVISO_A_DESCUENTOS) as aviso:
            latex.cargar_lotes([(Decimal("10"), en(5)), (Decimal("20"), en(40))], fecha=HOY)
            aviso.assert_called_once()
            producto, antes, fecha = aviso.call_args.args
            assert producto.pk == latex.pk
            assert antes == {en(5): Decimal("10"), en(60): Decimal("20")}
            assert fecha == HOY

            for operacion in (
                lambda: latex.descontar_lotes(Decimal("5"), fecha=HOY),
                lambda: latex.descontar_del_lote(en(5), Decimal("2")),
                lambda: latex.devolver_a_lotes([(en(5), Decimal("1"))]),
                lambda: latex.quitar_lotes_vencidos(fecha=en(6)),
            ):
                aviso.reset_mock()
                operacion()
                aviso.assert_called_once()
                producto, antes, _ = aviso.call_args.args
                assert producto.pk == latex.pk
                assert antes is None

            aviso.reset_mock()
            latex.quitar_lotes_vencidos(fecha=HOY)  # no hay vencidos
            aviso.assert_not_called()

            Lote.objects.filter(producto_id=latex.pk).delete()
            latex.descontar_lotes(Decimal("5"), fecha=HOY)  # sin lotes: no descuenta nada
            aviso.assert_not_called()

    def test_si_falla_el_aviso_la_operacion_se_deshace(self, latex):
        """[CP-1316]"""
        antes = guardar_lotes(latex, [("10", en(3)), ("20", en(60))])
        operaciones = [
            lambda: latex.cargar_lotes(
                [(Decimal("15"), en(40)), (Decimal("15"), en(80))], fecha=HOY
            ),
            lambda: latex.descontar_lotes(Decimal("5"), fecha=HOY),
            lambda: latex.devolver_a_lotes([(en(60), Decimal("1"))]),
            lambda: latex.quitar_lotes_vencidos(fecha=en(4)),
        ]

        with patch(AVISO_A_DESCUENTOS, side_effect=RuntimeError("conexión perdida")):
            for operacion in operaciones:
                with pytest.raises(RuntimeError):
                    operacion()

        assert stock_de(latex) == Decimal("30")
        assert por_fecha(latex) == antes


# ############################################################################
# LA MIGRACIÓN DE LOS LOTES QUE YA EXISTEN — D-710, D-722
# ############################################################################


ANTES_DEL_CAMBIO = [
    ("inventario", "0009_contenido_sin_valor_por_defecto"),
    ("descuentos", "0006_dias_de_anticipacion_hasta_4380"),
]


@pytest.mark.django_db(transaction=True)
class TestMigracionDeLosLotes:
    def test_la_migracion_pasa_los_lotes_al_producto(self, datos_paquete):
        """[CP-1322]"""
        ejecutor = MigrationExecutor(connection)
        despues = ejecutor.loader.graph.leaf_nodes()
        latex = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Latex interior 4 L",
                cod_producto="LAT004",
                es_expirable=True,
                cant_stock=Decimal("30"),
            )
        )
        esmalte = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Esmalte sintetico 1 L",
                cod_producto="LAT005",
                es_expirable=True,
                cant_stock=Decimal("5"),
            )
        )
        bolsa = ProductoEmpaquetado.crear(
            **dict(
                datos_paquete,
                nombre="Bolsa de cemento 25 kg",
                cod_producto="CEM001",
                es_expirable=True,
                cant_stock=Decimal("12"),
            )
        )
        try:
            ejecutor.migrate(ANTES_DEL_CAMBIO)
            viejos = ejecutor.loader.project_state(ANTES_DEL_CAMBIO).apps
            Descuento = viejos.get_model("descuentos", "DescPorExpiracion")
            LoteViejo = viejos.get_model("descuentos", "Lote")

            def descuento(nombre, producto, baja):
                return Descuento.objects.create(
                    nombre_desc=nombre,
                    porcentaje_desc=25,
                    estado_desc="Inactivo",
                    baja=baja,
                    producto_id=producto.pk,
                    dias_anticipacion=10,
                )

            def lote(desc, cantidad, fecha):
                LoteViejo.objects.create(
                    descuento=desc, cant_unidades=Decimal(cantidad), fecha_expiracion=fecha
                )

            vigente = descuento("Vencimiento latex", latex, False)
            lote(vigente, "10", date(2026, 11, 30))
            lote(vigente, "20", date(2026, 12, 30))
            lote(descuento("Viejo esmalte", esmalte, True), "5", date(2026, 12, 30))
            lote(descuento("Viejo cemento", bolsa, True), "3", date(2026, 11, 20))
            lote(descuento("Vto cemento", bolsa, False), "12", date(2026, 12, 15))

            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(despues)
        finally:
            MigrationExecutor(connection).migrate(despues)

        assert lotes_de(latex) == [
            (Decimal("10"), date(2026, 11, 30)),
            (Decimal("20"), date(2026, 12, 30)),
        ]
        assert lotes_de(esmalte) == []
        assert lotes_de(bolsa) == [(Decimal("12"), date(2026, 12, 15))]
        assert DescPorExpiracion.objects.count() == 4
        assert DescPorExpiracion.objects.filter(baja=True).count() == 2


# ############################################################################
# LOS LOTES DE LOS DATOS DE EJEMPLO — RNF-05, D-721
# ############################################################################


class TestLotesDeLosDatosDeEjemplo:
    def test_poblar_inventario_carga_los_lotes_de_los_expirables(self, db):
        """[CP-1321]"""
        from io import StringIO

        from django.core.management import call_command

        # Una parte del catálogo, para no cargar los 1000 artículos (D-757).
        call_command("poblar_inventario", "--cantidad", "150", stdout=StringIO())
        hoy = timezone.localdate()
        con_stock = [
            producto
            for producto in Producto.objects.filter(es_expirable=True, baja=False)
            if producto.cant_stock > 0
        ]

        assert con_stock
        faltantes = []
        for producto in con_stock:
            lotes = list(Lote.objects.filter(producto_id=producto.pk))
            assert lotes, producto.nombre
            assert all(lote.fecha_expiracion >= hoy and lote.cant_unidades > 0 for lote in lotes)
            cargadas = sum(lote.cant_unidades for lote in lotes)
            assert cargadas <= producto.cant_stock
            faltantes.append(cargadas < producto.cant_stock)
        # Uno solo queda con unidades por cargar (D-757).
        assert sum(faltantes) == 1
        assert not Lote.objects.filter(producto__es_expirable=False).exists()

        antes = Lote.objects.count()
        call_command("poblar_inventario", "--cantidad", "150", stdout=StringIO())
        assert Lote.objects.count() == antes
