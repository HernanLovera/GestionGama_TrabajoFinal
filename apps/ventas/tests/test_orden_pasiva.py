"""
Pruebas de la orden de pago pasiva — Gestión Gama.

Pruebas de integración de la orden de Mercado Pago que aparta las unidades sin
descontar el stock: las reglas de sus items y de sus lotes, las unidades en
cobro, el mensaje de falta de stock que las nombra, los lotes apartados, lo
cargado que se rearma desde los items, el enlace de la promoción, el
fraccionamiento, el admin, la vuelta a la carga en la ventana y la aprobación
rechazada por falta de stock.

Fuentes: CU-76 (secuencia alternativa 6 y excepción 4), CU-80 (secuencia
alternativa 6), CU-25 y las decisiones del autor D-1301 a D-1315 (en los
documentos de pruebas de ventas, inventario y auditoría).

Los nombres nuevos (`ItemOrdenPago` y `LoteOrdenPago`, con `orden.items` e
`item.lotes`; `unidades_en_cobro` y `unidades_en_cobro_por_lote`;
`OrdenPago.cargas_de_la_orden`) son los aprobados por el autor en D-1302,
D-1305 y D-1311.
"""

import re
from datetime import date
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.test import Client
from django.urls import reverse
from freezegun import freeze_time

from apps.clientes.tests.conftest import guardar_enlace
from apps.descuentos.models import DescPorExpiracion
from apps.inventario.models import Producto, ProductoEmpaquetado
from apps.roles.models import Rol
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.ventas.models import ItemOrdenPago, LoteOrdenPago, OrdenPago, Reserva, Venta
from apps.ventas.servicios import (
    unidades_en_cobro,
    unidades_en_cobro_por_lote,
    unidades_reservadas,
)

from . import test_reserva_pasiva as pasiva
from . import test_vistas_cobro as cobro
from .conftest import momento
from .test_cancelacion_automatica import en_hora
from .test_orden_pago import LA_ORDEN, productos  # noqa: F401 (fixtures)

DIEZ = en_hora(2026, 11, 10, 10)
EL_27 = "2026-10-27 13:30:00"  # 10:30 en la hora local (UTC-3)
CODIGO_VERANO = "codigo-de-prueba-del-enlace-de-verano"


def d(valor):
    return Decimal(valor)


def de(codigo):
    return Producto.objects.get(cod_producto=codigo)


def stock(codigo):
    return de(codigo).cant_stock


def lotes(codigo):
    return dict(de(codigo).lotes.values_list("fecha_expiracion", "cant_unidades"))


@pytest.fixture
def pasarela(settings):
    """La pasarela simulada, con la clave secreta del webhook y el plazo de 5 minutos."""
    settings.PASARELA_SIMULADA = True
    settings.MERCADOPAGO_WEBHOOK_SECRET = cobro.SECRETO
    settings.MERCADOPAGO_PLAZO_MINUTOS = 5
    return settings


# ############################################################################
# 29. LA ORDEN DE PAGO PASIVA — D-1301 a D-1310
# ############################################################################


