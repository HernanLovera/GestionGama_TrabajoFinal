"""
Pruebas del modelo del módulo de Ventas — Gestión Gama.

Pruebas unitarias del modelo (paso 1 del plan): que cada tabla guarde sus datos,
los datos obligatorios, los largos máximos, las opciones, los valores válidos,
que los importes cuadren entre sí, el formato y la unicidad de los códigos, los
borrados y el código siguiente.

Fuentes: CU-76, CU-77, CU-79, CU-80, CU-81 y CU-100; los contratos CO-84 a
CO-88; RF-12 y RF-13; RNF-09; el modelo relacional (Venta, ItemVenta, Reserva,
ItemReserva, HistorialDescuento) y las decisiones del autor D-293 a D-327.

"Validar" es la validación completa del modelo (full_clean): los errores se
verifican por el dato en el que se informan, no por su texto. "Guardar sin
validar" escribe directamente en la base, para verificar sus restricciones:
cada valor que la validación rechaza también lo rechaza la base, y los valores
válidos límite también los acepta.
"""

from datetime import date
from decimal import Decimal

import pytest
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from django.db.models import ProtectedError

from apps.descuentos.models import DescPorExpiracion
from apps.ventas.models import (
    HistorialDescuento,
    ItemReserva,
    ItemVenta,
    Reserva,
    Venta,
    siguiente_codigo,
)

from .conftest import datos_item, datos_reserva, datos_venta, momento

# Una venta anulada conserva su ganancia y tiene su fecha de anulación (D-1052,
# D-1053). Con "Otro", la pérdida por anulación es el costo de la mercadería de
# la venta de datos_venta: 900 − 200 = 700.
ANULADA = {"estado": "Anulada", "fecha_hora_anulacion": momento(28, 10)}
ANULADA_OTRO = {**ANULADA, "razon_anulacion": "Otro", "perdida_anulacion": Decimal("700.00")}

# Importes de la reserva que cumplen total = subtotal − descuento (D-399), para
# que cada valor inválido lo rechace la regla que se prueba y no otra.
NEGATIVO = {
    "subtotal": Decimal("0.00"),
    "descuento_total": Decimal("0.01"),
    "precio_total": Decimal("-0.01"),
}
EN_CERO = {
    "subtotal": Decimal("0.00"),
    "descuento_total": Decimal("0.00"),
    "precio_total": Decimal("0.00"),
}
SUBTOTAL_NEGATIVO = {
    "subtotal": Decimal("-0.01"),
    "descuento_total": Decimal("0.00"),
    "precio_total": Decimal("-0.01"),
}
DESCUENTO_NEGATIVO = {
    "subtotal": Decimal("1000.00"),
    "descuento_total": Decimal("-0.01"),
    "precio_total": Decimal("1000.01"),
}


def campos_con_error(instancia):
    """Valida la instancia, que debe rechazarse, y devuelve los datos con error."""
    with pytest.raises(ValidationError) as error:
        instancia.full_clean()
    return set(error.value.message_dict)


def sin_errores(instancia):
    """Valida la instancia, que debe aceptarse."""
    instancia.full_clean()


def rechaza_la_base(instancia):
    """Guarda la instancia sin validar: la base debe rechazarla."""
    with pytest.raises(IntegrityError), transaction.atomic():
        instancia.save()


def acepta_la_base(instancia):
    """Guarda la instancia sin validar: la base debe aceptarla."""
    instancia.save()
    assert type(instancia).objects.filter(pk=instancia.pk).exists()


def a_100(cantidad):
    """Cantidad, subtotal y precio total de un item sin descuento a 100,00 la unidad."""
    cantidad = Decimal(cantidad)
    importe = (cantidad * 100).quantize(Decimal("0.01"))
    return {"cantidad": cantidad, "sub_total": importe, "precio_total": importe}


def datos_entrada(descuento, venta, **cambios):
    """Datos válidos de una entrada del historial: "Verano", 20 %, 10 unidades de TOR001."""
    datos = {
        "descuento": descuento,
        "venta": venta,
        "nombre_descuento": "Verano",
        "fecha_hora_registro": momento(26, 10, 30),
        "tipo_descuento": "Plazo",
        "nombre_producto": "Tornillo 6 mm",
        "cod_producto": "TOR001",
        "porcentaje_desc": 20,
        "cant_vendida": Decimal("10"),
    }
    datos.update(cambios)
    return datos


@pytest.fixture(params=[ItemVenta, ItemReserva], ids=["venta", "reserva"])
def nuevo_item(request, venta, reserva):
    """
    Arma, sin guardarlo, un item válido del producto: de la venta
    VTA-00000001 o de la reserva RVA-00000001. Cada prueba que lo usa corre dos
    veces, una con cada item. `nuevo_item.padre` es el nombre del dato que
    lo une a su venta o a su reserva.
    """
    padre = {"venta": venta} if request.param is ItemVenta else {"reserva": reserva}

    def armar_item(producto, /, **cambios):
        return request.param(**{**padre, **datos_item(producto), **cambios})

    armar_item.padre = next(iter(padre))
    return armar_item


def armar(request, nuevo_item, producto, descuento, cambios):
    """
    Arma el item con el producto y el descuento indicados por el nombre de su
    fixture. Un item de reserva con un descuento por expiración lleva la fecha
    del lote del que salen sus unidades (D-480).
    """
    descuento = request.getfixturevalue(descuento) if descuento else None
    if nuevo_item.padre == "reserva" and isinstance(descuento, DescPorExpiracion):
        cambios = {"fecha_expiracion_lote": date(2026, 10, 30), **cambios}
    return nuevo_item(request.getfixturevalue(producto), descuento=descuento, **cambios)


# ############################################################################
# 1. VENTA — MR Venta, D-293 a D-302, D-305, D-307, D-309, D-314, D-315,
#    D-317, D-319, D-324, D-325
# ############################################################################


