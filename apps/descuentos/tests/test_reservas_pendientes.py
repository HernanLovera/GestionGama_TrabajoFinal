"""
Pruebas de los descuentos aplicados en reservas pendientes (paso 10b de
ventas) — Gestión Gama.

Un descuento aplicado en una reserva pendiente no se puede dar de baja, y un
plazo en esa situación no se puede desactivar: el modelo lo rechaza, y la
pantalla de descuentos lo informa como un rechazo, no como una falla.

Fuentes: CU-89, CU-99, CU-126 y las decisiones del autor D-502 y D-503 (con
D-443).

Del código existente no se toma nada nuevo: las operaciones (dar_baja,
desactivar) y las direcciones de la pantalla son las que ya existen; el punto
de contacto de ventas es el de D-502.

Fronteras simuladas: el aviso de las promociones; las reservas se guardan
directamente en la base, con los importes que calcula el alta.
"""

from datetime import date, datetime
from decimal import ROUND_HALF_UP, Decimal
from unittest.mock import patch

import pytest
from django.core.exceptions import ValidationError
from django.urls import reverse
from django.db.models import F
from django.utils import timezone

from apps.clientes.models import Cliente
from apps.comun.operaciones import operacion_realizada
from apps.descuentos.models import DescPorExpiracion, DescPorPlazo
from apps.inventario.models import (
    Categoria,
    FormulaCalculo,
    Marca,
    Modelo,
    ProductoEmpaquetado,
    Tamano,
)
from apps.ventas.models import ItemReserva, Reserva
from apps.usuarios.tests.ayudantes import crear_usuario
from apps.roles.models import Rol

CENTAVOS = Decimal("0.01")
NO_BAJA = "No se puede dar de baja el descuento: está aplicado en una reserva pendiente."
NO_DESACTIVA = "No se puede desactivar el descuento: está aplicado en una reserva pendiente."


# ---------------------------------------------------------------------------- ayudas


def guardar_reserva(numero, cliente, producto, descuento, cantidad, lote=None):
    """Guarda en la base la reserva pendiente RVA-<numero> con un item."""
    precio = producto.precio_venta
    sub_total = (precio * Decimal(cantidad)).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
    monto = (sub_total * descuento.porcentaje_desc / 100).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
    reserva = Reserva.objects.create(
        cod_reserva=f"RVA-{numero:08d}",
        cliente=cliente,
        subtotal=sub_total,
        descuento_total=monto,
        precio_total=sub_total - monto,
        fecha_hora_reservado=timezone.make_aware(datetime(2026, 11, 10, 9)),
        estado=Reserva.Estado.PENDIENTE,
    )
    ItemReserva.objects.create(
        reserva=reserva,
        producto=producto,
        descuento=descuento,
        cantidad=Decimal(cantidad),
        precio_unit=precio,
        porcentaje_desc=descuento.porcentaje_desc,
        sub_total=sub_total,
        descuento_monto=monto,
        precio_total=sub_total - monto,
        nombre_producto=producto.nombre,
        cod_producto=producto.cod_producto,
        tipo_producto=producto.tipo_producto,
        fecha_expiracion_lote=lote,
    )
    return reserva


def sin_avisos():
    return patch("apps.clientes.servicios.notificar_promocion")


def texto_de_la_lista(cliente):
    return cliente.get(reverse("descuentos:descuentos")).content.decode()


# ---------------------------------------------------------------------------- fixtures


@pytest.fixture
def anuncios():
    recibidos = []

    def oyente(sender, signal, **datos):
        recibidos.append(datos)

    operacion_realizada.connect(oyente)
    yield recibidos
    operacion_realizada.disconnect(oyente)