@pytest.mark.django_db
class TestLasReglasDeLosItemsYDeLosLotes:
    @pytest.fixture
    def orden(self, cajero, productos):  # noqa: F811
        with freeze_time(EL_27):
            return OrdenPago.crear(cajero, LA_ORDEN, "")

    def un_item(self, orden, **cambios):
        """Datos válidos de un item de la orden, copiados del de TOR001."""
        base = orden.items.get(cod_producto="TOR001")
        datos_item = {
            campo: getattr(base, campo)
            for campo in (
                "producto",
                "descuento",
                "cantidad",
                "precio_unit",
                "porcentaje_desc",
                "sub_total",
                "descuento_monto",
                "precio_total",
                "nombre_producto",
                "cod_producto",
                "tipo_producto",
            )
        }
        datos_item.update(orden=orden, **cambios)
        return datos_item

    @pytest.mark.parametrize(
        "cambios, dato",
        [
            ({"cantidad": d("0")}, "cantidad"),
            ({"porcentaje_desc": 100}, "porcentaje_desc"),
            ({"sub_total": d("-0.01")}, "sub_total"),
        ],
        ids=["cantidad_cero", "porcentaje_100", "subtotal_negativo"],
    )
    def test_las_reglas_del_item(self, orden, cambios, dato):
        """[CP-2284] paso 1"""
        with pytest.raises(ValidationError) as error:
            ItemOrdenPago(**self.un_item(orden, **cambios)).full_clean()
        assert dato in error.value.message_dict

        with pytest.raises(IntegrityError), transaction.atomic():
            ItemOrdenPago.objects.create(**self.un_item(orden, **cambios))

    def test_las_reglas_del_lote(self, orden):
        """[CP-2284] paso 2"""
        item = orden.items.get(cod_producto="LAT001", porcentaje_desc=30)

        repetido = LoteOrdenPago(item=item, fecha_expiracion_lote=date(2026, 10, 30), cantidad=1)
        with pytest.raises(ValidationError):
            repetido.full_clean()
        with pytest.raises(IntegrityError), transaction.atomic():
            LoteOrdenPago.objects.create(
                item=item, fecha_expiracion_lote=date(2026, 10, 30), cantidad=d("1")
            )

        sin_unidades = LoteOrdenPago(
            item=item, fecha_expiracion_lote=date(2026, 12, 6), cantidad=d("0")
        )
        with pytest.raises(ValidationError) as error:
            sin_unidades.full_clean()
        assert "cantidad" in error.value.message_dict
        with pytest.raises(IntegrityError), transaction.atomic():
            LoteOrdenPago.objects.create(
                item=item, fecha_expiracion_lote=date(2026, 12, 6), cantidad=d("0")
            )

    def test_los_valores_limite_se_aceptan(self, orden):
        """[CP-2284] paso 3"""
        # La cantidad mínima, en un fraccionado por peso (89,60 el kg).
        suelto = orden.items.get(cod_producto="CEM001F")
        minimo = ItemOrdenPago(
            **dict(
                self.un_item(orden),
                producto=suelto.producto,
                descuento=None,
                porcentaje_desc=0,
                cantidad=d("0.01"),
                precio_unit=d("89.60"),
                sub_total=d("0.90"),
                descuento_monto=d("0.00"),
                precio_total=d("0.90"),
                nombre_producto=suelto.nombre_producto,
                cod_producto="CEM001F",
                tipo_producto=suelto.tipo_producto,
            )
        )
        minimo.full_clean()
        minimo.save()
        # El porcentaje máximo, en una unidad de TOR001 (224,00) con "Primavera".
        maximo = ItemOrdenPago(
            **self.un_item(
                orden,
                cantidad=d("1"),
                porcentaje_desc=99,
                sub_total=d("224.00"),
                descuento_monto=d("221.76"),
                precio_total=d("2.24"),
            )
        )
        maximo.full_clean()
        maximo.save()
        lote = LoteOrdenPago(item=maximo, fecha_expiracion_lote=date(2026, 12, 6), cantidad=d("1"))
        lote.full_clean()
        lote.save()

    def test_borrar_la_orden_borra_sus_items_y_sus_lotes(self, orden):
        """[CP-2284] paso 4"""
        OrdenPago.objects.filter(pk=orden.pk).delete()

        assert not ItemOrdenPago.objects.exists()
        assert not LoteOrdenPago.objects.exists()


@pytest.mark.django_db
class TestLasUnidadesEnCobro:
    def test_las_unidades_en_cobro_de_un_producto(self, reservas_de_promociones, ana):
        """[CP-2285]"""
        datos = reservas_de_promociones
        with freeze_time(DIEZ):
            primera = OrdenPago.crear(ana, [("TOR001", d("3")), ("LAT004", d("5"))], None)
            latex = primera.items.get(cod_producto="LAT004")
            assert latex.porcentaje_desc == 25
            assert [(lote.fecha_expiracion_lote, lote.cantidad) for lote in latex.lotes.all()] == [
                (date(2026, 11, 15), 5)
            ]
            esperado = {
                "TOR001": (d("3"), {}, d("2")),
                "LAT004": (d("5"), {date(2026, 11, 15): d("5")}, d("17")),
            }
            for codigo, (en_cobro, por_lote, reservadas) in esperado.items():
                assert unidades_en_cobro(de(codigo)) == en_cobro
                assert unidades_en_cobro_por_lote(de(codigo)) == por_lote
                assert unidades_reservadas(de(codigo)) == reservadas

            # La orden de la reserva no suma nada en cobro.
            OrdenPago.crear_de_reserva(ana, Reserva.objects.get(pk=datos.primera.pk))
            assert unidades_en_cobro(de("TOR001")) == d("3")
            assert unidades_reservadas(de("TOR001")) == d("2")

            primera.terminar(OrdenPago.Estado.CANCELADA)
            assert unidades_en_cobro(de("TOR001")) == 0
            assert unidades_en_cobro(de("LAT004")) == 0
            assert unidades_en_cobro_por_lote(de("LAT004")) == {}
            assert unidades_reservadas(de("LAT004")) == d("17")

        assert (stock("TOR001"), stock("LAT004")) == (30, 60)


