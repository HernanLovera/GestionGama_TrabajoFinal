"""
Pruebas del modelo del módulo de Informes — Gestión Gama.

Pruebas del modelo (paso 1 del plan): los datos del informe y sus
combinaciones válidas, sus ventas y sus reservas, y que nada de lo que usa un
informe se pueda borrar.

Fuentes: CU-54, CU-55; CO-66; RF-16; el modelo relacional (InformeVenta,
InformeVen_Venta) y las decisiones del autor D-1047 a D-1049 y D-1051.

"Validar" es la validación completa del modelo (full_clean): los errores de
las combinaciones se verifican por el dato en el que se informan. "Guardar sin
validar" escribe directamente en la base, para verificar sus restricciones:
cada valor que la validación rechaza también lo rechaza la base (D-1051).
"""

from datetime import date

import pytest
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.db import DatabaseError, IntegrityError, transaction
from django.db.models import ProtectedError

from apps.informes.models import InformeVenReserva, InformeVenta, InformeVenVenta
from apps.ventas.models import Reserva, Venta

from .conftest import datos_informe, en_hora, guardar_informe, manual

pytestmark = pytest.mark.django_db

CONTENIDO = b"%PDF-1.7 informe de prueba"


def campos_con_error(instancia):
    """Valida la instancia, que debe rechazarse, y devuelve los datos con error."""
    with pytest.raises(ValidationError) as error:
        instancia.full_clean()
    return set(error.value.message_dict)


def rechaza_la_base(instancia, error=IntegrityError):
    """Guarda la instancia sin validar: la base debe rechazarla."""
    with pytest.raises(error), transaction.atomic():
        instancia.save()


def un_informe(numero=1, **cambios):
    """Un informe sin guardar, con los datos válidos y esos cambios."""
    return InformeVenta(**datos_informe(numero, **cambios))


def ventas_de(informe):
    return {v.venta for v in InformeVenVenta.objects.filter(informe=informe)}


def reservas_de(informe):
    return {r.reserva for r in InformeVenReserva.objects.filter(informe=informe)}


# ############################################################################
# 1. EL INFORME — D-1047, D-1048
# ############################################################################