class TestVenta:
    def test_guarda_sus_datos(self, cajero):
        """[CP-558]"""
        Venta.objects.create(**datos_venta(cajero, comentario="Paga con billete grande"))

        venta = Venta.objects.get(cod_venta="VTA-00000001")
        assert venta.usuario == cajero
        assert venta.cliente is None
        assert venta.reserva is None
        assert venta.fecha_hora == momento(26, 10, 30)
        assert venta.metodo_de_pago == "Efectivo"
        assert venta.subtotal == Decimal("1000.00")
        assert venta.descuento_total == Decimal("100.00")
        assert venta.precio_total == Decimal("900.00")
        assert venta.ganancia == Decimal("200.00")
        assert venta.perdida == Decimal("0.00")
        assert venta.estado == "Exitosa"
        assert venta.comentario == "Paga con billete grande"
        assert not venta.razon_anulacion
        assert not venta.notas_anulacion

    def test_con_cliente(self, cajero, cliente):
        """[CP-559]"""
        Venta.objects.create(**datos_venta(cajero, cliente=cliente))

        assert Venta.objects.get(cod_venta="VTA-00000001").cliente == cliente

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"cod_venta": ""}, "cod_venta"),
            ({"usuario": None}, "usuario"),
            ({"fecha_hora": None}, "fecha_hora"),
            ({"metodo_de_pago": ""}, "metodo_de_pago"),
            ({"estado": ""}, "estado"),
            ({"subtotal": None}, "subtotal"),
            ({"descuento_total": None}, "descuento_total"),
            ({"precio_total": None}, "precio_total"),
            ({"ganancia": None}, "ganancia"),
            ({"perdida": None}, "perdida"),
            ({"cod_venta": "V" * 31}, "cod_venta"),
            ({"comentario": "x" * 201}, "comentario"),
            ({**ANULADA_OTRO, "notas_anulacion": "x" * 201}, "notas_anulacion"),
        ],
    )
    def test_datos_obligatorios_y_largos(self, cajero, cambios, campo):
        """[CP-560] pasos 1 a 13"""
        assert campo in campos_con_error(Venta(**{**datos_venta(cajero), **cambios}))
        assert not Venta.objects.exists()

    def test_comentario_de_200(self, cajero):
        """[CP-560] paso 14"""
        sin_errores(Venta(**datos_venta(cajero, comentario="x" * 200)))

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"metodo_de_pago": "Tarjeta"}, "metodo_de_pago"),
            ({"estado": "Pendiente"}, "estado"),
            ({**ANULADA_OTRO, "razon_anulacion": "Reembolso"}, "razon_anulacion"),
        ],
    )
    def test_opciones_invalidas(self, cajero, cambios, campo):
        """[CP-561] pasos 1 a 3"""
        assert campo in campos_con_error(Venta(**datos_venta(cajero, **cambios)))

    def test_opciones_validas(self, cajero):
        """[CP-561] pasos 4 y 5"""
        for metodo in ("Mercado Pago", "Efectivo"):
            sin_errores(Venta(**datos_venta(cajero, metodo_de_pago=metodo)))
        sin_errores(Venta(**datos_venta(cajero, **ANULADA, razon_anulacion="Devolución")))
        for razon in ("Mercadería defectuosa", "Otro"):
            sin_errores(Venta(**datos_venta(cajero, **{**ANULADA_OTRO, "razon_anulacion": razon})))

    @pytest.mark.parametrize(
        "campo", ["subtotal", "descuento_total", "precio_total", "ganancia", "perdida"]
    )
    def test_importe_negativo(self, cajero, campo):
        """[CP-562] pasos 1 y 2"""
        venta = Venta(**datos_venta(cajero, **{campo: Decimal("-0.01")}))
        assert campo in campos_con_error(venta)

    @pytest.mark.parametrize(
        "cambios",
        [
            {
                "subtotal": Decimal("-0.01"),
                "descuento_total": Decimal("0.00"),
                "precio_total": Decimal("-0.01"),
            },
            {"descuento_total": Decimal("-0.01"), "precio_total": Decimal("1000.01")},
            {
                "subtotal": Decimal("100.00"),
                "descuento_total": Decimal("100.01"),
                "precio_total": Decimal("-0.01"),
            },
            {"ganancia": Decimal("-0.01")},
            {"ganancia": Decimal("0.00"), "perdida": Decimal("-0.01")},
        ],
        ids=["subtotal", "descuento_total", "precio_total", "ganancia", "perdida"],
    )
    def test_importe_negativo_en_la_base(self, cajero, cambios):
        """[CP-562] paso 3"""
        rechaza_la_base(Venta(**datos_venta(cajero, **cambios)))

    def test_importes_en_cero(self, cajero):
        """[CP-562] pasos 4 y 5"""
        campos = ["subtotal", "descuento_total", "precio_total", "ganancia", "perdida"]
        en_cero = dict.fromkeys(campos, Decimal("0.00"))
        sin_errores(Venta(**datos_venta(cajero, **en_cero)))
        acepta_la_base(Venta(**datos_venta(cajero, **en_cero)))

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            (ANULADA, "razon_anulacion"),
            ({**ANULADA, "razon_anulacion": ""}, "razon_anulacion"),
            ({"razon_anulacion": "Otro"}, "razon_anulacion"),
            ({"notas_anulacion": "Se rompió al llegar"}, "notas_anulacion"),
        ],
        ids=["anulada_sin_razon", "anulada_razon_vacia", "exitosa_con_razon", "exitosa_con_notas"],
    )
    def test_razon_y_notas_segun_el_estado(self, cajero, cambios, campo):
        """[CP-563] pasos 1 a 4"""
        assert campo in campos_con_error(Venta(**datos_venta(cajero, **cambios)))

    @pytest.mark.parametrize(
        "cambios",
        [
            ANULADA,
            {**ANULADA, "razon_anulacion": ""},
            {"razon_anulacion": "Otro"},
            {"notas_anulacion": "Se rompió al llegar"},
        ],
        ids=["anulada_sin_razon", "anulada_razon_vacia", "exitosa_con_razon", "exitosa_con_notas"],
    )
    def test_razon_y_notas_en_la_base(self, cajero, cambios):
        """[CP-563] pasos 5 a 8"""
        rechaza_la_base(Venta(**datos_venta(cajero, **cambios)))

    @pytest.mark.parametrize(
        "cambios",
        [
            {**ANULADA, "razon_anulacion": "Devolución"},
            {
                **ANULADA_OTRO,
                "notas_anulacion": "Se rompió al llegar",
                "comentario": "Cliente frecuente",
            },
            {"comentario": "Cliente frecuente"},
        ],
        ids=["devolucion_sin_notas", "otro_con_notas_y_comentario", "exitosa_con_comentario"],
    )
    def test_razon_notas_y_comentario_validos(self, cajero, cambios):
        """[CP-563] pasos 9 a 11"""
        sin_errores(Venta(**datos_venta(cajero, **cambios)))
        acepta_la_base(Venta(**datos_venta(cajero, **cambios)))

    def test_codigo_unico(self, cajero):
        """[CP-564]"""
        Venta.objects.create(**datos_venta(cajero))

        rechaza_la_base(Venta(**datos_venta(cajero)))
        assert Venta.objects.count() == 1

    def test_una_venta_por_reserva(self, cajero, reserva):
        """[CP-565]"""
        Venta.objects.create(**datos_venta(cajero, reserva=reserva))

        rechaza_la_base(Venta(**datos_venta(cajero, cod_venta="VTA-00000002", reserva=reserva)))
        Venta.objects.create(**datos_venta(cajero, cod_venta="VTA-00000003"))
        Venta.objects.create(**datos_venta(cajero, cod_venta="VTA-00000004"))
        assert Venta.objects.filter(reserva__isnull=True).count() == 2

    @pytest.mark.parametrize(
        "precio_total", ["5000.00", "899.99", "1000.00"], ids=["5000", "899,99", "sin_restar"]
    )
    def test_total_distinto_de_subtotal_menos_descuento(self, cajero, precio_total):
        """[CP-586] pasos 1 a 6"""
        datos = datos_venta(cajero, precio_total=Decimal(precio_total))
        assert campos_con_error(Venta(**datos)) == {"precio_total"}
        rechaza_la_base(Venta(**datos))

    def test_total_igual_a_subtotal_menos_descuento(self, cajero):
        """[CP-586] pasos 7 y 8"""
        sin_errores(Venta(**datos_venta(cajero)))
        acepta_la_base(Venta(**datos_venta(cajero)))

    def test_ganancia_y_perdida_invalidas(self, cajero):
        """[CP-587] pasos 1 y 2"""
        cambios = {"ganancia": Decimal("200.00"), "perdida": Decimal("300.00")}
        assert campos_con_error(Venta(**datos_venta(cajero, **cambios))) == {"perdida"}
        rechaza_la_base(Venta(**datos_venta(cajero, **cambios)))

    @pytest.mark.parametrize(
        "cambios",
        [
            {"ganancia": Decimal("0.00"), "perdida": Decimal("300.00")},
            {"ganancia": Decimal("200.00"), "perdida": Decimal("0.00")},
            {**ANULADA, "razon_anulacion": "Devolución"},
            {**ANULADA_OTRO, "razon_anulacion": "Mercadería defectuosa"},
            {
                **ANULADA_OTRO,
                "ganancia": Decimal("0.00"),
                "perdida": Decimal("300.00"),
                "perdida_anulacion": Decimal("1200.00"),
            },
        ],
        ids=["exitosa_con_perdida", "exitosa_con_ganancia", "devolucion", "defectuosa", "otro"],
    )
    def test_ganancia_y_perdida_validas(self, cajero, cambios):
        """[CP-587] pasos 3 a 7"""
        sin_errores(Venta(**datos_venta(cajero, **cambios)))
        acepta_la_base(Venta(**datos_venta(cajero, **cambios)))