@pytest.mark.django_db
class TestElMensajeConUnidadesEnCobro:
    def test_con_reservas_en_singular_y_en_plural(self, reservas_de_promociones, ana):
        """[CP-2286] pasos 1 y 2"""
        with freeze_time(DIEZ):
            OrdenPago.crear(ana, [("TOR001", d("1"))], None)
            assert pasiva.rechazo("TOR001", "28") == [
                "No hay stock suficiente: hay 27 disponibles para vender, 2 en reserva y "
                "1 en un cobro pendiente."
            ]

            OrdenPago.crear(ana, [("TOR001", d("2"))], None)
            assert pasiva.rechazo("TOR001", "26") == [
                "No hay stock suficiente: hay 25 disponibles para vender, 2 en reserva y "
                "3 en cobros pendientes."
            ]
        assert stock("TOR001") == 30

    def test_sin_reservas(self, reservas_de_promociones, ana):
        """[CP-2286] paso 3"""
        datos = reservas_de_promociones
        with freeze_time(DIEZ):
            Reserva.objects.get(pk=datos.primera.pk).cancelar()
            OrdenPago.crear(ana, [("TOR001", d("1"))], None)
            assert pasiva.rechazo("TOR001", "30") == [
                "No hay stock suficiente: hay 29 disponibles para vender y 1 en un cobro pendiente."
            ]

    def test_en_kilos(self, cajero, productos):  # noqa: F811
        """[CP-2286] paso 4"""
        with freeze_time(EL_27):
            OrdenPago.crear(cajero, [("CEM001F", d("2.5"))], "")
            assert pasiva.rechazo("CEM001F", "50") == [
                "No hay stock suficiente: hay 47,5 kg disponibles para vender y "
                "2,5 kg en un cobro pendiente."
            ]
        assert stock("CEM001F") == 50


@pytest.mark.django_db
class TestLosLotesApartadosPorUnaOrden:
    def test_otra_venta_no_usa_el_lote_apartado(
        self, reservas_de_promociones, cajero, ana, django_capture_on_commit_callbacks
    ):
        """[CP-2287]"""
        with freeze_time(DIEZ), django_capture_on_commit_callbacks(execute=True):
            orden = OrdenPago.crear(ana, [("LAT004", d("10"))], None)
            [item] = orden.items.all()
            assert item.porcentaje_desc == 25
            assert [(lote.fecha_expiracion_lote, lote.cantidad) for lote in item.lotes.all()] == [
                (date(2026, 11, 15), 10)
            ]
            assert lotes("LAT004") == {
                date(2026, 11, 12): 10,
                date(2026, 11, 15): 20,
                date(2026, 12, 30): 30,
            }

            _, items = Venta.armar([("LAT004", d("20"))])
            assert [(i.cantidad, i.porcentaje_desc) for i in items] == [(3, 25), (17, 0)]
            Venta.registrar(cajero, items, "Efectivo", None)
            assert lotes("LAT004") == {
                date(2026, 11, 12): 10,
                date(2026, 11, 15): 17,
                date(2026, 12, 30): 13,
            }
            assert stock("LAT004") == 40

            OrdenPago.objects.get(pk=orden.pk).aprobar()

        assert lotes("LAT004") == {
            date(2026, 11, 12): 10,
            date(2026, 11, 15): 7,
            date(2026, 12, 30): 13,
        }
        assert stock("LAT004") == 30
        assert set(Reserva.objects.values_list("estado", flat=True)) == {"Pendiente"}


