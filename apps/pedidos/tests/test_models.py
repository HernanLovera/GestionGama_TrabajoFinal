"""
Pruebas del modelo del módulo de Pedidos — Gestión Gama.

Pruebas del modelo (paso 1 del plan): los datos del pedido y sus combinaciones
válidas, los productos del pedido, recibir, rechazar, las operaciones
simultáneas y los puntos de contacto con inventario y proveedores. Paso 3:
realizar un pedido, con el correo al proveedor. Paso 8: realizar un pedido
desde una consulta, con su correo.

Fuentes: CU-101, CU-103, CU-104; CO-117 a CO-120; RF-22; el modelo relacional
(Pedido, ItemPedido) y las decisiones del autor D-992 a D-999 (y D-1000, en
inventario), D-1008 a D-1010, D-1030 y D-1031.

"Validar" es la validación completa del modelo (full_clean): los errores de
las combinaciones se verifican por el dato en el que se informan. "Guardar sin
validar" escribe directamente en la base, para verificar sus restricciones:
cada valor que la validación rechaza también lo rechaza la base (D-999).
"""

import threading
from decimal import Decimal
from smtplib import SMTPException
from unittest.mock import patch

import pytest
from django.core import mail
from django.core.exceptions import ValidationError
from django.db import DatabaseError, IntegrityError, connection, transaction
from django.db.models import ProtectedError
from freezegun import freeze_time

from apps.inventario.models import ProductoEmpaquetado
from apps.pedidos.models import ItemPedido, Pedido
from apps.pedidos.servicios import pedidos_pendientes_del_proveedor, producto_en_pedido_pendiente
from apps.proveedores.models import Consulta, ItemCatalogoPrecios
from apps.proveedores.tests.conftest import datos_consulta
from apps.proveedores.tests.test_vistas_consulta_manual import EnvioQueFallaPara

from .conftest import RECHAZADO, RECIBIDO, datos_pedido, en_hora, guardar_pedido

pytestmark = pytest.mark.django_db

AHORA = en_hora(20, 10)
NO_PENDIENTE = "El pedido ya no está pendiente."
SIN_RAZON = "Seleccione la razón del rechazo."
ACLARACION_LARGA = "La aclaración no puede superar los 200 caracteres."


def campos_con_error(instancia):
    """Valida la instancia, que debe rechazarse, y devuelve los datos con error."""
    with pytest.raises(ValidationError) as error:
        instancia.full_clean()
    return set(error.value.message_dict)


def mensajes(instancia):
    """Valida la instancia, que debe rechazarse, y devuelve todos sus mensajes."""
    with pytest.raises(ValidationError) as error:
        instancia.full_clean()
    return [m for lista in error.value.message_dict.values() for m in lista]


def rechaza_la_base(instancia):
    """Guarda la instancia sin validar: la base debe rechazarla."""
    with pytest.raises(IntegrityError), transaction.atomic():
        instancia.save()


def stock(producto):
    producto.refresh_from_db()
    return producto.cant_stock


def en_otra_conexion(funcion):
    """
    Ejecuta la función en otro hilo, con su propia conexión a la base. Devuelve
    el hilo y un diccionario con lo que devolvió ("resultado") o el error ("error").
    """
    salida = {}

    def correr():
        try:
            salida["resultado"] = funcion()
        except Exception as error:  # noqa: BLE001
            salida["error"] = error
        finally:
            connection.close()

    hilo = threading.Thread(target=correr)
    hilo.start()
    return hilo, salida


def un_pedido(perez, gerente, **cambios):
    """Un pedido sin guardar, con los datos válidos y esos cambios."""
    return Pedido(**datos_pedido(perez, gerente, **cambios))


# ############################################################################
# 1. EL PEDIDO — D-992, D-993
# ############################################################################


