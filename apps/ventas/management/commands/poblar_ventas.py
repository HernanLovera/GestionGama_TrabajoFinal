"""
Comando para poblar las ventas y las reservas de ejemplo.

Uso:
    python manage.py poblar_ventas
    python manage.py poblar_ventas --limpiar

Carga ventas y reservas del 01/05/2026 al 20/11/2026, todas del usuario
gerente, para revisar el sistema y los informes con datos de varios meses:
50 ventas comunes por mes (33 del 01/11 al 20/11), algunas anuladas, y de 10 a
20 reservas por mes de los clientes de ejemplo, que se confirman (generan su
venta) o se anulan. Para que haya ventas bajo costo, crea el descuento por
plazo "Liquidación de invierno" (60 %, del 01/08 al 15/08), lo aplica y al
terminar lo desactiva.

Las ventas se guardan con la operación que guarda una venta ya controlada
(Venta.guardar_venta: el código, los importes, la ganancia y el historial de
descuentos) y las reservas se confirman con la de la confirmación
(registrar_venta): el stock no cambia. Todo se elige al azar con una semilla
fija, así cada ejecución carga lo mismo, y en orden de fecha, así los códigos
siguen el orden de las fechas.

Necesita el gerente, el inventario (poblar_inventario) y los clientes
(poblar_clientes). Los datos son de ejemplo y solo sirven para desarrollo: no
deben cargarse en el entorno del negocio.
"""

import random
import uuid
from calendar import monthrange
from datetime import date, datetime, time, timedelta
from decimal import ROUND_HALF_UP, Decimal

from django.contrib.auth import get_user_model
from django.core.files.storage import default_storage
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from apps.clientes.models import Cliente
from apps.descuentos.models import DescPorPlazo, Descuento
from apps.informes.models import InformeVenReserva, InformeVenta, InformeVenVenta
from apps.inventario.models import CENTAVOS, Producto
from apps.ventas.models import (
    HistorialDescuento,
    ItemReserva,
    ItemVenta,
    OrdenPago,
    Reserva,
    Venta,
    siguiente_codigo,
)

LIQUIDACION = "Liquidación de invierno"
METODOS = (Venta.MetodoPago.EFECTIVO, Venta.MetodoPago.MERCADO_PAGO)