@pytest.fixture
def datos(db):
    """
    Verano (TOR001) y Vencimiento latex (LAT004, lotes del 12/11, 15/11 y
    30/12), y las reservas pendientes RVA-00000001 (TOR001 2, con Verano),
    RVA-00000002 y RVA-00000003 (LAT004, con Vencimiento latex).
    """
    FormulaCalculo.obtener_formula()
    paquete = {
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
        "cant_stock": Decimal("30"),
        "umbral_minimo": 5,
    }
    tornillos = ProductoEmpaquetado.crear(**paquete)
    latex = ProductoEmpaquetado.crear(
        **dict(
            paquete,
            nombre="Latex interior 4 L",
            cod_producto="LAT004",
            es_expirable=True,
            cant_stock=Decimal("60"),
        )
    )
    with sin_avisos():
        verano = DescPorPlazo.crear([tornillos], "Verano", 20, 1, 11, 11, 11)
        vencimiento = DescPorExpiracion.crear("Vencimiento latex", 25, 10, latex)
        vencimiento.producto.cargar_lotes(
            [
                (Decimal("10"), date(2026, 11, 12)),
                (Decimal("20"), date(2026, 11, 15)),
                (Decimal("30"), date(2026, 12, 30)),
            ],
            fecha=date(2026, 11, 10),
        )
    carlos = Cliente.crear(
        "Carlos", "Benítez", "28456789", "carlos.benitez@correo.com", "3758421100"
    )
    guardar_reserva(1, carlos, tornillos, verano, "2")
    guardar_reserva(2, carlos, latex, vencimiento, "10", date(2026, 11, 12))
    guardar_reserva(3, carlos, latex, vencimiento, "2", date(2026, 11, 15))
    return {
        "verano": verano,
        "vencimiento": vencimiento,
        "latex": latex,
        "carlos": carlos,
    }


@pytest.fixture
def empleado(client, db):
    """Una sesión iniciada por un empleado (puede dar de baja y activar o desactivar)."""
    client.force_login(
        crear_usuario(roles=Rol.objects.filter(pk=2), correo_usuario="empleado@gama.com")
    )
    return client


# ############################################################################
# 29. DESCUENTOS APLICADOS EN RESERVAS PENDIENTES — D-502
# ############################################################################


@pytest.mark.django_db
class TestDescuentoEnReservaPendiente:
    def test_no_se_da_de_baja_ni_se_desactiva(self, datos):
        """[CP-961] pasos 1 a 3"""
        verano = DescPorPlazo.objects.get(pk=datos["verano"].pk)
        with pytest.raises(ValidationError) as error:
            verano.dar_baja()
        assert error.value.messages == [NO_BAJA]

        with pytest.raises(ValidationError) as error:
            DescPorPlazo.objects.get(pk=verano.pk).desactivar()
        assert error.value.messages == [NO_DESACTIVA]

        with pytest.raises(ValidationError) as error:
            DescPorExpiracion.objects.get(pk=datos["vencimiento"].pk).dar_baja()
        assert error.value.messages == [NO_BAJA]

        verano = DescPorPlazo.objects.get(pk=verano.pk)
        assert (verano.baja, verano.estado_desc) == (False, "Activo")
        assert DescPorExpiracion.objects.get(pk=datos["vencimiento"].pk).baja is False

    def test_sin_reservas_pendientes_se_puede(self, datos):
        """[CP-961] paso 4"""
        Reserva.objects.update(
            estado=Reserva.Estado.ANULADA, fecha_hora_finalizacion=F("fecha_hora_reservado")
        )

        DescPorPlazo.objects.get(pk=datos["verano"].pk).desactivar()
        DescPorPlazo.objects.get(pk=datos["verano"].pk).dar_baja()
        DescPorExpiracion.objects.get(pk=datos["vencimiento"].pk).dar_baja()

        verano = DescPorPlazo.objects.get(pk=datos["verano"].pk)
        assert (verano.baja, verano.estado_desc) == (True, "Inactivo")
        assert DescPorExpiracion.objects.get(pk=datos["vencimiento"].pk).baja is True


# ############################################################################
# 22 (PANTALLAS). DESCUENTOS APLICADOS EN RESERVAS PENDIENTES — D-502, D-503
# ############################################################################