class TestElPedido:
    def test_guardar_un_pedido_manual_y_uno_automatico(self, productos, perez, lopez, gerente):
        """[CP-1834]"""
        manual = un_pedido(perez, gerente)
        manual.full_clean()
        manual.save()
        automatico = un_pedido(lopez, None, numero=2, es_automatico=True)
        automatico.full_clean()
        automatico.save()

        manual.refresh_from_db()
        assert (manual.cod_pedido, manual.usuario, manual.proveedor, manual.estado_pedido) == (
            "PED-00000001",
            gerente,
            perez,
            "Pendiente",
        )
        assert manual.fecha_hora_creacion == en_hora(19, 9)
        assert manual.es_automatico is False
        assert (manual.fecha_hora_finalizacion, manual.razon_rechazo) == (None, "")
        assert (manual.aclaracion_rechazo, manual.consulta) == ("", None)
        automatico.refresh_from_db()
        assert (automatico.usuario, automatico.es_automatico) == (None, True)

    @pytest.mark.parametrize(
        "codigo",
        ["PED-1", "PED-000000001", "ped-00000002", "CON-00000002", "PED-0000000a"],
    )
    def test_el_codigo_del_pedido(self, perez, gerente, codigo):
        """[CP-1835] paso 1"""
        assert "cod_pedido" in campos_con_error(un_pedido(perez, gerente, cod_pedido=codigo))
        rechaza_la_base(un_pedido(perez, gerente, cod_pedido=codigo))

    def test_un_codigo_valido_y_unico(self, perez, gerente):
        """[CP-1835] pasos 1 y 2"""
        un_pedido(perez, gerente, cod_pedido="PED-00000002").full_clean()
        guardar_pedido(perez, gerente)

        assert "cod_pedido" in campos_con_error(un_pedido(perez, gerente))
        rechaza_la_base(un_pedido(perez, gerente))

    @pytest.mark.parametrize(
        "cambios, dato",
        [
            ({"fecha_hora_finalizacion": en_hora(19, 15)}, "fecha_hora_finalizacion"),
            ({"razon_rechazo": "Otro"}, "razon_rechazo"),
            ({"estado_pedido": "Recibido"}, "fecha_hora_finalizacion"),
            ({**RECIBIDO, "razon_rechazo": "Otro"}, "razon_rechazo"),
            ({**RECHAZADO, "fecha_hora_finalizacion": None}, "fecha_hora_finalizacion"),
            ({**RECHAZADO, "razon_rechazo": ""}, "razon_rechazo"),
            ({**RECIBIDO, "aclaracion_rechazo": "Llegó tarde"}, "aclaracion_rechazo"),
            ({"usuario": None}, "usuario"),
            ({"es_automatico": True}, "usuario"),
            ({"estado_pedido": "Cancelado"}, "estado_pedido"),
            ({**RECHAZADO, "razon_rechazo": "Llegó tarde"}, "razon_rechazo"),
        ],
        ids=[
            "pendiente-con-fecha",
            "pendiente-con-razon",
            "recibido-sin-fecha",
            "recibido-con-razon",
            "rechazado-sin-fecha",
            "rechazado-sin-razon",
            "aclaracion-sin-rechazo",
            "manual-sin-usuario",
            "automatico-con-usuario",
            "estado-desconocido",
            "razon-desconocida",
        ],
    )
    def test_las_combinaciones_del_estado(self, perez, gerente, cambios, dato):
        """[CP-1836] paso 1"""
        assert dato in campos_con_error(un_pedido(perez, gerente, **cambios))
        rechaza_la_base(un_pedido(perez, gerente, **cambios))

    def test_las_combinaciones_validas(self, perez, gerente):
        """[CP-1836] paso 2"""
        guardar_pedido(perez, gerente, numero=1, **RECIBIDO).full_clean()
        guardar_pedido(
            perez, gerente, numero=2, **RECHAZADO, aclaracion_rechazo="Llegó incompleto"
        ).full_clean()
        assert Pedido.objects.count() == 2

    def test_la_aclaracion_del_rechazo(self, perez, gerente):
        """[CP-1837]"""
        guardar_pedido(perez, gerente, numero=1, **RECHAZADO, aclaracion_rechazo="a" * 200)

        larga = un_pedido(perez, gerente, numero=2, **RECHAZADO, aclaracion_rechazo="a" * 201)
        assert ACLARACION_LARGA in mensajes(larga)
        with pytest.raises(DatabaseError), transaction.atomic():
            larga.save()

    def test_la_consulta_del_pedido(self, perez, gerente):
        """[CP-1838]"""
        consulta = Consulta.objects.create(**datos_consulta(gerente, estado="Respondida"))
        guardar_pedido(perez, gerente, numero=1, consulta=consulta)
        guardar_pedido(perez, gerente, numero=2)

        otro = un_pedido(perez, gerente, numero=3, consulta=consulta)
        assert "consulta" in campos_con_error(otro)
        rechaza_la_base(otro)

    def test_nada_se_borra(self, productos, perez, gerente):
        """[CP-1839]"""
        consulta = Consulta.objects.create(**datos_consulta(gerente, estado="Respondida"))
        pedido = guardar_pedido(
            perez,
            gerente,
            [(productos["martillo"], 20, Decimal("190000.00"))],
            consulta=consulta,
        )

        for registro in (gerente, perez, consulta, productos["martillo"], pedido):
            with pytest.raises(ProtectedError), transaction.atomic():
                type(registro).objects.filter(pk=registro.pk).delete()
        assert Pedido.objects.count() == 1 and ItemPedido.objects.count() == 1


# ############################################################################
# 2. LOS PRODUCTOS DEL PEDIDO — D-994
# ############################################################################