# ############################################################################
# 2. CÓDIGOS — D-300, D-315, D-326
# ############################################################################


class TestCodigoSiguiente:
    def test_primer_codigo(self, db):
        """[CP-567] pasos 3 y 4"""
        assert siguiente_codigo(Venta, "VTA") == "VTA-00000001"
        assert siguiente_codigo(Reserva, "RVA") == "RVA-00000001"

    def test_el_mas_alto_mas_uno(self, cajero, reserva):
        """[CP-567]"""
        Venta.objects.create(**datos_venta(cajero, fecha_hora=momento(26, 10)))
        Venta.objects.create(
            **datos_venta(
                cajero, cod_venta="VTA-00000002", fecha_hora=momento(26, 11), **ANULADA_OTRO
            )
        )
        Venta.objects.create(
            **datos_venta(cajero, cod_venta="VTA-00000004", fecha_hora=momento(25, 9))
        )

        assert siguiente_codigo(Venta, "VTA") == "VTA-00000005"
        assert siguiente_codigo(Reserva, "RVA") == "RVA-00000002"


class TestFormatoDeLosCodigos:
    @pytest.mark.parametrize(
        "codigo",
        [
            "hola",
            "VTA-1",
            "VTA-000000001",
            "VTA-0000000A",
            "vta-00000001",
            "RVA-00000001",
            " VTA-00000001",
            "VTA-00000001\n",
        ],
    )
    def test_codigo_de_venta_invalido(self, cajero, codigo):
        """[CP-582] pasos 1 y 2"""
        assert campos_con_error(Venta(**datos_venta(cajero, cod_venta=codigo))) == {"cod_venta"}
        rechaza_la_base(Venta(**datos_venta(cajero, cod_venta=codigo)))

    @pytest.mark.parametrize("codigo", ["hola", "RVA-0000001", "VTA-00000001", "RVA-00000001\n"])
    def test_codigo_de_reserva_invalido(self, cliente, codigo):
        """[CP-582] pasos 3 y 4"""
        reserva = Reserva(**datos_reserva(cliente, cod_reserva=codigo))
        assert campos_con_error(reserva) == {"cod_reserva"}
        rechaza_la_base(Reserva(**datos_reserva(cliente, cod_reserva=codigo)))

    @pytest.mark.parametrize("codigo", ["VTA-00000001", "VTA-99999999"])
    def test_codigo_de_venta_valido(self, cajero, codigo):
        """[CP-582] paso 5"""
        sin_errores(Venta(**datos_venta(cajero, cod_venta=codigo)))
        acepta_la_base(Venta(**datos_venta(cajero, cod_venta=codigo)))

    @pytest.mark.parametrize("codigo", ["RVA-00000001", "RVA-99999999"])
    def test_codigo_de_reserva_valido(self, cliente, codigo):
        """[CP-582] paso 6"""
        sin_errores(Reserva(**datos_reserva(cliente, cod_reserva=codigo)))
        acepta_la_base(Reserva(**datos_reserva(cliente, cod_reserva=codigo)))


# ############################################################################
# 3. ITEM DE LA VENTA — MR ItemVenta, D-293, D-296, D-301, D-320
# ############################################################################


class TestItemDeVenta:
    def test_guarda_sus_datos(self, item_con_verano, venta, tornillo, verano):
        """[CP-568] pasos 1 y 2"""
        item = ItemVenta.objects.get(pk=item_con_verano.pk)
        assert item.venta == venta
        assert item.producto.pk == tornillo.pk
        assert item.descuento.pk == verano.pk
        assert item.cantidad == Decimal("10")
        assert item.precio_unit == Decimal("100.00")
        assert item.porcentaje_desc == 20
        assert item.sub_total == Decimal("1000.00")
        assert item.descuento_monto == Decimal("200.00")
        assert item.precio_total == Decimal("800.00")
        assert item.nombre_producto == "Tornillo 6 mm"
        assert item.cod_producto == "TOR001"
        assert item.tipo_producto == "Empaquetado"
        assert list(venta.items.all()) == [item]

    def test_nombre_de_100(self, venta, tornillo):
        """[CP-568] paso 3"""
        sin_errores(ItemVenta(venta=venta, **datos_item(tornillo, nombre_producto="x" * 100)))

    def test_un_item_de_venta_por_item_de_reserva(self, venta, tornillo, item_de_reserva):
        """[CP-573]"""
        ItemVenta.objects.create(venta=venta, item_reserva=item_de_reserva, **datos_item(tornillo))

        rechaza_la_base(
            ItemVenta(venta=venta, item_reserva=item_de_reserva, **datos_item(tornillo))
        )
        ItemVenta.objects.create(venta=venta, **datos_item(tornillo))
        ItemVenta.objects.create(venta=venta, **datos_item(tornillo))
        assert ItemVenta.objects.filter(item_reserva__isnull=True).count() == 2

    def test_borrados(self, item_con_verano, venta, cajero, cliente, reserva, tornillo, verano):
        """[CP-574]"""
        Venta.objects.create(
            **datos_venta(cajero, cod_venta="VTA-00000002", cliente=cliente, reserva=reserva)
        )

        for protegido in (tornillo, cajero, verano, cliente, reserva):
            with pytest.raises(ProtectedError), transaction.atomic():
                protegido.delete()
        assert ItemVenta.objects.count() == 1

        venta.delete()
        assert not Venta.objects.filter(cod_venta="VTA-00000001").exists()
        assert not ItemVenta.objects.exists()

    def test_no_se_borra_el_cliente_de_una_venta(self, cajero, cliente):
        """[CP-589] paso 1"""
        Venta.objects.create(**datos_venta(cajero, cliente=cliente))

        with pytest.raises(ProtectedError), transaction.atomic():
            cliente.delete()
        assert Venta.objects.get(cod_venta="VTA-00000001").cliente == cliente

    def test_no_se_borra_el_item_de_reserva_de_un_item_de_venta(
        self, venta, tornillo, item_de_reserva
    ):
        """[CP-589] paso 2"""
        ItemVenta.objects.create(venta=venta, item_reserva=item_de_reserva, **datos_item(tornillo))

        with pytest.raises(ProtectedError), transaction.atomic():
            item_de_reserva.delete()
        assert ItemVenta.objects.get(venta=venta).item_reserva == item_de_reserva