@pytest.mark.django_db
class TestLoCargadoDeLaOrden:
    def test_se_rearma_desde_los_items(self, cajero, productos):  # noqa: F811
        """[CP-2288] paso 1"""
        cargadas = [("LAT001", d("10")), ("TOR001", d("2")), ("CEM001F", d("2.5"))]
        with freeze_time(EL_27):
            orden = OrdenPago.crear(cajero, cargadas, "")

        assert [(i.cod_producto, i.cantidad) for i in orden.items.order_by("pk")] == [
            ("LAT001", 6),
            ("LAT001", 4),
            ("TOR001", 2),
            ("CEM001F", d("2.5")),
        ]
        assert OrdenPago.objects.get(pk=orden.pk).cargas_de_la_orden() == cargadas

    def test_la_orden_de_una_reserva_no_tiene_nada_cargado(self, reservas_de_promociones, ana):
        """[CP-2288] paso 2"""
        datos_reservas = reservas_de_promociones
        with freeze_time(en_hora(2026, 11, 10, 10)):
            orden = OrdenPago.crear_de_reserva(
                ana, Reserva.objects.get(pk=datos_reservas.primera.pk)
            )
        assert orden.cargas_de_la_orden() == []


@pytest.mark.django_db
class TestElEnlaceConUnidadesEnCobro:
    def test_el_enlace_no_ofrece_lo_que_esta_en_cobro(self, reservas_de_promociones, ana):
        """[CP-2289]"""
        datos = reservas_de_promociones
        guardar_enlace(datos.carlos, datos.verano, CODIGO_VERANO, en_hora(2026, 11, 10, 9))
        with freeze_time(DIEZ):
            orden = OrdenPago.crear(ana, [("TOR001", d("3"))], None)
            assert pasiva.oferta(CODIGO_VERANO) == {"TOR001": (d("25"), [])}

            orden.terminar(OrdenPago.Estado.CANCELADA)
            assert pasiva.oferta(CODIGO_VERANO) == {"TOR001": (d("28"), [])}


@pytest.mark.django_db
class TestFraccionarConPaquetesEnCobro:
    def test_fraccionar_no_usa_los_paquetes_en_cobro(self, cajero, datos_paquete):
        """[CP-2290]"""
        with freeze_time(EL_27):
            bolsa = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Bolsa de cemento 25 kg",
                    cod_producto="CEM001",
                    tipo_medicion="Peso",
                    cant_paquete=d("25"),
                    es_fraccionable=True,
                    cod_fraccionable="CEM001F",
                    cant_stock=d("12"),
                )
            )
            bolsa.fraccionar(2)
            bolsa = ProductoEmpaquetado.objects.get(pk=bolsa.pk)
            orden = OrdenPago.crear(cajero, [("CEM001", d("3"))], "")

            with pytest.raises(ValidationError) as error:
                pasiva.fraccionar(bolsa, 8)
            assert error.value.message_dict == {"cantidad_a_fraccionar": [pasiva.SUPERA]}
            assert (stock("CEM001"), stock("CEM001F")) == (10, 50)

            pasiva.fraccionar(bolsa, 7)

        assert (stock("CEM001"), stock("CEM001F")) == (3, 225)
        assert OrdenPago.objects.get(pk=orden.pk).estado == "Pendiente"


@pytest.mark.django_db
class TestLaOrdenEnElAdmin:
    def test_la_orden_con_sus_items_y_sus_lotes(self, cajero, productos):  # noqa: F811
        """[CP-2291]"""
        with freeze_time(EL_27):
            orden = OrdenPago.crear(cajero, LA_ORDEN, "Retira en mostrador")
        gerente = crear_usuario(
            roles=Rol.objects.filter(pk=1),
            correo_usuario="admin@gama.com",
            is_staff=True,
            is_superuser=True,
        )
        navegador = Client()
        navegador.force_login(gerente)

        contenido = navegador.get(
            reverse("admin:ventas_ordenpago_change", args=[orden.pk])
        ).content.decode()

        for codigo in ("TOR001", "LAT001", "CEM001F"):
            assert codigo in contenido
        assert re.search(r"940,80", contenido)
        assert re.search(r"30/10/2026|30 de octubre de 2026", contenido)
        assert 'name="_save"' not in contenido
        # Ningún dato de los items se puede completar (los campos ocultos de Django no cuentan).
        assert not re.search(
            r'<(input(?![^>]*type="hidden")|select|textarea)[^>]*name="items-', contenido
        )
        assert OrdenPago.objects.get(pk=orden.pk).estado == "Pendiente"