def un_item(pedido, producto, **cambios):
    datos = {
        "pedido": pedido,
        "producto": producto,
        "cantidad": 10,
        "precio_total_compra": Decimal("12000.00"),
    }
    datos.update(cambios)
    return ItemPedido(**datos)


class TestLosProductosDelPedido:
    def test_la_cantidad(self, pedido_uno, productos):
        """[CP-1840]"""
        clavos = productos["clavos"]
        for cantidad in (1, 100_000):
            item = un_item(pedido_uno, clavos, cantidad=cantidad)
            item.full_clean()
            item.save()
            item.delete()

        assert "La cantidad debe ser al menos 1." in mensajes(
            un_item(pedido_uno, clavos, cantidad=0)
        )
        assert "La cantidad no puede superar 100.000." in mensajes(
            un_item(pedido_uno, clavos, cantidad=100_001)
        )
        for cantidad in (0, 100_001):
            rechaza_la_base(un_item(pedido_uno, clavos, cantidad=cantidad))

    def test_el_precio_total(self, pedido_uno, productos):
        """[CP-1841]"""
        clavos = productos["clavos"]
        for precio in ("0.01", "99999999.99"):
            item = un_item(pedido_uno, clavos, precio_total_compra=Decimal(precio))
            item.full_clean()
            item.save()
            item.delete()

        for precio in ("0", "-1.00"):
            item = un_item(pedido_uno, clavos, precio_total_compra=Decimal(precio))
            assert "El precio total debe ser mayor a 0." in mensajes(item)
            rechaza_la_base(un_item(pedido_uno, clavos, precio_total_compra=Decimal(precio)))
        assert "El precio total admite hasta dos decimales." in mensajes(
            un_item(pedido_uno, clavos, precio_total_compra=Decimal("12.345"))
        )
        assert "El precio total no puede superar 99.999.999,99." in mensajes(
            un_item(pedido_uno, clavos, precio_total_compra=Decimal("100000000.00"))
        )

    def test_un_producto_una_sola_vez_por_pedido(self, pedido_uno, productos):
        """[CP-1842] paso 1"""
        repetido = un_item(pedido_uno, productos["martillo"])
        assert campos_con_error(repetido)
        rechaza_la_base(un_item(pedido_uno, productos["martillo"]))

    def test_solo_empaquetados(self, pedido_uno, productos):
        """[CP-1842] paso 2"""
        fraccionado = productos["martillo"].producto_fraccionado
        with pytest.raises((ValueError, ValidationError)):
            un_item(pedido_uno, fraccionado).full_clean()
        assert not ProductoEmpaquetado.objects.filter(pk=fraccionado.pk).exists()


# ############################################################################
# 3. RECIBIR — D-995
# ############################################################################


class TestRecibir:
    def test_recibir_un_pedido(self, pedido_uno, productos):
        """[CP-1843]"""
        with freeze_time(AHORA):
            devuelto = pedido_uno.recibir()

        pedido_uno.refresh_from_db()
        assert devuelto.pk == pedido_uno.pk
        assert pedido_uno.estado_pedido == "Recibido"
        assert pedido_uno.fecha_hora_finalizacion == AHORA
        assert pedido_uno.razon_rechazo == ""
        martillo, pintura, clavos = productos["martillo"], productos["pintura"], productos["clavos"]
        assert stock(martillo) == 25 and martillo.estado_stock == "Stock ideal"
        assert stock(pintura) == 4 and pintura.estado_stock == "Stock bajo"
        assert pintura.unidades_por_cargar() == 4
        assert not pintura.lotes.exists()
        assert stock(clavos) == 30

    @pytest.mark.parametrize("final", [RECIBIDO, RECHAZADO], ids=["recibido", "rechazado"])
    def test_no_se_recibe_un_pedido_que_no_esta_pendiente(self, productos, perez, gerente, final):
        """[CP-1844]"""
        pedido = guardar_pedido(
            perez, gerente, [(productos["martillo"], 20, Decimal("190000.00"))], **final
        )

        with freeze_time(AHORA), pytest.raises(ValidationError) as error:
            pedido.recibir()

        assert NO_PENDIENTE in error.value.messages
        pedido.refresh_from_db()
        assert pedido.estado_pedido == final["estado_pedido"]
        assert stock(productos["martillo"]) == 5

    def test_recibir_es_todo_o_nada(self, pedido_uno, productos):
        """[CP-1845]"""
        original = ProductoEmpaquetado.aumentar_stock

        def falla_con_la_pintura(producto, cantidad):
            if producto.cod_producto == "PIN001":
                raise DatabaseError("sin conexión")
            return original(producto, cantidad)

        with (
            freeze_time(AHORA),
            patch.object(ProductoEmpaquetado, "aumentar_stock", falla_con_la_pintura),
            pytest.raises(DatabaseError),
        ):
            pedido_uno.recibir()

        pedido_uno.refresh_from_db()
        assert (pedido_uno.estado_pedido, pedido_uno.fecha_hora_finalizacion) == ("Pendiente", None)
        assert stock(productos["martillo"]) == 5