# ############################################################################
# 4. RESERVA Y SU ITEM — MR Reserva, ItemReserva, D-299, D-311, D-314,
#    D-317, D-320, D-399
# ############################################################################


class TestReserva:
    def test_guarda_sus_datos(self, reserva, cliente):
        """[CP-575]"""
        guardada = Reserva.objects.get(cod_reserva="RVA-00000001")
        assert guardada.cliente == cliente
        assert guardada.fecha_hora_reservado == momento(26, 9)
        assert guardada.subtotal == Decimal("1000.00")
        assert guardada.descuento_total == Decimal("200.00")
        assert guardada.precio_total == Decimal("800.00")
        assert guardada.estado == "Pendiente"
        campos = {campo.name for campo in Reserva._meta.get_fields()}
        assert not {"ganancia", "perdida"} & campos

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"cliente": None}, "cliente"),
            ({"cod_reserva": ""}, "cod_reserva"),
            ({"fecha_hora_reservado": None}, "fecha_hora_reservado"),
            ({"precio_total": None}, "precio_total"),
            ({"estado": ""}, "estado"),
            ({"estado": "Exitosa"}, "estado"),
            (NEGATIVO, "precio_total"),
        ],
    )
    def test_datos_y_opciones_invalidos(self, cliente, cambios, campo):
        """[CP-576] pasos 1 a 7"""
        assert campo in campos_con_error(Reserva(**{**datos_reserva(cliente), **cambios}))

    def test_precio_negativo_en_la_base(self, cliente):
        """[CP-576] paso 8"""
        rechaza_la_base(Reserva(**datos_reserva(cliente, **NEGATIVO)))

    def test_codigo_unico(self, reserva, cliente):
        """[CP-576] paso 9"""
        rechaza_la_base(Reserva(**datos_reserva(cliente)))
        assert Reserva.objects.count() == 1

    def test_estados_validos(self, cliente):
        """[CP-576] paso 10"""
        for estado in ("Pendiente", "Confirmada", "Anulada"):
            sin_errores(Reserva(**datos_reserva(cliente, estado=estado)))

    def test_precio_cero(self, cliente):
        """[CP-576] paso 11"""
        sin_errores(Reserva(**datos_reserva(cliente, **EN_CERO)))
        acepta_la_base(Reserva(**datos_reserva(cliente, **EN_CERO)))

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"subtotal": None}, "subtotal"),
            ({"descuento_total": None}, "descuento_total"),
            (SUBTOTAL_NEGATIVO, "subtotal"),
            (DESCUENTO_NEGATIVO, "descuento_total"),
        ],
        ids=["sin_subtotal", "sin_descuento", "subtotal_negativo", "descuento_negativo"],
    )
    def test_subtotal_y_descuento_invalidos(self, cliente, cambios, campo):
        """[CP-777] pasos 1 a 4"""
        assert campo in campos_con_error(Reserva(**datos_reserva(cliente, **cambios)))

    @pytest.mark.parametrize(
        "cambios",
        [SUBTOTAL_NEGATIVO, DESCUENTO_NEGATIVO],
        ids=["subtotal_negativo", "descuento_negativo"],
    )
    def test_subtotal_y_descuento_negativos_en_la_base(self, cliente, cambios):
        """[CP-777] paso 5"""
        rechaza_la_base(Reserva(**datos_reserva(cliente, **cambios)))

    @pytest.mark.parametrize(
        "precio_total", ["5000.00", "899.99", "1000.00"], ids=["5000", "899,99", "sin_restar"]
    )
    def test_total_distinto_de_subtotal_menos_descuento(self, cliente, precio_total):
        """[CP-777] pasos 6 a 9"""
        datos = datos_reserva(
            cliente,
            subtotal=Decimal("1000.00"),
            descuento_total=Decimal("100.00"),
            precio_total=Decimal(precio_total),
        )
        assert campos_con_error(Reserva(**datos)) == {"precio_total"}
        rechaza_la_base(Reserva(**datos))

    @pytest.mark.parametrize(
        "cambios",
        [
            {
                "subtotal": Decimal("1000.00"),
                "descuento_total": Decimal("100.00"),
                "precio_total": Decimal("900.00"),
            },
            EN_CERO,
        ],
        ids=["900", "cero"],
    )
    def test_total_igual_a_subtotal_menos_descuento(self, cliente, cambios):
        """[CP-777] pasos 10 y 11"""
        sin_errores(Reserva(**datos_reserva(cliente, **cambios)))
        acepta_la_base(Reserva(**datos_reserva(cliente, **cambios)))


class TestItemDeReserva:
    def test_guarda_sus_datos(self, reserva, tornillo, verano, cemento_fraccionado):
        """[CP-577]"""
        ItemReserva.objects.create(
            reserva=reserva,
            **datos_item(
                tornillo,
                descuento=verano,
                porcentaje_desc=20,
                descuento_monto=Decimal("200.00"),
                precio_total=Decimal("800.00"),
            ),
        )
        ItemReserva.objects.create(
            reserva=reserva, **datos_item(cemento_fraccionado, **a_100("1.25"))
        )

        con_descuento = ItemReserva.objects.get(reserva=reserva, cod_producto="TOR001")
        assert con_descuento.descuento.pk == verano.pk
        assert (con_descuento.cantidad, con_descuento.precio_unit) == (
            Decimal("10"),
            Decimal("100.00"),
        )
        assert (con_descuento.porcentaje_desc, con_descuento.sub_total) == (20, Decimal("1000.00"))
        assert (con_descuento.descuento_monto, con_descuento.precio_total) == (
            Decimal("200.00"),
            Decimal("800.00"),
        )
        assert (con_descuento.nombre_producto, con_descuento.tipo_producto) == (
            "Tornillo 6 mm",
            "Empaquetado",
        )
        sin_descuento = ItemReserva.objects.get(reserva=reserva, cod_producto="CEM001F")
        assert sin_descuento.descuento is None
        assert sin_descuento.cantidad == Decimal("1.25")
        assert (sin_descuento.sub_total, sin_descuento.precio_total) == (
            Decimal("125.00"),
            Decimal("125.00"),
        )
        assert (sin_descuento.porcentaje_desc, sin_descuento.descuento_monto) == (
            0,
            Decimal("0.00"),
        )
        assert set(reserva.items.all()) == {con_descuento, sin_descuento}

    def test_borrados(self, item_de_reserva, reserva, cliente, tornillo):
        """[CP-578]"""
        for protegido in (cliente, tornillo):
            with pytest.raises(ProtectedError), transaction.atomic():
                protegido.delete()

        reserva.delete()
        assert not Reserva.objects.exists()
        assert not ItemReserva.objects.exists()

    def test_no_se_borra_el_descuento_de_un_item_de_reserva(self, reserva, tornillo, verano):
        """[CP-578] paso 4"""
        ItemReserva.objects.create(
            reserva=reserva,
            **datos_item(
                tornillo,
                descuento=verano,
                porcentaje_desc=20,
                descuento_monto=Decimal("200.00"),
                precio_total=Decimal("800.00"),
            ),
        )

        with pytest.raises(ProtectedError), transaction.atomic():
            verano.delete()
        assert ItemReserva.objects.get(reserva=reserva).descuento.pk == verano.pk


