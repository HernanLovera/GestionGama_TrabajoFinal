"""
Crea en Mercado Pago la sucursal y la caja en las que se cobra con el QR.

    python manage.py configurar_mercadopago

Se corre una sola vez, con el token de MERCADOPAGO_ACCESS_TOKEN (el de las
credenciales de prueba): lee el usuario de la cuenta, crea la sucursal "Gama
ferretería" y su caja "Caja 1" (GAMA001CAJA1), y termina indicando qué cargar
en MERCADOPAGO_CAJA. Los datos de la sucursal son de ejemplo y fijos, no los
reales de la ferretería. Si la caja ya existe, lo informa y no crea otra.
"""

import uuid

from django.conf import settings
from django.core.management.base import BaseCommand

from apps.ventas.mercadopago import FallaMercadoPago, pedir_a_mercadopago

CAJA = "GAMA001CAJA1"
HORARIO = [{"open": "08:00", "close": "12:00"}, {"open": "16:00", "close": "20:00"}]
DIAS = ("monday", "tuesday", "wednesday", "thursday", "friday", "saturday")


class Command(BaseCommand):
    help = "Crea en Mercado Pago la sucursal y la caja en las que se cobra con el QR."

    def handle(self, *args, **opciones):
        if not settings.MERCADOPAGO_ACCESS_TOKEN:
            self.stderr.write(
                "Falta MERCADOPAGO_ACCESS_TOKEN en el .env: no se creó nada en Mercado Pago."
            )
            return
        try:
            usuario = pedir_a_mercadopago("GET", "/users/me")["id"]
            existentes = pedir_a_mercadopago("GET", "/pos", consulta={"external_id": CAJA})
            if existentes.get("results"):
                self.stdout.write(f"La caja {CAJA} ya existe en Mercado Pago: no se creó otra.")
                return
            sucursal = pedir_a_mercadopago(
                "POST",
                f"/users/{usuario}/stores",
                cuerpo={
                    "name": "Gama ferretería",
                    "external_id": "GAMA001",
                    "business_hours": {dia: HORARIO for dia in DIAS},
                    "location": {
                        "street_name": "Calle de Ejemplo",
                        "street_number": "1234",
                        "city_name": "Posadas",
                        "state_name": "Misiones",
                        "latitude": -27.3671,
                        "longitude": -55.8961,
                        "reference": "Datos de ejemplo",
                    },
                },
            )
            pedir_a_mercadopago(
                "POST",
                "/v2/pos",
                cuerpo={
                    "name": "Caja 1",
                    "store_id": str(sucursal["id"]),
                    "external_id": CAJA,
                    "config": {"qr": {"operating_mode": "pdv"}},
                },
                idempotencia=str(uuid.uuid4()),
            )
        except (FallaMercadoPago, KeyError) as falla:
            self.stderr.write(f"No se pudo configurar Mercado Pago: {falla}")
            return
        self.stdout.write(f"Caja creada: {CAJA}. Cargue MERCADOPAGO_CAJA={CAJA} en el .env.")