# ############################################################################
# 4. RECHAZAR — D-996
# ############################################################################


class TestRechazar:
    def test_rechazar_un_pedido(self, pedido_uno, productos):
        """[CP-1846]"""
        with freeze_time(AHORA):
            devuelto = pedido_uno.rechazar(
                "La mercancía estaba en mal estado", "  Llegaron latas abolladas  "
            )

        pedido_uno.refresh_from_db()
        assert devuelto.pk == pedido_uno.pk
        assert pedido_uno.estado_pedido == "Rechazado"
        assert pedido_uno.fecha_hora_finalizacion == AHORA
        assert pedido_uno.razon_rechazo == "La mercancía estaba en mal estado"
        assert pedido_uno.aclaracion_rechazo == "Llegaron latas abolladas"
        assert stock(productos["martillo"]) == 5 and stock(productos["pintura"]) == 0

    @pytest.mark.parametrize(
        "razon, aclaracion, mensaje",
        [
            ("", "", SIN_RAZON),
            ("Llegó tarde", "", SIN_RAZON),
            ("Otro", "a" * 201, ACLARACION_LARGA),
        ],
        ids=["sin-razon", "razon-desconocida", "aclaracion-larga"],
    )
    def test_los_datos_del_rechazo_que_no_se_aceptan(self, pedido_uno, razon, aclaracion, mensaje):
        """[CP-1847]"""
        with freeze_time(AHORA), pytest.raises(ValidationError) as error:
            pedido_uno.rechazar(razon, aclaracion)

        assert mensaje in error.value.messages
        pedido_uno.refresh_from_db()
        assert pedido_uno.estado_pedido == "Pendiente"

    @pytest.mark.parametrize("final", [RECIBIDO, RECHAZADO], ids=["recibido", "rechazado"])
    def test_no_se_rechaza_un_pedido_que_no_esta_pendiente(self, perez, gerente, final):
        """[CP-1848]"""
        pedido = guardar_pedido(perez, gerente, **final)

        with freeze_time(AHORA), pytest.raises(ValidationError) as error:
            pedido.rechazar("Otro")

        assert NO_PENDIENTE in error.value.messages
        pedido.refresh_from_db()
        assert pedido.estado_pedido == final["estado_pedido"]


# ############################################################################
# 5. OPERACIONES SIMULTÁNEAS — D-997
# ############################################################################


@pytest.mark.django_db(transaction=True)
class TestRecibirYRechazarALaVez:
    def test_recibir_y_rechazar_a_la_vez(self, pedido_uno, productos):
        """[CP-1849] paso 1"""
        with transaction.atomic():
            Pedido.objects.get(pk=pedido_uno.pk).recibir()
            hilo, salida = en_otra_conexion(
                lambda: Pedido.objects.get(pk=pedido_uno.pk).rechazar("Otro")
            )
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert NO_PENDIENTE in salida["error"].messages
        pedido_uno.refresh_from_db()
        assert pedido_uno.estado_pedido == "Recibido"
        assert stock(productos["martillo"]) == 25

    def test_rechazar_y_recibir_a_la_vez(self, pedido_uno, productos):
        """[CP-1849] paso 2"""
        with transaction.atomic():
            Pedido.objects.get(pk=pedido_uno.pk).rechazar("Otro")
            hilo, salida = en_otra_conexion(lambda: Pedido.objects.get(pk=pedido_uno.pk).recibir())
            hilo.join(timeout=2)
            esperaba = hilo.is_alive()
        hilo.join(timeout=30)

        assert esperaba
        assert NO_PENDIENTE in salida["error"].messages
        pedido_uno.refresh_from_db()
        assert pedido_uno.estado_pedido == "Rechazado"
        assert stock(productos["martillo"]) == 5


# ############################################################################
# 6. LOS PUNTOS DE CONTACTO — D-998
# ############################################################################