@pytest.mark.django_db
class TestPantallaConReservaPendiente:
    def test_la_baja_abre_el_aviso(self, empleado, datos):
        """[CP-962] paso 1"""
        respuesta = empleado.get(
            reverse("descuentos:baja_plazo", args=[datos["verano"].pk]), HTTP_HX_REQUEST="true"
        )

        contenido = respuesta.content.decode()
        assert NO_BAJA in contenido
        assert "aplicar_baja" not in contenido and "/baja/aplicar/" not in contenido

    def test_al_confirmar_se_informa_el_rechazo(self, empleado, datos, anuncios):
        """[CP-962] paso 2"""
        Reserva.objects.filter(cod_reserva__in=["RVA-00000002", "RVA-00000003"]).update(
            estado=Reserva.Estado.ANULADA, fecha_hora_finalizacion=F("fecha_hora_reservado")
        )
        vencimiento = datos["vencimiento"]
        ventana = empleado.get(
            reverse("descuentos:baja_expiracion", args=[vencimiento.pk]), HTTP_HX_REQUEST="true"
        )
        assert NO_BAJA not in ventana.content.decode()

        guardar_reserva(5, datos["carlos"], datos["latex"], vencimiento, "1", date(2026, 11, 12))
        respuesta = empleado.post(
            reverse("descuentos:aplicar_baja_expiracion", args=[vencimiento.pk]),
            HTTP_HX_REQUEST="true",
        )

        assert respuesta.headers.get("HX-Refresh") == "true"
        lista = texto_de_la_lista(empleado)
        assert NO_BAJA in lista
        assert "No se pudo dar de baja el descuento" not in lista
        assert DescPorExpiracion.objects.get(pk=vencimiento.pk).baja is False
        assert [a for a in anuncios if a.get("exito") is False] == []

    def test_desactivar_informa_el_rechazo(self, empleado, datos):
        """[CP-962] paso 3"""
        respuesta = empleado.post(
            reverse("descuentos:desactivar_plazo", args=[datos["verano"].pk]),
            HTTP_HX_REQUEST="true",
        )

        assert respuesta.headers.get("HX-Refresh") == "true"
        assert NO_DESACTIVA in texto_de_la_lista(empleado)
        assert DescPorPlazo.objects.get(pk=datos["verano"].pk).estado_desc == "Activo"


# ############################################################################
# 25. CAJA BLANCA DE LA BAJA CON RESERVAS PENDIENTES — D-914
# ############################################################################


@pytest.mark.django_db
class TestCajaBlancaBajaConReservas:
    def test_al_confirmar_la_baja_de_un_plazo_aparecio_una_reserva(self, empleado, datos, anuncios):
        """[CP-1646]"""
        Reserva.objects.filter(cod_reserva="RVA-00000001").update(
            estado=Reserva.Estado.ANULADA, fecha_hora_finalizacion=F("fecha_hora_reservado")
        )
        verano = datos["verano"]
        ventana = empleado.get(
            reverse("descuentos:baja_plazo", args=[verano.pk]), HTTP_HX_REQUEST="true"
        )
        assert NO_BAJA not in ventana.content.decode()

        # Mientras la confirmación está abierta, se hace una reserva con Verano.
        tornillos = ProductoEmpaquetado.objects.get(cod_producto="TOR001")
        guardar_reserva(5, datos["carlos"], tornillos, verano, "1")
        respuesta = empleado.post(
            reverse("descuentos:aplicar_baja_plazo", args=[verano.pk]), HTTP_HX_REQUEST="true"
        )

        assert respuesta.headers.get("HX-Refresh") == "true"
        lista = texto_de_la_lista(empleado)
        assert NO_BAJA in lista
        assert "No se pudo dar de baja el descuento" not in lista
        assert DescPorPlazo.objects.get(pk=verano.pk).baja is False
        assert [a for a in anuncios if a.get("exito") is False] == []

    def test_pedir_la_baja_de_un_vencimiento_abre_el_aviso(self, empleado, datos):
        """[CP-1647]"""
        vencimiento = datos["vencimiento"]

        respuesta = empleado.get(
            reverse("descuentos:baja_expiracion", args=[vencimiento.pk]), HTTP_HX_REQUEST="true"
        )

        contenido = respuesta.content.decode()
        assert NO_BAJA in contenido
        assert reverse("descuentos:aplicar_baja_expiracion", args=[vencimiento.pk]) not in contenido
        assert DescPorExpiracion.objects.get(pk=vencimiento.pk).baja is False