# ############################################################################
# 5. REGLAS DE LOS ITEMS DE LA VENTA Y DE LA RESERVA — MR ItemVenta,
#    ItemReserva, D-296, D-301, D-316 a D-318, D-322, D-323
#    Cada prueba corre con los dos items (fixture nuevo_item).
# ############################################################################

# Items cuyos importes no cuadran (D-322): producto, descuento (nombres de
# sus fixtures), cambios sobre el item sin descuento de 10 unidades a 100,00
# y dato con el error.
IMPORTES_QUE_NO_CUADRAN = [
    pytest.param(
        "tornillo",
        None,
        {"sub_total": Decimal("999.99"), "precio_total": Decimal("999.99")},
        "sub_total",
        id="subtotal",
    ),
    pytest.param(
        "tornillo",
        "verano",
        {
            "porcentaje_desc": 20,
            "descuento_monto": Decimal("199.99"),
            "precio_total": Decimal("800.01"),
        },
        "descuento_monto",
        id="monto",
    ),
    pytest.param("tornillo", None, {"precio_total": Decimal("999.99")}, "precio_total", id="total"),
    pytest.param(
        "tornillo",
        "verano",
        {
            "porcentaje_desc": 20,
            "descuento_monto": Decimal("200.00"),
            "precio_total": Decimal("1000.00"),
        },
        "precio_total",
        id="total_sin_restar",
    ),
    pytest.param(
        "cemento_fraccionado",
        None,
        {
            "cantidad": Decimal("1.25"),
            "precio_unit": Decimal("10.10"),
            "sub_total": Decimal("12.62"),
            "precio_total": Decimal("12.62"),
        },
        "sub_total",
        id="subtotal_redondeo",
    ),
    pytest.param(
        "latex",
        "liquidacion",
        {
            "cantidad": Decimal("1"),
            "precio_unit": Decimal("10.15"),
            "sub_total": Decimal("10.15"),
            "porcentaje_desc": 30,
            "descuento_monto": Decimal("3.04"),
            "precio_total": Decimal("7.11"),
        },
        "descuento_monto",
        id="monto_redondeo",
    ),
]

IMPORTES_QUE_CUADRAN = [
    pytest.param(
        "tornillo",
        "verano",
        {
            "porcentaje_desc": 20,
            "descuento_monto": Decimal("200.00"),
            "precio_total": Decimal("800.00"),
        },
        id="con_verano",
    ),
    pytest.param(
        "cemento_fraccionado",
        None,
        {
            "cantidad": Decimal("1.25"),
            "precio_unit": Decimal("10.10"),
            "sub_total": Decimal("12.63"),
            "precio_total": Decimal("12.63"),
        },
        id="subtotal_redondeo",
    ),
    pytest.param(
        "latex",
        "liquidacion",
        {
            "cantidad": Decimal("1"),
            "precio_unit": Decimal("10.15"),
            "sub_total": Decimal("10.15"),
            "porcentaje_desc": 30,
            "descuento_monto": Decimal("3.05"),
            "precio_total": Decimal("7.10"),
        },
        id="monto_redondeo",
    ),
]

# Descuento y porcentaje que no se corresponden (D-323), sobre el item de
# 10 unidades de TOR001 a 100,00: descuento, cambios y datos con error. Con -1,
# el monto del descuento también es negativo.
DESCUENTO_Y_PORCENTAJE_INVALIDOS = [
    pytest.param(
        None,
        {
            "porcentaje_desc": 20,
            "descuento_monto": Decimal("200.00"),
            "precio_total": Decimal("800.00"),
        },
        {"porcentaje_desc"},
        id="sin_descuento_20",
    ),
    pytest.param("verano", {"porcentaje_desc": 0}, {"porcentaje_desc"}, id="verano_0"),
    pytest.param(
        "verano",
        {
            "porcentaje_desc": -1,
            "descuento_monto": Decimal("-10.00"),
            "precio_total": Decimal("1010.00"),
        },
        {"porcentaje_desc", "descuento_monto"},
        id="verano_-1",
    ),
    pytest.param(
        "verano",
        {
            "porcentaje_desc": 100,
            "descuento_monto": Decimal("1000.00"),
            "precio_total": Decimal("0.00"),
        },
        {"porcentaje_desc"},
        id="verano_100",
    ),
]