class TestLosPuntosDeContacto:
    def test_el_producto_en_un_pedido_pendiente(self, pedido_uno, productos):
        """[CP-1850]"""
        assert producto_en_pedido_pendiente(productos["martillo"]) is True
        assert producto_en_pedido_pendiente(productos["pintura"]) is True
        assert producto_en_pedido_pendiente(productos["clavos"]) is False

        with freeze_time(AHORA):
            pedido_uno.recibir()
        assert producto_en_pedido_pendiente(productos["martillo"]) is False

    def test_los_pedidos_pendientes_del_proveedor(self, productos, perez, lopez, gerente):
        """[CP-1851]"""
        martillo = [(productos["martillo"], 20, Decimal("190000.00"))]
        tercero = guardar_pedido(perez, gerente, martillo, numero=3)
        primero = guardar_pedido(perez, gerente, martillo, numero=1)
        guardar_pedido(perez, gerente, martillo, numero=2, **RECHAZADO)
        cuarto = guardar_pedido(lopez, gerente, martillo, numero=4)

        # Devuelve los pedidos, no sus códigos (D-1028).
        assert list(pedidos_pendientes_del_proveedor(perez)) == [primero, tercero]
        assert list(pedidos_pendientes_del_proveedor(lopez)) == [cuarto]

        with freeze_time(AHORA):
            tercero.recibir()
        assert list(pedidos_pendientes_del_proveedor(perez)) == [primero]


# ############################################################################
# 7. REALIZAR UN PEDIDO — CU-101 pasos 6 a 9, CO-115, CO-116, RF-22, RF-23,
#    D-1008 a D-1010
# ############################################################################

CATALOGO_CAMBIO = "El catálogo del proveedor cambió: revise el pedido."


@pytest.fixture
def envio(settings):
    """El correo de las pruebas: en memoria, con las fallas que se le pidan (D-1010)."""
    EnvioQueFallaPara.FALLAN = set()
    settings.EMAIL_BACKEND = f"{EnvioQueFallaPara.__module__}.EnvioQueFallaPara"
    return EnvioQueFallaPara


def lineas(correo):
    """Las líneas con texto del cuerpo del correo."""
    return [linea for linea in correo.body.splitlines() if linea.strip()]


def nada_registrado():
    return Pedido.objects.count() == 0 and ItemPedido.objects.count() == 0


class TestRealizar:
    def test_realizar_un_pedido(self, catalogos, gerente, envio):
        """[CP-1871]"""
        filas = catalogos["filas"]
        with freeze_time(AHORA):
            pedido = Pedido.realizar(
                gerente,
                catalogos["perez"],
                [
                    (filas["LT-01"], 20, Decimal("9500.00")),
                    (filas["LT-02"], 20, Decimal("1200.00")),
                ],
            )

        pedido.refresh_from_db()
        assert (
            pedido.cod_pedido,
            pedido.usuario,
            pedido.es_automatico,
            pedido.proveedor,
            pedido.estado_pedido,
            pedido.fecha_hora_creacion,
            pedido.fecha_hora_finalizacion,
            pedido.razon_rechazo,
            pedido.consulta,
        ) == (
            "PED-00000001",
            gerente,
            False,
            catalogos["perez"],
            "Pendiente",
            AHORA,
            None,
            "",
            None,
        )
        assert [
            (item.producto, item.cantidad, item.precio_total_compra)
            for item in pedido.items.order_by("pk")
        ] == [
            (catalogos["martillo"], 20, Decimal("190000.00")),
            (catalogos["clavos"], 20, Decimal("24000.00")),
        ]
        [correo] = mail.outbox
        assert correo.to == ["ventas@perez.com.ar"]
        assert correo.subject == "Pedido de mercancía PED-00000001"
        assert lineas(correo) == [
            "Hola Distribuidora Pérez S.R.L.:",
            "Gama le realiza el siguiente pedido:",
            "LT-01 Martillo carpintero: 20 unidades a $ 9.500,00 = $ 190.000,00",
            "LT-02 Caja de clavos 2 pulgadas: 20 unidades a $ 1.200,00 = $ 24.000,00",
            "Total: $ 214.000,00",
            "-Gama",
        ]

    def test_el_codigo_sigue_al_mas_alto(self, catalogos, gerente, envio):
        """[CP-1872]"""
        martillo = [(catalogos["martillo"], 20, Decimal("190000.00"))]
        guardar_pedido(catalogos["perez"], gerente, martillo, numero=1)
        guardar_pedido(catalogos["perez"], gerente, martillo, numero=3)

        pedido = Pedido.realizar(
            gerente, catalogos["perez"], [(catalogos["filas"]["LT-01"], 5, Decimal("9500.00"))]
        )

        assert pedido.cod_pedido == "PED-00000004"

    @pytest.mark.parametrize(
        "proveedor, pedidos_filas, mensaje",
        [
            ("gomez", [("G-1", 20, "9000.00")], "El proveedor no existe."),
            ("perez", [], "Debe ingresar la cantidad de al menos un producto."),
            ("perez", [("LH-9", 20, "9800.00")], CATALOGO_CAMBIO),
            ("perez", [("LT-04", 20, "300.00")], CATALOGO_CAMBIO),
            ("perez", [("LT-05", 20, "800.00")], CATALOGO_CAMBIO),
            ("perez", [("LT-03", 20, "0.00")], CATALOGO_CAMBIO),
            ("perez", [("LT-01", 20, "9000.00")], CATALOGO_CAMBIO),
            ("perez", [("LT-01", 0, "9500.00")], "La cantidad debe ser al menos 1."),
        ],
        ids=[
            "proveedor-de-baja",
            "sin-productos",
            "fila-de-otro-proveedor",
            "fila-sin-vincular",
            "producto-de-baja",
            "precio-cero",
            "precio-distinto",
            "cantidad-cero",
        ],
    )
    def test_lo_que_no_se_registra(
        self, catalogos, gerente, envio, proveedor, pedidos_filas, mensaje
    ):
        """[CP-1873]"""
        ternas = [
            (catalogos["filas"][codigo], cantidad, Decimal(precio))
            for codigo, cantidad, precio in pedidos_filas
        ]
        with pytest.raises(ValidationError) as rechazo:
            Pedido.realizar(gerente, catalogos[proveedor], ternas)

        assert mensaje in rechazo.value.messages
        assert nada_registrado()
        assert mail.outbox == []

    def test_si_el_correo_falla_no_queda_nada(self, catalogos, gerente, envio):
        """[CP-1874]"""
        ternas = [(catalogos["filas"]["LT-01"], 20, Decimal("9500.00"))]
        envio.FALLAN = {"ventas@perez.com.ar"}
        with pytest.raises(Exception) as falla:
            Pedido.realizar(gerente, catalogos["perez"], ternas)

        assert not isinstance(falla.value, ValidationError)
        assert nada_registrado()

        envio.FALLAN = set()
        assert Pedido.realizar(gerente, catalogos["perez"], ternas).cod_pedido == "PED-00000001"