@pytest.mark.django_db
class TestAprobarSinElStockDelProducto:
    def test_un_lote_vencio_y_el_stock_no_alcanza(self, cajero, datos_paquete):
        """[CP-2295]"""
        with freeze_time(momento(27, 23, 58)) as reloj:
            latex = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Látex interior 4 L",
                    cod_producto="LAT001",
                    es_expirable=True,
                    precio_compra=d("100.00"),
                    cant_stock=d("14"),
                )
            )
            latex.cargar_lotes(
                [(d("4"), date(2026, 10, 27)), (d("10"), date(2026, 12, 6))],
                fecha=date(2026, 10, 27),
            )
            orden = OrdenPago.crear(cajero, [("LAT001", d("12"))], "")
            assert not LoteOrdenPago.objects.exists()
            assert stock("LAT001") == 14

            reloj.move_to(momento(28, 0, 0))
            ProductoEmpaquetado.objects.get(pk=latex.pk).quitar_lotes_vencidos(
                fecha=date(2026, 10, 28)
            )
            assert stock("LAT001") == 10

            reloj.move_to(momento(28, 0, 1))
            with pytest.raises(ValidationError) as error:
                OrdenPago.objects.get(pk=orden.pk).aprobar()

        assert error.value.messages == [
            "No hay stock suficiente para registrar la venta.",
            "LAT001: hay 10.",
        ]
        assert not Venta.objects.exists()
        assert stock("LAT001") == 10
        assert OrdenPago.objects.get(pk=orden.pk).estado == "Pendiente"


# ############################################################################
# 24 (PANTALLAS DE VENTAS). LA ORDEN DE PAGO PASIVA EN PANTALLA — D-1307, D-1311
# ############################################################################


@pytest.mark.django_db
class TestVolverALaCarga:
    def test_un_producto_en_varios_items(
        self, navegador, pasarela, productos_de_pantalla, datos_paquete
    ):
        """[CP-2292]"""
        with freeze_time(EL_27):
            latex = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Látex interior 4 L",
                    cod_producto="LAT001",
                    es_expirable=True,
                    precio_compra=d("100.00"),
                    cant_stock=d("16"),
                )
            )
            DescPorExpiracion.crear("Liquidación látex", 30, 5, latex).producto.cargar_lotes(
                [(d("6"), date(2026, 10, 30)), (d("10"), date(2026, 12, 6))],
                fecha=date(2026, 10, 27),
            )
            cargada = cobro.cargar(navegador, ("LAT001", "10"), ("TOR001", "2"))
            cobro.confirmar_con_mercado_pago(navegador, cargada)
            clave = OrdenPago.objects.get().clave_cobro

            respuesta = cobro.pedir(
                navegador, "simular_pago", orden=str(clave), resultado="rechazado"
            )

        visible = cobro.texto(respuesta)
        assert cobro.cargadas(respuesta) == [("LAT001", d("10")), ("TOR001", d("2"))]
        assert "látex interior 4 l lat001 6 $ 224,00 30 % $ 940,80" in visible
        assert "látex interior 4 l lat001 4 $ 224,00 — $ 896,00" in visible
        assert cobro.RECHAZO in visible
        assert cobro.mercado_pago_elegido(respuesta) is not None
        assert not Venta.objects.exists()
        assert (stock("LAT001"), stock("TOR001")) == (16, 40)