class TestReglasDeLosItems:
    def test_sin_descuento(self, nuevo_item, tornillo):
        """[CP-569] paso 1"""
        item = nuevo_item(tornillo)
        item.save()

        guardado = type(item).objects.get(pk=item.pk)
        assert guardado.descuento is None
        assert guardado.porcentaje_desc == 0
        assert guardado.descuento_monto == Decimal("0.00")

    @pytest.mark.parametrize("campo", ["porcentaje_desc", "descuento_monto"])
    def test_sin_descuento_no_queda_vacio(self, nuevo_item, tornillo, campo):
        """[CP-569] pasos 2 y 3"""
        assert campo in campos_con_error(nuevo_item(tornillo, **{campo: None}))

    def test_sin_venta_o_sin_reserva(self, nuevo_item, tornillo):
        """[CP-570] paso 1"""
        item = nuevo_item(tornillo, **{nuevo_item.padre: None})
        assert nuevo_item.padre in campos_con_error(item)

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"producto": None}, "producto"),
            ({"cantidad": None}, "cantidad"),
            ({"precio_unit": None}, "precio_unit"),
            ({"sub_total": None}, "sub_total"),
            ({"precio_total": None}, "precio_total"),
            ({"nombre_producto": ""}, "nombre_producto"),
            ({"cod_producto": ""}, "cod_producto"),
            ({"tipo_producto": ""}, "tipo_producto"),
            ({"nombre_producto": "x" * 101}, "nombre_producto"),
            ({"cod_producto": "X" * 21}, "cod_producto"),
            ({"tipo_producto": "Granel"}, "tipo_producto"),
        ],
    )
    def test_datos_obligatorios_y_largos(self, nuevo_item, tornillo, cambios, campo):
        """[CP-570] pasos 2 a 12"""
        item = nuevo_item(tornillo, **cambios)
        assert campo in campos_con_error(item)
        assert not type(item).objects.exists()

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"cantidad": Decimal("0")}, "cantidad"),
            ({"cantidad": Decimal("-1")}, "cantidad"),
            ({"precio_unit": Decimal("-0.01")}, "precio_unit"),
            ({"sub_total": Decimal("-0.01")}, "sub_total"),
            ({"descuento_monto": Decimal("-0.01")}, "descuento_monto"),
            ({"precio_total": Decimal("-0.01")}, "precio_total"),
        ],
    )
    def test_valores_invalidos(self, nuevo_item, tornillo, cambios, campo):
        """[CP-571] pasos 1 a 3"""
        assert campo in campos_con_error(nuevo_item(tornillo, **cambios))

    @pytest.mark.parametrize(
        "cambios",
        [
            {
                "cantidad": Decimal("0"),
                "sub_total": Decimal("0.00"),
                "precio_total": Decimal("0.00"),
            },
            {
                "cantidad": Decimal("-1"),
                "sub_total": Decimal("-100.00"),
                "precio_total": Decimal("-100.00"),
            },
            {
                "precio_unit": Decimal("-0.01"),
                "sub_total": Decimal("-0.10"),
                "precio_total": Decimal("-0.10"),
            },
            {"sub_total": Decimal("-0.01")},
            {"descuento_monto": Decimal("-0.01")},
            {"precio_total": Decimal("-0.01")},
        ],
        ids=["cantidad_0", "cantidad_-1", "precio_unit", "sub_total", "monto", "precio_total"],
    )
    def test_valores_invalidos_en_la_base(self, nuevo_item, tornillo, cambios):
        """[CP-571] paso 4"""
        rechaza_la_base(nuevo_item(tornillo, **cambios))

    @pytest.mark.parametrize(
        "cambios",
        [
            a_100("1"),
            {
                "precio_unit": Decimal("0.00"),
                "sub_total": Decimal("0.00"),
                "descuento_monto": Decimal("0.00"),
                "precio_total": Decimal("0.00"),
            },
        ],
        ids=["cantidad_1", "importes_en_cero"],
    )
    def test_valores_limite_validos(self, nuevo_item, tornillo, cambios):
        """[CP-571] pasos 5 y 6"""
        sin_errores(nuevo_item(tornillo, **cambios))
        acepta_la_base(nuevo_item(tornillo, **cambios))

    @pytest.mark.parametrize(
        "producto, cantidad",
        [
            ("tornillo", "1.5"),
            ("cemento", "1.5"),
            ("cable_fraccionado", "1.5"),
            ("cemento_fraccionado", "1.255"),
        ],
    )
    def test_decimales_invalidos(self, request, nuevo_item, producto, cantidad):
        """[CP-572] pasos 1 a 4"""
        producto = request.getfixturevalue(producto)
        assert "cantidad" in campos_con_error(nuevo_item(producto, **a_100(cantidad)))

    @pytest.mark.parametrize(
        "producto, cantidad",
        [
            ("tornillo", "2"),
            ("cemento", "2"),
            ("cemento_fraccionado", "1.25"),
            ("cemento_fraccionado", "2"),
        ],
    )
    def test_decimales_validos(self, request, nuevo_item, producto, cantidad):
        """[CP-572] pasos 5 a 8"""
        producto = request.getfixturevalue(producto)
        sin_errores(nuevo_item(producto, **a_100(cantidad)))

    @pytest.mark.parametrize("producto, descuento, cambios, campo", IMPORTES_QUE_NO_CUADRAN)
    def test_importes_que_no_cuadran(
        self, request, nuevo_item, producto, descuento, cambios, campo
    ):
        """[CP-583] pasos 1 a 6"""
        item = armar(request, nuevo_item, producto, descuento, cambios)
        assert campos_con_error(item) == {campo}

    @pytest.mark.parametrize("producto, descuento, cambios", IMPORTES_QUE_CUADRAN)
    def test_importes_que_cuadran(self, request, nuevo_item, producto, descuento, cambios):
        """[CP-583] pasos 7 a 9"""
        sin_errores(armar(request, nuevo_item, producto, descuento, cambios))

    @pytest.mark.parametrize("producto, descuento, cambios, campo", IMPORTES_QUE_NO_CUADRAN)
    def test_importes_que_no_cuadran_en_la_base(
        self, request, nuevo_item, producto, descuento, cambios, campo
    ):
        """[CP-584] paso 1"""
        rechaza_la_base(armar(request, nuevo_item, producto, descuento, cambios))

    @pytest.mark.parametrize("producto, descuento, cambios", IMPORTES_QUE_CUADRAN)
    def test_importes_que_cuadran_en_la_base(
        self, request, nuevo_item, producto, descuento, cambios
    ):
        """[CP-584] pasos 2 a 4"""
        acepta_la_base(armar(request, nuevo_item, producto, descuento, cambios))

    @pytest.mark.parametrize("descuento, cambios, campos", DESCUENTO_Y_PORCENTAJE_INVALIDOS)
    def test_descuento_y_porcentaje_invalidos(
        self, request, nuevo_item, descuento, cambios, campos
    ):
        """[CP-585] pasos 1 a 8"""
        assert (
            campos_con_error(armar(request, nuevo_item, "tornillo", descuento, cambios)) == campos
        )
        rechaza_la_base(armar(request, nuevo_item, "tornillo", descuento, cambios))

    @pytest.mark.parametrize(
        "porcentaje, monto, total",
        [(1, "10.00", "990.00"), (99, "990.00", "10.00")],
        ids=["verano_1", "verano_99"],
    )
    def test_porcentajes_limite_con_descuento(
        self, nuevo_item, tornillo, verano, porcentaje, monto, total
    ):
        """[CP-585] pasos 9 y 10"""
        datos = {
            "descuento": verano,
            "porcentaje_desc": porcentaje,
            "descuento_monto": Decimal(monto),
            "precio_total": Decimal(total),
        }
        sin_errores(nuevo_item(tornillo, **datos))
        acepta_la_base(nuevo_item(tornillo, **datos))


# ############################################################################
# 6. HISTORIAL DE DESCUENTOS — MR HistorialDescuento, D-298, D-317, D-320
# ############################################################################