class TestLasFilasParaPedir:
    def test_las_filas_que_se_pueden_pedir(self, catalogos):
        """[CP-1892]"""
        filas = catalogos["filas"]

        # No LT-03 (precio 0), LT-04 y S-1 (sin vincular), LT-05 (producto dado
        # de baja) ni G-1 (proveedor dado de baja).
        assert set(ItemCatalogoPrecios.datos_para_pedido()) == {
            filas["LT-01"],
            filas["LT-02"],
            filas["LH-9"],
        }


# ############################################################################
# 8. REALIZAR UN PEDIDO DESDE UNA CONSULTA — CU-34 secuencia alternativa 3,
#    CU-101, RF-23, D-1030, D-1031
# ############################################################################

NO_RESPONDIDA = "Ya no se puede realizar un pedido de esta consulta: su estado ya no es respondida."
SIN_OFERTA = "Ese proveedor no tiene productos disponibles en esta consulta."


def estado_de(consulta):
    consulta.refresh_from_db()
    return consulta.estado


class TestRealizarDesdeUnaConsulta:
    def test_realizar_un_pedido_desde_la_consulta(self, consultas, gerente, envio):
        """[CP-1923]"""
        with freeze_time(AHORA):
            pedido = Pedido.realizar_desde_consulta(gerente, consultas["respuestas"]["perez"], [])

        pedido.refresh_from_db()
        assert (
            pedido.cod_pedido,
            pedido.usuario,
            pedido.es_automatico,
            pedido.proveedor,
            pedido.estado_pedido,
            pedido.fecha_hora_creacion,
            pedido.consulta,
        ) == (
            "PED-00000001",
            gerente,
            False,
            consultas["perez"],
            "Pendiente",
            AHORA,
            consultas["primera"],
        )
        # Solo los que Pérez ofreció: CLV001 no estaba disponible.
        assert [
            (item.producto, item.cantidad, item.precio_total_compra)
            for item in pedido.items.order_by("pk")
        ] == [
            (consultas["martillo"], 20, Decimal("28000.00")),
            (consultas["pintura"], 3, Decimal("6000.00")),
        ]
        assert estado_de(consultas["primera"]) == "Finalizada"
        [correo] = mail.outbox
        assert correo.to == ["ventas@perez.com.ar"]
        assert correo.subject == "Pedido de mercancía PED-00000001"
        assert lineas(correo) == [
            "Hola Distribuidora Pérez S.R.L.:",
            "Gama le realiza el siguiente pedido:",
            "LT-01 Martillo carpintero: 20 unidades a $ 1.400,00 = $ 28.000,00",
            "LT-03 Pintura látex: 3 unidades a $ 2.000,00 = $ 6.000,00",
            "Total: $ 34.000,00",
            "Según su respuesta a la consulta CON-00000001.",
            "-Gama",
        ]
        # El código del inventario no va nunca (D-1031).
        assert "MAR001" not in correo.body and "PIN001" not in correo.body

    def test_productos_vinculados_y_sin_vincular(self, consultas, gerente, envio):
        """[CP-1924]"""
        pedido = Pedido.realizar_desde_consulta(gerente, consultas["respuestas"]["lopez"], [])

        assert [
            (item.producto, item.cantidad, item.precio_total_compra)
            for item in pedido.items.order_by("pk")
        ] == [
            (consultas["martillo"], 20, Decimal("30000.00")),
            (consultas["clavos"], 5, Decimal("6500.00")),
        ]
        [correo] = mail.outbox
        assert correo.to == ["contacto@lopez.com"]
        assert lineas(correo)[2:5] == [
            "LH-9 Martillo carpintero: 20 unidades a $ 1.500,00 = $ 30.000,00",
            "Caja de clavos 2 pulgadas: 5 unidades a $ 1.300,00 = $ 6.500,00",
            "Total: $ 36.500,00",
        ]
        assert "MAR001" not in correo.body and "CLV001" not in correo.body

    def test_con_productos_agregados_del_catalogo(self, consultas, gerente, envio):
        """[CP-1925]"""
        agregados = [(consultas["filas"]["LT-02"], 10, Decimal("1200.00"))]

        pedido = Pedido.realizar_desde_consulta(
            gerente, consultas["respuestas"]["perez"], agregados
        )

        assert [
            (item.producto, item.cantidad, item.precio_total_compra)
            for item in pedido.items.order_by("pk")
        ] == [
            (consultas["martillo"], 20, Decimal("28000.00")),
            (consultas["pintura"], 3, Decimal("6000.00")),
            (consultas["clavos"], 10, Decimal("12000.00")),
        ]
        [correo] = mail.outbox
        assert lineas(correo)[2:6] == [
            "LT-01 Martillo carpintero: 20 unidades a $ 1.400,00 = $ 28.000,00",
            "LT-03 Pintura látex: 3 unidades a $ 2.000,00 = $ 6.000,00",
            "LT-02 Caja de clavos 2 pulgadas: 10 unidades a $ 1.200,00 = $ 12.000,00",
            "Total: $ 46.000,00",
        ]

    @pytest.mark.parametrize(
        "codigo, precio, mensaje",
        [
            ("LT-01", "9500.00", "El producto ya está en la lista."),
            ("LH-9", "9800.00", CATALOGO_CAMBIO),
            ("LT-02", "1100.00", CATALOGO_CAMBIO),
            ("LT-04", "300.00", CATALOGO_CAMBIO),
        ],
        ids=["de-la-consulta", "de-otro-proveedor", "otro-precio", "sin-vincular"],
    )
    def test_lo_que_no_se_puede_agregar(self, consultas, gerente, envio, codigo, precio, mensaje):
        """[CP-1926]"""
        agregados = [(consultas["filas"][codigo], 1, Decimal(precio))]

        with pytest.raises(ValidationError) as rechazo:
            Pedido.realizar_desde_consulta(gerente, consultas["respuestas"]["perez"], agregados)

        assert mensaje in rechazo.value.messages
        assert nada_registrado()
        assert estado_de(consultas["primera"]) == "Respondida"
        assert mail.outbox == []

    def test_la_consulta_ya_no_esta_respondida(self, consultas, gerente, envio):
        """[CP-1927]"""
        respuestas = consultas["respuestas"]
        Pedido.realizar_desde_consulta(gerente, respuestas["perez"], [])

        for respuesta in (respuestas["lopez"], respuestas["perez_segunda"]):
            with pytest.raises(ValidationError) as rechazo:
                Pedido.realizar_desde_consulta(gerente, respuesta, [])
            assert rechazo.value.messages == [NO_RESPONDIDA]

        assert list(Pedido.objects.values_list("cod_pedido", "proveedor")) == [
            ("PED-00000001", consultas["perez"].pk)
        ]
        assert len(mail.outbox) == 1

    def test_una_respuesta_sin_oferta(self, consultas, gerente, envio):
        """[CP-1928]"""
        with pytest.raises(ValidationError) as rechazo:
            Pedido.realizar_desde_consulta(gerente, consultas["respuestas"]["sosa"], [])

        assert rechazo.value.messages == [SIN_OFERTA]
        assert nada_registrado()
        assert estado_de(consultas["primera"]) == "Respondida"
        assert mail.outbox == []

    def test_si_el_correo_falla_no_queda_nada(self, consultas, gerente, envio):
        """[CP-1929]"""
        envio.FALLAN = {"ventas@perez.com.ar"}

        # La falla del servidor de correo llega hasta quien realiza el pedido.
        with pytest.raises(SMTPException):
            Pedido.realizar_desde_consulta(gerente, consultas["respuestas"]["perez"], [])

        assert nada_registrado()
        assert estado_de(consultas["primera"]) == "Respondida"