@pytest.mark.django_db
class TestLaAprobacionSinStock:
    @pytest.mark.parametrize("por", ["simulacion", "webhook"])
    def test_el_lote_vencio_durante_la_espera(
        self, navegador, ana, pasarela, anuncios, datos_paquete, por
    ):
        """[CP-2293]"""
        with freeze_time(momento(27, 23, 58)) as reloj:
            latex = ProductoEmpaquetado.crear(
                **dict(
                    datos_paquete,
                    nombre="Látex interior 4 L",
                    cod_producto="LAT001",
                    es_expirable=True,
                    precio_compra=d("100.00"),
                    cant_stock=d("20"),
                )
            )
            DescPorExpiracion.crear("Liquidación látex", 30, 5, latex).producto.cargar_lotes(
                [
                    (d("4"), date(2026, 10, 27)),
                    (d("6"), date(2026, 10, 30)),
                    (d("10"), date(2026, 12, 6)),
                ],
                fecha=date(2026, 10, 27),
            )
            cargada = cobro.cargar(navegador, ("LAT001", "4"))
            cobro.confirmar_con_mercado_pago(navegador, cargada)
            clave = str(OrdenPago.objects.get().clave_cobro)

            reloj.move_to(momento(28, 0, 0))
            ProductoEmpaquetado.objects.get(pk=latex.pk).quitar_lotes_vencidos(
                fecha=date(2026, 10, 28)
            )
            reloj.move_to(momento(28, 0, 1))
            if por == "simulacion":
                respuesta = cobro.pedir(
                    navegador, "simular_pago", orden=clave, resultado="aprobado"
                )
                assert respuesta.headers.get("HX-Refresh") == "true"
                lista = cobro.texto(navegador.get(reverse("ventas:ventas")))
                assert "no hay stock suficiente para registrar la venta." in lista
                assert "lat001: el lote del 27/10/2026 tiene 0." in lista
            else:
                respuesta = cobro.avisar(clave, "aprobado", raise_request_exception=False)
                assert respuesta.status_code == 500

        assert OrdenPago.objects.get().estado == "Pendiente"
        assert not Venta.objects.exists()
        assert stock("LAT001") == 16
        assert [
            (a["operacion"], a["exito"]) for a in anuncios if a["operacion"] == "Registro de venta"
        ] == [("Registro de venta", False)]


# ############################################################################
# 32 (PANTALLAS DE INVENTARIO). LA VENTANA DEL FRACCIONAMIENTO CON PAQUETES EN
# COBRO — D-1314
# ############################################################################


@pytest.mark.django_db
class TestLaVentanaDelFraccionamientoConPaquetesEnCobro:
    def test_el_recuadro_el_error_y_sin_paquetes(self, client, datos_paquete):
        """[CP-2294]"""
        d_ = pasiva.cemento_reservado(datos_paquete, 2)
        cajero1 = crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="cajero1@gama.com")
        client.force_login(d_.gerente)
        with freeze_time(DIEZ):
            primera = OrdenPago.crear(cajero1, [("CEM001", d("1"))], None)
            assert (
                "posee 9 paquetes disponibles para fraccionar "
                "(2 en reserva y 1 en un cobro pendiente)."
            ) in pasiva.visible(pasiva.ventana(client, d_.bolsa))

            respuesta = pasiva.guardar(client, d_.bolsa, "10")
            assert respuesta.context["form"].errors["cantidad_a_fraccionar"] == [
                pasiva.SUPERA + " (Hay 9 paquetes disponibles, 2 en reserva y "
                "1 en un cobro pendiente)."
            ]
            assert stock("CEM001") == 12

            segunda = OrdenPago.crear(cajero1, [("CEM001", d("2"))], None)
            assert (
                "posee 7 paquetes disponibles para fraccionar "
                "(2 en reserva y 3 en cobros pendientes)."
            ) in pasiva.visible(pasiva.ventana(client, d_.bolsa))

            Reserva.objects.get(pk=d_.reserva.pk).cancelar()
            primera.terminar(OrdenPago.Estado.CANCELADA)
            segunda.terminar(OrdenPago.Estado.CANCELADA)
            OrdenPago.crear(cajero1, [("CEM001", d("1"))], None)
            assert (
                "posee 11 paquetes disponibles para fraccionar (1 en un cobro pendiente)."
            ) in pasiva.visible(pasiva.ventana(client, d_.bolsa))

            OrdenPago.crear(cajero1, [("CEM001", d("11"))], None)
            respuesta = pasiva.ventana(client, d_.bolsa)
        assert (
            "No hay paquetes disponibles para fraccionar (12 en cobros pendientes)."
        ) in pasiva.visible(respuesta)