class TestHistorialDeDescuentos:
    def test_guarda_sus_datos(self, item_con_verano, venta, verano, liquidacion):
        """[CP-579]"""
        HistorialDescuento.objects.create(**datos_entrada(verano, venta))
        HistorialDescuento.objects.create(
            **datos_entrada(
                liquidacion,
                venta,
                nombre_descuento="Liquidación látex",
                tipo_descuento="Expiración",
                nombre_producto="Latex interior 4 L",
                cod_producto="LAT001",
                porcentaje_desc=30,
                cant_vendida=Decimal("2.5"),
            )
        )

        plazo = HistorialDescuento.objects.get(tipo_descuento="Plazo")
        assert plazo.descuento.pk == verano.pk
        assert plazo.venta == venta
        assert plazo.nombre_descuento == "Verano"
        assert plazo.fecha_hora_registro == momento(26, 10, 30)
        assert (plazo.nombre_producto, plazo.cod_producto) == ("Tornillo 6 mm", "TOR001")
        assert (plazo.porcentaje_desc, plazo.cant_vendida) == (20, Decimal("10"))
        expiracion = HistorialDescuento.objects.get(tipo_descuento="Expiración")
        assert expiracion.descuento.pk == liquidacion.pk
        assert expiracion.nombre_descuento == "Liquidación látex"
        assert (expiracion.nombre_producto, expiracion.cod_producto) == (
            "Latex interior 4 L",
            "LAT001",
        )
        assert (expiracion.porcentaje_desc, expiracion.cant_vendida) == (30, Decimal("2.5"))

    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"descuento": None}, "descuento"),
            ({"venta": None}, "venta"),
            ({"nombre_descuento": ""}, "nombre_descuento"),
            ({"fecha_hora_registro": None}, "fecha_hora_registro"),
            ({"tipo_descuento": ""}, "tipo_descuento"),
            ({"nombre_producto": ""}, "nombre_producto"),
            ({"cod_producto": ""}, "cod_producto"),
            ({"porcentaje_desc": None}, "porcentaje_desc"),
            ({"cant_vendida": None}, "cant_vendida"),
            ({"nombre_descuento": "x" * 51}, "nombre_descuento"),
            ({"nombre_producto": "x" * 101}, "nombre_producto"),
            ({"cod_producto": "X" * 21}, "cod_producto"),
            ({"tipo_descuento": "Temporada"}, "tipo_descuento"),
            ({"porcentaje_desc": 0}, "porcentaje_desc"),
            ({"porcentaje_desc": 100}, "porcentaje_desc"),
            ({"cant_vendida": Decimal("0")}, "cant_vendida"),
        ],
    )
    def test_datos_y_valores_invalidos(self, item_con_verano, venta, verano, cambios, campo):
        """[CP-580] pasos 1 a 16"""
        entrada = HistorialDescuento(**{**datos_entrada(verano, venta), **cambios})
        assert campo in campos_con_error(entrada)

    @pytest.mark.parametrize(
        "cambios",
        [{"porcentaje_desc": 0}, {"porcentaje_desc": 100}, {"cant_vendida": Decimal("0")}],
        ids=["porcentaje_0", "porcentaje_100", "cantidad_0"],
    )
    def test_valores_invalidos_en_la_base(self, item_con_verano, venta, verano, cambios):
        """[CP-580] pasos 17 a 19"""
        rechaza_la_base(HistorialDescuento(**datos_entrada(verano, venta, **cambios)))

    @pytest.mark.parametrize("porcentaje", [1, 99])
    def test_porcentajes_limite_validos(self, item_con_verano, venta, verano, porcentaje):
        """[CP-580] paso 20"""
        sin_errores(HistorialDescuento(**datos_entrada(verano, venta, porcentaje_desc=porcentaje)))
        acepta_la_base(
            HistorialDescuento(**datos_entrada(verano, venta, porcentaje_desc=porcentaje))
        )

    def test_protege_su_descuento_y_su_venta(self, item_con_verano, venta, liquidacion):
        """[CP-581]"""
        HistorialDescuento.objects.create(
            **datos_entrada(
                liquidacion,
                venta,
                nombre_descuento="Liquidación látex",
                tipo_descuento="Expiración",
                nombre_producto="Latex interior 4 L",
                cod_producto="LAT001",
                porcentaje_desc=30,
            )
        )

        for protegido in (liquidacion, venta):
            with pytest.raises(ProtectedError), transaction.atomic():
                protegido.delete()
        assert HistorialDescuento.objects.count() == 1


# ############################################################################
# 7. OPCIONES EN LA BASE — MR (enums), D-295, D-309, D-311, D-327
#    Cada valor fuera de las opciones (o vacío) se guarda sin validar, con los
#    demás datos válidos: la base debe rechazarlo. Cada opción, aceptarla.
# ############################################################################


class TestOpcionesEnLaBase:
    @pytest.mark.parametrize(
        "cambios",
        [
            {"metodo_de_pago": "Tarjeta"},
            {"metodo_de_pago": ""},
            {"estado": "Pendiente"},
            {"estado": ""},
            {**ANULADA_OTRO, "razon_anulacion": "Reembolso"},
        ],
        ids=[
            "metodo_tarjeta",
            "metodo_vacio",
            "estado_pendiente",
            "estado_vacio",
            "razon_reembolso",
        ],
    )
    def test_opciones_invalidas_de_la_venta(self, cajero, cambios):
        """[CP-588] paso 1"""
        rechaza_la_base(Venta(**datos_venta(cajero, **cambios)))

    @pytest.mark.parametrize(
        "cambios",
        [
            {"metodo_de_pago": "Mercado Pago"},
            {"metodo_de_pago": "Efectivo"},
            {"estado": "Exitosa"},
            {**ANULADA, "razon_anulacion": "Devolución"},
            {**ANULADA_OTRO, "razon_anulacion": "Mercadería defectuosa"},
            ANULADA_OTRO,
        ],
        ids=["mercado_pago", "efectivo", "exitosa", "devolucion", "defectuosa", "otro"],
    )
    def test_opciones_validas_de_la_venta(self, cajero, cambios):
        """[CP-588] paso 2"""
        acepta_la_base(Venta(**datos_venta(cajero, **cambios)))

    @pytest.mark.parametrize("estado", ["Exitosa", ""])
    def test_estado_invalido_de_la_reserva(self, cliente, estado):
        """[CP-588] paso 3"""
        rechaza_la_base(Reserva(**datos_reserva(cliente, estado=estado)))

    @pytest.mark.parametrize("estado", ["Pendiente", "Confirmada", "Anulada"])
    def test_estados_validos_de_la_reserva(self, cliente, estado):
        """[CP-588] paso 4"""
        acepta_la_base(Reserva(**datos_reserva(cliente, estado=estado)))

    @pytest.mark.parametrize("tipo", ["Granel", ""])
    def test_tipo_de_producto_invalido(self, nuevo_item, tornillo, tipo):
        """[CP-588] paso 5"""
        rechaza_la_base(nuevo_item(tornillo, tipo_producto=tipo))

    @pytest.mark.parametrize("tipo", ["Empaquetado", "Fraccionado"])
    def test_tipos_de_producto_validos(self, nuevo_item, tornillo, tipo):
        """[CP-588] paso 6"""
        acepta_la_base(nuevo_item(tornillo, tipo_producto=tipo))

    @pytest.mark.parametrize("tipo", ["Temporada", ""])
    def test_tipo_de_descuento_invalido(self, item_con_verano, venta, verano, tipo):
        """[CP-588] paso 7"""
        rechaza_la_base(HistorialDescuento(**datos_entrada(verano, venta, tipo_descuento=tipo)))

    @pytest.mark.parametrize("tipo", ["Plazo", "Expiración"])
    def test_tipos_de_descuento_validos(self, item_con_verano, venta, verano, tipo):
        """[CP-588] paso 8"""
        acepta_la_base(HistorialDescuento(**datos_entrada(verano, venta, tipo_descuento=tipo)))


# ############################################################################
# 28. LA FECHA DE ANULACIÓN Y LAS FECHAS DE LA RESERVA — D-1052 a D-1054, D-1057
# ############################################################################


class TestLaFechaYLaPerdidaDeLaAnulacion:
    @pytest.mark.parametrize(
        "cambios, campo",
        [
            ({"fecha_hora_anulacion": momento(28, 10)}, "fecha_hora_anulacion"),
            ({**ANULADA_OTRO, "fecha_hora_anulacion": None}, "fecha_hora_anulacion"),
            ({"perdida_anulacion": Decimal("100.00")}, "perdida_anulacion"),
            (
                {
                    **ANULADA,
                    "razon_anulacion": "Devolución",
                    "perdida_anulacion": Decimal("100.00"),
                },
                "perdida_anulacion",
            ),
            ({**ANULADA_OTRO, "perdida_anulacion": Decimal("-0.01")}, "perdida_anulacion"),
        ],
        ids=[
            "exitosa_con_fecha",
            "anulada_sin_fecha",
            "exitosa_con_perdida",
            "devolucion_con_perdida",
            "negativa",
        ],
    )
    def test_la_fecha_y_la_perdida_invalidas(self, cajero, cambios, campo):
        """[CP-1966] pasos 1 a 5"""
        assert campo in campos_con_error(Venta(**datos_venta(cajero, **cambios)))
        rechaza_la_base(Venta(**datos_venta(cajero, **cambios)))

    def test_la_fecha_y_la_perdida_validas(self, cajero):
        """[CP-1966] paso 6"""
        anulada = {
            **ANULADA_OTRO,
            "razon_anulacion": "Mercadería defectuosa",
            "ganancia": Decimal("200.00"),
        }
        sin_errores(Venta(**datos_venta(cajero, **anulada)))
        acepta_la_base(Venta(**datos_venta(cajero, **anulada)))
        sin_errores(Venta(**datos_venta(cajero, cod_venta="VTA-00000002")))
        acepta_la_base(Venta(**datos_venta(cajero, cod_venta="VTA-00000002")))