# ############################################################################
# 9. EL PEDIDO AUTOMÁTICO — CU-102, CU-34 secuencia alternativa 2, D-1040 a
#    D-1042
# ############################################################################

PEDIDO_AUTOMATICO = "Pedido de reposición automática"


@pytest.fixture
def anuncios():
    """Oyente de prueba en el anuncio de operaciones."""
    from apps.comun.operaciones import operacion_realizada

    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def automatica_respondida(catalogos):
    """
    CON-00000001, automática, Respondida, a Pérez y López, con 50 MAR001
    (reposición 50): Pérez respondió 1400,00 y López 1500,00.
    """
    from apps.proveedores.tests.test_models import consulta_a, responde

    martillo = catalogos["martillo"]
    ProductoEmpaquetado.objects.filter(pk=martillo.pk).update(cant_reposicion=50)
    consulta = consulta_a(
        None, [catalogos["perez"], catalogos["lopez"]], [(martillo, 50)], automatica=True
    )
    responde(consulta, catalogos["perez"], {"MAR001": Decimal("1400.00")})
    responde(consulta, catalogos["lopez"], {"MAR001": Decimal("1500.00")})
    Consulta.objects.filter(pk=consulta.pk).update(estado="Respondida")
    mail.outbox.clear()
    return {
        **catalogos,
        "consulta": Consulta.objects.get(pk=consulta.pk),
        "de_perez": consulta.respuestas.get(proveedor=catalogos["perez"]),
    }