class TestElInforme:
    def test_guardar_un_informe_automatico_y_uno_manual(
        self, gerente, ventas, reservas, archivos_temporales
    ):
        """[CP-1959]"""
        # Paso 1: el automático de octubre, con su archivo, sus ventas y sus reservas.
        automatico = un_informe(archivo=None)
        automatico.archivo = ContentFile(CONTENIDO, name="INF-00000001.pdf")
        automatico.full_clean()
        automatico.save()
        for venta in ventas:
            InformeVenVenta.objects.create(informe=automatico, venta=venta)
        for reserva in reservas:
            InformeVenReserva.objects.create(informe=automatico, reserva=reserva)

        automatico.refresh_from_db()
        assert (automatico.cod_informe, automatico.usuario, automatico.es_automatico) == (
            "INF-00000001",
            None,
            True,
        )
        assert automatico.fecha_hora_creacion == en_hora(1, 11, 0)
        assert (automatico.periodo_desde, automatico.periodo_hasta) == (
            date(2026, 10, 1),
            date(2026, 10, 31),
        )
        assert automatico.archivo.name == "informes/INF-00000001.pdf"
        assert (archivos_temporales / "informes" / "INF-00000001.pdf").read_bytes() == CONTENIDO
        with automatico.archivo.open("rb") as archivo:
            assert archivo.read() == CONTENIDO
        assert ventas_de(automatico) == set(ventas)
        assert reservas_de(automatico) == set(reservas)

        # Paso 2: el manual de mayo a octubre, de la gerente.
        manual_ = un_informe(
            2,
            periodo_desde=date(2026, 5, 1),
            periodo_hasta=date(2026, 10, 31),
            archivo=None,
            **manual(gerente),
        )
        manual_.archivo = ContentFile(CONTENIDO, name="INF-00000002.pdf")
        manual_.full_clean()
        manual_.save()

        manual_.refresh_from_db()
        assert (manual_.cod_informe, manual_.usuario, manual_.es_automatico) == (
            "INF-00000002",
            gerente,
            False,
        )
        assert manual_.fecha_hora_creacion == en_hora(20, 11, 22, 5)
        assert (manual_.periodo_desde, manual_.periodo_hasta) == (
            date(2026, 5, 1),
            date(2026, 10, 31),
        )
        assert manual_.archivo.name == "informes/INF-00000002.pdf"
        assert ventas_de(manual_) == set()
        assert reservas_de(manual_) == set()

    @pytest.mark.parametrize(
        "codigo",
        ["INF-1", "INF-000000001", "inf-00000002", "PED-00000002", "INF-0000000a"],
    )
    def test_el_codigo_del_informe(self, codigo):
        """[CP-1960] paso 1"""
        assert "cod_informe" in campos_con_error(un_informe(cod_informe=codigo))
        rechaza_la_base(un_informe(cod_informe=codigo))

    def test_un_codigo_valido_y_unico(self):
        """[CP-1960] pasos 1 y 2"""
        un_informe(2).full_clean()
        guardar_informe()

        repetido = un_informe(archivo="informes/otro.pdf")
        assert "cod_informe" in campos_con_error(repetido)
        rechaza_la_base(repetido)
        assert InformeVenta.objects.count() == 1

    def test_el_usuario_y_el_informe_automatico(self, gerente):
        """[CP-1961]"""
        # Paso 1: manual sin usuario.
        sin_usuario = un_informe(es_automatico=False)
        assert "usuario" in campos_con_error(sin_usuario)
        rechaza_la_base(sin_usuario)

        # Paso 2: automático con usuario.
        con_usuario = un_informe(usuario=gerente)
        assert "usuario" in campos_con_error(con_usuario)
        rechaza_la_base(con_usuario)
        assert InformeVenta.objects.count() == 0

    @pytest.mark.parametrize(
        ("desde", "hasta", "dato"),
        [
            (date(2026, 10, 2), date(2026, 10, 31), "periodo_desde"),
            (date(2026, 10, 1), date(2026, 10, 30), "periodo_hasta"),
            (date(2026, 10, 1), date(2026, 11, 1), "periodo_hasta"),
            (date(2028, 2, 1), date(2028, 2, 28), "periodo_hasta"),
            (date(2026, 11, 1), date(2026, 10, 31), "periodo_hasta"),
        ],
    )
    def test_un_periodo_invalido(self, desde, hasta, dato):
        """[CP-1962] pasos 1 y 2"""
        informe = un_informe(periodo_desde=desde, periodo_hasta=hasta)
        assert dato in campos_con_error(informe)
        rechaza_la_base(informe)
        assert InformeVenta.objects.count() == 0

    def test_los_periodos_validos(self):
        """[CP-1962] paso 3"""
        periodos = [
            (date(2026, 10, 1), date(2026, 10, 31)),
            (date(2026, 5, 1), date(2026, 10, 31)),
            (date(2027, 2, 1), date(2027, 2, 28)),
            (date(2028, 2, 1), date(2028, 2, 29)),
            (date(2026, 4, 1), date(2026, 4, 30)),
            (date(2025, 12, 1), date(2026, 1, 31)),
        ]
        for numero, (desde, hasta) in enumerate(periodos, start=1):
            informe = un_informe(numero, periodo_desde=desde, periodo_hasta=hasta)
            informe.full_clean()
            informe.save()
        guardados = InformeVenta.objects.order_by("cod_informe")
        assert [(i.periodo_desde, i.periodo_hasta) for i in guardados] == periodos

    @pytest.mark.parametrize(
        ("dato", "valor"),
        [
            ("fecha_hora_creacion", None),
            ("periodo_desde", None),
            ("periodo_hasta", None),
            ("archivo", ""),
        ],
    )
    def test_los_datos_obligatorios(self, dato, valor):
        """[CP-1963] paso 1"""
        informe = un_informe(**{dato: valor})
        assert dato in campos_con_error(informe)
        rechaza_la_base(informe)
        assert InformeVenta.objects.count() == 0

    def test_el_largo_del_archivo(self):
        """[CP-1963] pasos 2 y 3"""
        # Paso 2: 201 caracteres, con la carpeta.
        largo = un_informe(archivo="informes/" + "a" * 188 + ".pdf")
        assert len(largo.archivo.name) == 201
        assert "archivo" in campos_con_error(largo)
        rechaza_la_base(largo, DatabaseError)
        assert InformeVenta.objects.count() == 0

        # Paso 3: 200 caracteres.
        justo = un_informe(archivo="informes/" + "a" * 187 + ".pdf")
        assert len(justo.archivo.name) == 200
        justo.full_clean()
        justo.save()
        justo.refresh_from_db()
        assert justo.archivo.name == "informes/" + "a" * 187 + ".pdf"


