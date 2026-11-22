"""
La fecha y la pérdida de la anulación de la venta, y las fechas de la reserva.

Una venta anulada conserva su ganancia y su pérdida: lo que se pierde al anular
va aparte, con la fecha de la anulación. La reserva guarda cuándo se hizo y
cuándo se confirmó o se anuló.

Los datos que ya existen se completan para que las reglas nuevas no fallen: a
una venta anulada se le pone como fecha de anulación la de la venta y su
pérdida pasa a la pérdida por anulación; a una reserva confirmada, la fecha de
su venta, y a una anulada, la de la reserva. Deshacer la migración devuelve las
ventas anuladas como estaban.
"""

from decimal import Decimal

import django.core.validators
from django.db import migrations, models


def completar(apps, schema_editor):
    Venta = apps.get_model("ventas", "Venta")
    Reserva = apps.get_model("ventas", "Reserva")
    for venta in Venta.objects.filter(estado="Anulada"):
        venta.fecha_hora_anulacion = venta.fecha_hora
        venta.perdida_anulacion = venta.perdida
        venta.perdida = Decimal("0.00")
        venta.save(update_fields=["fecha_hora_anulacion", "perdida_anulacion", "perdida"])
    for reserva in Reserva.objects.exclude(estado="Pendiente"):
        venta = Venta.objects.filter(reserva=reserva).first()
        if reserva.estado == "Confirmada" and venta is not None:
            reserva.fecha_hora_finalizacion = venta.fecha_hora
        else:
            reserva.fecha_hora_finalizacion = reserva.fecha_hora_reservado
        reserva.save(update_fields=["fecha_hora_finalizacion"])


def devolver(apps, schema_editor):
    Venta = apps.get_model("ventas", "Venta")
    for venta in Venta.objects.filter(estado="Anulada"):
        venta.perdida = venta.perdida_anulacion
        venta.ganancia = Decimal("0.00")
        venta.save(update_fields=["perdida", "ganancia"])


class Migration(migrations.Migration):

    dependencies = [
        ("ventas", "0006_orden_pago_reserva"),
    ]

    operations = [
        migrations.RemoveConstraint(model_name="venta", name="venta_anulada_sin_ganancia"),
        migrations.RemoveConstraint(model_name="venta", name="venta_devolucion_sin_perdida"),
        migrations.RemoveConstraint(model_name="venta", name="venta_importes_no_negativos"),
        migrations.RenameField(
            model_name="reserva", old_name="fecha_hora", new_name="fecha_hora_reservado"
        ),
        migrations.AddField(
            model_name="reserva",
            name="fecha_hora_finalizacion",
            field=models.DateTimeField(
                blank=True, null=True, verbose_name="fecha y hora de finalización"
            ),
        ),
        migrations.AddField(
            model_name="venta",
            name="fecha_hora_anulacion",
            field=models.DateTimeField(
                blank=True, null=True, verbose_name="fecha y hora de anulación"
            ),
        ),
        migrations.AddField(
            model_name="venta",
            name="perdida_anulacion",
            field=models.DecimalField(
                decimal_places=2,
                default=Decimal("0.00"),
                max_digits=10,
                validators=[
                    django.core.validators.MinValueValidator(
                        Decimal("0.00"), "El importe no puede ser negativo."
                    )
                ],
                verbose_name="pérdida por anulación",
            ),
        ),
        migrations.RunPython(completar, devolver),
        migrations.AddConstraint(
            model_name="reserva",
            constraint=models.CheckConstraint(
                condition=models.Q(
                    models.Q(("estado", "Pendiente"), ("fecha_hora_finalizacion__isnull", True)),
                    models.Q(
                        models.Q(("estado", "Pendiente"), _negated=True),
                        ("fecha_hora_finalizacion__isnull", False),
                    ),
                    _connector="OR",
                ),
                name="reserva_finalizacion_segun_estado",
            ),
        ),
        migrations.AddConstraint(
            model_name="venta",
            constraint=models.CheckConstraint(
                condition=models.Q(
                    ("descuento_total__gte", 0),
                    ("ganancia__gte", 0),
                    ("perdida__gte", 0),
                    ("perdida_anulacion__gte", 0),
                    ("precio_total__gte", 0),
                    ("subtotal__gte", 0),
                ),
                name="venta_importes_no_negativos",
            ),
        ),
        migrations.AddConstraint(
            model_name="venta",
            constraint=models.CheckConstraint(
                condition=models.Q(
                    models.Q(
                        ("estado", "Exitosa"),
                        ("fecha_hora_anulacion__isnull", True),
                        ("perdida_anulacion", 0),
                    ),
                    models.Q(("estado", "Anulada"), ("fecha_hora_anulacion__isnull", False)),
                    _connector="OR",
                ),
                name="venta_anulacion_segun_estado",
            ),
        ),
        migrations.AddConstraint(
            model_name="venta",
            constraint=models.CheckConstraint(
                condition=models.Q(
                    models.Q(("razon_anulacion", "Devolución"), _negated=True),
                    ("perdida_anulacion", 0),
                    _connector="OR",
                ),
                name="venta_devolucion_sin_perdida",
            ),
        ),
    ]