class TestLaFechaDeFinalizacionDeLaReserva:
    @pytest.mark.parametrize(
        "estado, finalizacion",
        [("Pendiente", momento(27, 10)), ("Confirmada", None), ("Anulada", None)],
        ids=["pendiente_con_fecha", "confirmada_sin_fecha", "anulada_sin_fecha"],
    )
    def test_la_fecha_de_finalizacion_invalida(self, cliente, estado, finalizacion):
        """[CP-1967] pasos 1 a 3"""
        reserva = Reserva(**datos_reserva(cliente, estado=estado))
        reserva.fecha_hora_finalizacion = finalizacion
        assert "fecha_hora_finalizacion" in campos_con_error(reserva)
        rechaza_la_base(reserva)

    @pytest.mark.parametrize(
        "estado, finalizacion",
        [("Pendiente", None), ("Confirmada", momento(27, 10)), ("Anulada", momento(27, 10))],
        ids=["pendiente", "confirmada", "anulada"],
    )
    def test_la_fecha_de_finalizacion_valida(self, cliente, estado, finalizacion):
        """[CP-1967] paso 4"""
        reserva = Reserva(**datos_reserva(cliente, estado=estado))
        reserva.fecha_hora_finalizacion = finalizacion
        sin_errores(reserva)
        acepta_la_base(reserva)


@pytest.mark.django_db(transaction=True)
class TestLaMigracionDeLasFechas:
    def test_la_migracion_de_las_ventas_y_las_reservas_que_ya_existen(self):
        """[CP-1968]"""
        from django.db import connection
        from django.db.migrations.executor import MigrationExecutor

        from apps.roles.models import Rol
        from apps.usuarios.tests.ayudantes import crear_usuario

        despues = MigrationExecutor(connection).loader.graph.leaf_nodes()
        antes = [("ventas", "0006_orden_pago_reserva")]
        try:
            ejecutor = MigrationExecutor(connection)
            ejecutor.migrate(antes)
            viejos = ejecutor.loader.project_state(antes).apps
            VentaVieja = viejos.get_model("ventas", "Venta")
            ReservaVieja = viejos.get_model("ventas", "Reserva")
            ClienteViejo = viejos.get_model("clientes", "Cliente")
            # Las pruebas con transacciones reales vacían la base al terminar: si
            # el rol Empleado no está, se carga acá.
            empleado, _ = Rol.objects.get_or_create(
                pk=2, defaults={"nombre_rol": "Empleado", "descripcion": "Empleado"}
            )
            cajero = crear_usuario(roles=[empleado], correo_usuario="cajero1@gama.com")
            juan = ClienteViejo.objects.create(
                nombre_cliente="Juan",
                apellido_cliente="Pérez",
                dni_cliente="30111222",
                correo_cliente="juan.perez@correo.com",
                telefono_cliente="3794111222",
                baja=False,
            )

            def reserva(numero, cuando, estado):
                return ReservaVieja.objects.create(
                    cod_reserva=f"RVA-{numero:08d}",
                    cliente=juan,
                    fecha_hora=cuando,
                    subtotal=Decimal("1000.00"),
                    descuento_total=Decimal("200.00"),
                    precio_total=Decimal("800.00"),
                    estado=estado,
                )

            def venta(numero, cuando, **cambios):
                datos = {
                    "cod_venta": f"VTA-{numero:08d}",
                    "usuario_id": cajero.pk,
                    "fecha_hora": cuando,
                    "metodo_de_pago": "Efectivo",
                    "subtotal": Decimal("1000.00"),
                    "descuento_total": Decimal("100.00"),
                    "precio_total": Decimal("900.00"),
                    "ganancia": Decimal("200.00"),
                    "perdida": Decimal("0.00"),
                    "estado": "Exitosa",
                }
                datos.update(cambios)
                return VentaVieja.objects.create(**datos)

            pendiente = reserva(1, momento(26, 9), "Pendiente")
            confirmada = reserva(2, momento(26, 9, 30), "Confirmada")
            anulada = reserva(3, momento(26, 10), "Anulada")
            nulas = {"ganancia": Decimal("0.00"), "estado": "Anulada"}
            defectuosa = venta(
                1,
                momento(27, 10, 30),
                **nulas,
                perdida=Decimal("700.00"),
                razon_anulacion="Mercadería defectuosa",
            )
            devolucion = venta(2, momento(27, 11), **nulas, razon_anulacion="Devolución")
            exitosa = venta(3, momento(27, 12))
            de_la_reserva = venta(4, momento(26, 15), reserva=confirmada)

            # Paso 1: aplicar la migración.
            MigrationExecutor(connection).migrate(despues)
            ventas = {v.pk: v for v in Venta.objects.all()}
            assert (
                ventas[defectuosa.pk].fecha_hora_anulacion,
                ventas[defectuosa.pk].perdida_anulacion,
                ventas[defectuosa.pk].ganancia,
                ventas[defectuosa.pk].perdida,
            ) == (momento(27, 10, 30), Decimal("700.00"), Decimal("0.00"), Decimal("0.00"))
            assert (
                ventas[devolucion.pk].fecha_hora_anulacion,
                ventas[devolucion.pk].perdida_anulacion,
            ) == (momento(27, 11), Decimal("0.00"))
            for pk in (exitosa.pk, de_la_reserva.pk):
                assert (ventas[pk].fecha_hora_anulacion, ventas[pk].perdida_anulacion) == (
                    None,
                    Decimal("0.00"),
                )
            reservas = {r.pk: r for r in Reserva.objects.all()}
            assert reservas[pendiente.pk].fecha_hora_finalizacion is None
            assert reservas[confirmada.pk].fecha_hora_finalizacion == momento(26, 15)
            assert reservas[anulada.pk].fecha_hora_finalizacion == momento(26, 10)
            assert [
                reservas[r.pk].fecha_hora_reservado for r in (pendiente, confirmada, anulada)
            ] == [momento(26, 9), momento(26, 9, 30), momento(26, 10)]

            # Paso 2: deshacerla.
            MigrationExecutor(connection).migrate(antes)
            assert (
                VentaVieja.objects.get(pk=defectuosa.pk).ganancia,
                VentaVieja.objects.get(pk=defectuosa.pk).perdida,
            ) == (Decimal("0.00"), Decimal("700.00"))
            assert (
                VentaVieja.objects.get(pk=devolucion.pk).ganancia,
                VentaVieja.objects.get(pk=devolucion.pk).perdida,
            ) == (Decimal("0.00"), Decimal("0.00"))
            assert [
                ReservaVieja.objects.get(pk=r.pk).fecha_hora
                for r in (pendiente, confirmada, anulada)
            ] == [momento(26, 9), momento(26, 9, 30), momento(26, 10)]
        finally:
            MigrationExecutor(connection).migrate(despues)