# ############################################################################
# 2. LAS VENTAS Y LAS RESERVAS DEL INFORME — D-1048
# ############################################################################


class TestLasVentasYLasReservas:
    def test_las_ventas_y_las_reservas_del_informe(self, gerente, ventas, reservas):
        """[CP-1964]"""
        venta, reserva = ventas[0], reservas[0]
        primero = guardar_informe(ventas=[venta], reservas=[reserva])

        # Paso 1: la misma venta otra vez.
        repetida = InformeVenVenta(informe=primero, venta=venta)
        with pytest.raises(ValidationError):
            repetida.full_clean()
        rechaza_la_base(repetida)

        # Paso 2: la misma reserva otra vez.
        repetida = InformeVenReserva(informe=primero, reserva=reserva)
        with pytest.raises(ValidationError):
            repetida.full_clean()
        rechaza_la_base(repetida)
        assert (ventas_de(primero), reservas_de(primero)) == ({venta}, {reserva})

        # Paso 3: las mismas, en otro informe del mismo período.
        segundo = guardar_informe(2, **manual(gerente))
        otra_venta = InformeVenVenta(informe=segundo, venta=venta)
        otra_venta.full_clean()
        otra_venta.save()
        otra_reserva = InformeVenReserva(informe=segundo, reserva=reserva)
        otra_reserva.full_clean()
        otra_reserva.save()
        assert (ventas_de(segundo), reservas_de(segundo)) == ({venta}, {reserva})
        assert (ventas_de(primero), reservas_de(primero)) == ({venta}, {reserva})


# ############################################################################
# 3. NADA SE BORRA — D-1049
# ############################################################################


class TestNadaSeBorra:
    def test_lo_que_usa_un_informe_no_se_borra(self, gerente, ventas, reservas):
        """[CP-1965]"""
        # Cada protección se prueba sola (mutación 1 de informes, respuesta 705):
        # el primero, solo con una venta; el segundo, solo con una reserva; el
        # tercero, de la gerente, sin ventas ni reservas.
        venta, reserva = ventas[0], reservas[0]
        primero = guardar_informe(ventas=[venta])
        segundo = guardar_informe(2, reservas=[reserva])
        tercero = guardar_informe(3, **manual(gerente))

        # Paso 1: la gerente.
        with pytest.raises(ProtectedError), transaction.atomic():
            gerente.delete()
        # Paso 2: la venta y la reserva.
        with pytest.raises(ProtectedError), transaction.atomic():
            venta.delete()
        with pytest.raises(ProtectedError), transaction.atomic():
            reserva.delete()
        # Pasos 3 y 4: los informes.
        with pytest.raises(ProtectedError), transaction.atomic():
            primero.delete()
        with pytest.raises(ProtectedError), transaction.atomic():
            segundo.delete()

        assert type(gerente).objects.filter(pk=gerente.pk).exists()
        assert Venta.objects.filter(pk=venta.pk).exists()
        assert Reserva.objects.filter(pk=reserva.pk).exists()
        assert InformeVenta.objects.count() == 3
        assert (ventas_de(primero), reservas_de(primero)) == ({venta}, set())
        assert (ventas_de(segundo), reservas_de(segundo)) == (set(), {reserva})
        tercero.refresh_from_db()
        assert tercero.usuario == gerente