def momento(dia, desde=time(8, 0)):
    """Una hora al azar del día, desde la indicada hasta las 19:59."""
    minutos = random.randint(desde.hour * 60 + desde.minute, 19 * 60 + 59)  # nosec B311
    return timezone.make_aware(datetime.combine(dia, time(minutos // 60, minutos % 60)))


def dia_habil(primero, ultimo):
    """Un día al azar del rango, de lunes a sábado."""
    while True:
        dia = primero + timedelta(days=random.randint(0, (ultimo - primero).days))  # nosec B311
        if dia.weekday() != 6:
            return dia


def cantidad(producto, unidades, kilos):
    """De 1 a `unidades`, o de 0,5 a `kilos` kg (de a 0,5) si es fraccionado por peso."""
    if producto.es_fraccionado and producto.tipo_medicion == Producto.TipoMedicion.PESO:
        return Decimal(random.randint(1, kilos * 2)) / 2  # nosec B311
    return Decimal(random.randint(1, unidades))  # nosec B311


def renglon(clase, producto, cuanto, descuento):
    """Un renglón de venta o de reserva, con los importes como los calcula el sistema."""
    porcentaje = descuento.porcentaje_desc if descuento else 0
    subtotal = (producto.precio_venta * cuanto).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
    monto = (subtotal * porcentaje / 100).quantize(CENTAVOS, rounding=ROUND_HALF_UP)
    return clase(
        producto=producto,
        descuento=descuento,
        cantidad=cuanto,
        precio_unit=producto.precio_venta,
        porcentaje_desc=porcentaje,
        sub_total=subtotal,
        descuento_monto=monto,
        precio_total=subtotal - monto,
        nombre_producto=producto.nombre,
        cod_producto=producto.cod_producto,
        tipo_producto=producto.tipo_producto,
    )


class Command(BaseCommand):
    help = "Carga las ventas y las reservas de ejemplo (del 01/05/2026 al 20/11/2026)."

    def add_arguments(self, parser):
        parser.add_argument(
            "--limpiar",
            action="store_true",
            help="Borra antes las ventas, las reservas y los informes.",
        )

    @transaction.atomic
    def handle(self, *args, **opciones):
        gerente, productos, clientes = self._requisitos()
        if opciones["limpiar"]:
            self._limpiar()
        elif Venta.objects.exists() or Reserva.objects.exists():
            raise CommandError("Ya hay ventas o reservas cargadas: use --limpiar.")

        # Semilla fija: cada ejecución carga exactamente lo mismo.
        random.seed(2026)
        self.gerente = gerente
        self.limite = timezone.make_aware(datetime(2026, 11, 20, 19, 59, 59))
        empaquetados = [p for p in productos if not p.es_fraccionado]
        liquidados = random.sample(empaquetados, min(30, len(empaquetados)))  # nosec B311
        liquidacion = DescPorPlazo.crear(
            liquidados,
            LIQUIDACION,
            60,
            1,
            8,
            15,
            8,
        )
        self.liquidados = set(liquidacion.productos.values_list("pk", flat=True))
        self.plazos = {}
        for plazo in DescPorPlazo.objects.filter(baja=False).prefetch_related("productos"):
            for producto in plazo.productos.all():
                self.plazos.setdefault(producto.pk, []).append(plazo)

        eventos = self._ventas(productos) + self._reservas(productos, clientes)
        # En orden de fecha: los códigos siguen el orden de las fechas.
        eventos.sort(key=lambda evento: (evento[0], evento[1]))
        comunes, reservas = [], []
        for cuando, _, accion, datos in eventos:
            if accion == "venta":
                comunes.append(self._guardar_venta(cuando, *datos))
            elif accion == "reserva":
                reservas.append(self._guardar_reserva(cuando, datos))
            else:
                self._terminar_reserva(cuando, datos)
        anuladas = self._anular(comunes)

        liquidacion.desactivar()
        self.stdout.write(
            self.style.SUCCESS(
                f"Cargadas {len(comunes)} ventas ({anuladas} anuladas) y {len(reservas)} "
                f"reservas ({Reserva.objects.filter(estado='Confirmada').count()} confirmadas)."
            )
        )

    # ########################################################################
    # LO QUE HACE FALTA Y LO QUE SE BORRA
    # ########################################################################

    def _requisitos(self):
        """El gerente, los productos activos con precio y los clientes activos."""
        Usuario = get_user_model()
        gerente = (
            Usuario.objects.filter(roles__pk=1, estado=Usuario.Estado.ACTIVO, baja=False)
            .order_by("pk")
            .first()
        )
        if gerente is None:
            raise CommandError("No hay un usuario gerente activo.")
        productos = [
            producto.obtener_inst_hija
            for producto in Producto.objects.filter(baja=False, precio_venta__gt=0).order_by("pk")
        ]
        if not productos:
            raise CommandError("No hay productos activos con precio: ejecute poblar_inventario.")
        clientes = list(Cliente.objects.filter(baja=False).order_by("pk"))
        if not clientes:
            raise CommandError("No hay clientes activos: ejecute poblar_clientes.")
        return gerente, productos, clientes

    def _limpiar(self):
        """
        Borra los informes (con sus archivos), el historial de descuentos, las
        órdenes de pago, las ventas, las reservas y la liquidación. El orden
        importa: cada tabla protege a la que apunta.
        """
        archivos = list(InformeVenta.objects.values_list("archivo", flat=True))
        InformeVenVenta.objects.all().delete()
        InformeVenReserva.objects.all().delete()
        InformeVenta.objects.all().delete()
        HistorialDescuento.objects.all().delete()
        OrdenPago.objects.all().delete()
        ItemVenta.objects.all().delete()
        Venta.objects.all().delete()
        ItemReserva.objects.all().delete()
        Reserva.objects.all().delete()
        Descuento.objects.filter(nombre_desc=LIQUIDACION).delete()
        for archivo in archivos:
            default_storage.delete(archivo)

    # ########################################################################
    # LO QUE SE CARGA
    # ########################################################################

    def _meses(self):
        """El primer y el último día de cada mes, las ventas y el rango de reservas."""
        meses = [
            (date(2026, numero, 1), date(2026, numero, monthrange(2026, numero)[1]), 50, (10, 20))
            for numero in range(5, 11)
        ]
        meses.append((date(2026, 11, 1), date(2026, 11, 20), 33, (7, 13)))
        return meses

    def _descuento(self, producto, dia):
        """El descuento por plazo que se aplica ese día al producto, el de mayor porcentaje."""
        aplicables = [d for d in self.plazos.get(producto.pk, []) if d.aplica_en(dia)]
        return max(aplicables, key=lambda d: (d.porcentaje_desc, -d.pk), default=None)

    def _ventas(self, productos):
        """Las ventas comunes, como eventos: el momento, el orden y los renglones."""
        eventos = []
        for primero, ultimo, cuantas, _ in self._meses():
            for _ in range(cuantas):
                dia = dia_habil(primero, ultimo)
                cuando = momento(dia)
                en_liquidacion = date(2026, 8, 1) <= dia <= date(2026, 8, 15)
                if en_liquidacion and random.random() < 0.5:  # nosec B311
                    # Un solo renglón, de un producto de la liquidación: queda bajo costo.
                    producto = random.choice(  # nosec B311
                        [p for p in productos if p.pk in self.liquidados]
                    )
                    elegidos = [producto]
                else:
                    # Los productos de la liquidación solo se venden con ella.
                    candidatos = [
                        p for p in productos if not (en_liquidacion and p.pk in self.liquidados)
                    ]
                    elegidos = random.sample(candidatos, random.randint(1, 5))  # nosec B311
                renglones = [
                    renglon(ItemVenta, p, cantidad(p, 10, 5), self._descuento(p, dia))
                    for p in elegidos
                ]
                metodo = random.choice(METODOS)  # nosec B311
                eventos.append((cuando, 1, "venta", (renglones, metodo)))
        return eventos

    def _reservas(self, productos, clientes):
        """Las reservas, como eventos: hacerlas y, después, confirmarlas o anularlas."""
        hechas = []
        for primero, ultimo, _, (minimo, maximo) in self._meses():
            for _ in range(random.randint(minimo, maximo)):  # nosec B311
                # Un día con productos en un descuento por plazo (sin la liquidación).
                for _ in range(100):
                    dia = dia_habil(primero, ultimo)
                    candidatos = [
                        p
                        for p in productos
                        if p.pk not in self.liquidados and self._descuento(p, dia)
                    ]
                    if candidatos:
                        break
                else:
                    continue
                elegidos = random.sample(  # nosec B311
                    candidatos, random.randint(1, min(3, len(candidatos)))  # nosec B311
                )
                renglones = [
                    renglon(ItemReserva, p, cantidad(p, 5, 2), self._descuento(p, dia))
                    for p in elegidos
                ]
                hechas.append(
                    {
                        "cliente": random.choice(clientes),  # nosec B311
                        "reservado": momento(dia),
                        "renglones": renglones,
                    }
                )

        confirmadas = set(random.sample(range(len(hechas)), round(len(hechas) * 0.8)))  # nosec B311
        eventos = []
        anuladas = 0
        for numero, datos in enumerate(hechas):
            reservado = datos["reservado"]
            if numero in confirmadas:
                datos["final"] = "confirmar"
                datos["metodo"] = random.choice(METODOS)  # nosec B311
                fin = reservado + timedelta(minutes=random.randint(10, 48 * 60))  # nosec B311
            else:
                anuladas += 1
                datos["final"] = "anular"
                if anuladas % 2:
                    fin = reservado + timedelta(minutes=random.randint(60, 47 * 60))  # nosec B311
                else:
                    fin = reservado + timedelta(hours=48)
            if fin > self.limite:
                fin = reservado + (self.limite - reservado) / 2
            eventos.append((reservado, 0, "reserva", datos))
            eventos.append((fin, 2, "fin", datos))
        return eventos

    def _guardar_venta(self, cuando, renglones, metodo):
        return Venta.guardar_venta(self.gerente, renglones, metodo, None, cuando, uuid.uuid4())

    def _guardar_reserva(self, cuando, datos):
        renglones = datos["renglones"]
        subtotal = sum((r.sub_total for r in renglones), Decimal("0"))
        descuento = sum((r.descuento_monto for r in renglones), Decimal("0"))
        reserva = Reserva(
            cod_reserva=siguiente_codigo(Reserva, "RVA"),
            cliente=datos["cliente"],
            fecha_hora_reservado=cuando,
            subtotal=subtotal,
            descuento_total=descuento,
            precio_total=subtotal - descuento,
            estado=Reserva.Estado.PENDIENTE,
        )
        reserva.full_clean()
        reserva.save()
        for item in renglones:
            item.reserva = reserva
            item.full_clean()
            item.save()
        datos["reserva"] = reserva
        return reserva

    def _terminar_reserva(self, cuando, datos):
        """Confirma la reserva (genera su venta) o la anula, en ese momento."""
        reserva = datos["reserva"]
        if datos["final"] == "confirmar":
            reserva.registrar_venta(self.gerente, datos["metodo"], cuando, uuid.uuid4())
        else:
            reserva.estado = Reserva.Estado.ANULADA
            reserva.fecha_hora_finalizacion = cuando
            reserva.full_clean()
            reserva.save(update_fields=["estado", "fecha_hora_finalizacion"])

    def _anular(self, comunes):
        """
        Anula el 5 % de las ventas comunes, entre 0 y 10 días después de la
        venta, de lunes a sábado de 8:00 a 19:59, sin pasar del 20/11: la mitad
        por devolución, un tercio por mercadería defectuosa y el resto por otra
        razón, con la pérdida por anulación como la calcula el sistema.
        """
        cuantas = round(len(comunes) * 0.05)
        razones = [Venta.RazonAnulacion.DEVOLUCION] * (cuantas // 2) + [
            Venta.RazonAnulacion.MERCADERIA_DEFECTUOSA
        ] * (cuantas // 3)
        razones += [Venta.RazonAnulacion.OTRO] * (cuantas - len(razones))
        random.shuffle(razones)  # nosec B311

        anuladas = 0
        for venta in random.sample(comunes, len(comunes)):  # nosec B311
            if anuladas == cuantas:
                break
            cuando = self._momento_de_anular(venta)
            if cuando is None:
                continue
            razon = razones[anuladas]
            venta.estado = Venta.Estado.ANULADA
            venta.razon_anulacion = razon
            venta.notas_anulacion = (
                "Anulada a pedido del cliente." if razon == Venta.RazonAnulacion.OTRO else None
            )
            venta.fecha_hora_anulacion = cuando
            venta.perdida_anulacion = (
                Decimal("0.00")
                if razon == Venta.RazonAnulacion.DEVOLUCION
                else venta.precio_total - venta.ganancia + venta.perdida
            )
            venta.full_clean()
            venta.save()
            anuladas += 1
        return anuladas

    def _momento_de_anular(self, venta):
        """Un momento para anular la venta, o None si no hay ninguno posible."""
        vendida = timezone.localtime(venta.fecha_hora)
        for dias in random.sample(range(11), 11):  # nosec B311
            dia = vendida.date() + timedelta(days=dias)
            if dia.weekday() == 6 or dia > date(2026, 11, 20):
                continue
            desde = time(8, 0)
            if dias == 0:
                siguiente = vendida + timedelta(minutes=1)
                if siguiente.date() != dia or siguiente.time() > time(19, 59):
                    continue
                desde = siguiente.time().replace(second=0, microsecond=0)
            return momento(dia, desde)
        return None