def automaticos(anuncios):
    """Los anuncios del pedido automático: (detalle, éxito)."""
    return [(a["detalle"], a["exito"]) for a in anuncios if a["operacion"] == PEDIDO_AUTOMATICO]


class TestElPedidoAutomatico:
    def test_el_pedido_sin_usuario_es_automatico(self, automatica_respondida, envio):
        """[CP-1948]"""
        datos = automatica_respondida
        with freeze_time(AHORA):
            pedido = Pedido.realizar_desde_consulta(None, datos["de_perez"], [])

        pedido.refresh_from_db()
        assert (
            pedido.cod_pedido,
            pedido.estado_pedido,
            pedido.es_automatico,
            pedido.usuario,
            pedido.proveedor,
            pedido.consulta,
        ) == ("PED-00000001", "Pendiente", True, None, datos["perez"], datos["consulta"])
        assert [
            (item.producto, item.cantidad, item.precio_total_compra) for item in pedido.items.all()
        ] == [(datos["martillo"], 50, Decimal("70000.00"))]
        datos["consulta"].refresh_from_db()
        assert datos["consulta"].estado == "Finalizada"
        [correo] = mail.outbox
        assert correo.to == ["ventas@perez.com.ar"]
        assert correo.subject == "Pedido de mercancía PED-00000001"
        assert lineas(correo)[2:5] == [
            "LT-01 Martillo carpintero: 50 unidades a $ 1.400,00 = $ 70.000,00",
            "Total: $ 70.000,00",
            "Según su respuesta a la consulta CON-00000001.",
        ]

    def test_la_tarea_pide_a_la_mejor_oferta(self, automatica_respondida, envio, anuncios):
        """[CP-1949]"""
        from apps.pedidos.tasks import realizar_pedido_automatico

        datos = automatica_respondida
        realizar_pedido_automatico(datos["consulta"].pk)

        pedido = Pedido.objects.get()
        assert (pedido.es_automatico, pedido.proveedor) == (True, datos["perez"])
        assert [(i.producto, i.cantidad) for i in pedido.items.all()] == [(datos["martillo"], 50)]
        datos["consulta"].refresh_from_db()
        assert datos["consulta"].estado == "Finalizada"
        assert [c.to for c in mail.outbox] == [["ventas@perez.com.ar"]]
        assert automaticos(anuncios) == [
            (
                "PED-00000001 a Distribuidora Pérez S.R.L.: Martillo carpintero (MAR001), "
                "50 unidades (consulta CON-00000001)",
                True,
            )
        ]

    def test_el_correo_del_pedido_automatico_no_sale(self, automatica_respondida, envio, anuncios):
        """[CP-1950]"""
        from apps.pedidos.tasks import realizar_pedido_automatico

        datos = automatica_respondida
        envio.FALLAN = {"ventas@perez.com.ar"}

        realizar_pedido_automatico(datos["consulta"].pk)

        assert nada_registrado()
        datos["consulta"].refresh_from_db()
        assert datos["consulta"].estado == "Respondida"
        assert automaticos(anuncios) == [
            (
                "No se pudo enviar el correo a Distribuidora Pérez S.R.L.: realice el pedido "
                "desde la consulta CON-00000001.",
                False,
            )
        ]
