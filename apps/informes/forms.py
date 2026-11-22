"""
Formularios del módulo de Informes — Gestión Gama.
"""

import re
from datetime import date, timedelta

from django import forms
from django.utils import timezone

from .graficos import MESES


class FiltroInformesForm(forms.Form):
    """
    La búsqueda y el filtro de la lista de informes: el texto buscado en el
    código y un día de creación (el del campo de fecha, en formato aaaa-mm-dd).
    Llegan en la dirección y pueden escribirse a mano, así que ningún valor da
    error: el texto se toma sin los espacios de los extremos, y un valor que no
    se puede validar no restringe.
    """

    q = forms.CharField(required=False)
    fecha = forms.DateField(required=False, input_formats=["%Y-%m-%d"])

    def filtros(self):
        """Los filtros validados; lo que no se pudo validar, vacío."""
        self.is_valid()
        return {"q": "", "fecha": None, **self.cleaned_data}


class PeriodoInformeForm(forms.Form):
    """
    El período del informe a pedido: el mes de inicio y el de finalización, en
    formato MM/AAAA (dos dígitos de mes y cuatro de año). El período abarca de
    2 a 12 meses y solo meses terminados: el último que se puede pedir es el
    anterior al actual. No hay un año mínimo: un período antiguo da un informe
    sin operaciones.

    Validado, cleaned_data trae además "desde" (el primer día del mes de
    inicio) y "hasta" (el último día del mes de finalización).
    """

    mes_inicio = forms.CharField(
        label="Mes de inicio", error_messages={"required": "Ingrese el mes de inicio."}
    )
    mes_finalizacion = forms.CharField(
        label="Mes de finalización",
        error_messages={"required": "Ingrese el mes de finalización."},
    )

    def clean_mes_inicio(self):
        return self._primer_dia(self.cleaned_data["mes_inicio"], "El mes de inicio")

    def clean_mes_finalizacion(self):
        return self._primer_dia(self.cleaned_data["mes_finalizacion"], "El mes de finalización")

    @staticmethod
    def _primer_dia(texto, nombre):
        """El primer día del mes escrito como MM/AAAA, o el error del campo."""
        if not re.fullmatch(r"[0-9]{2}/[0-9]{4}", texto):
            raise forms.ValidationError(f"{nombre} debe tener el formato MM/AAAA.")
        mes, anio = int(texto[:2]), int(texto[3:])
        if not 1 <= mes <= 12:
            raise forms.ValidationError(f"{nombre} debe estar entre 01 y 12.")
        if anio == 0:
            # El año 0000 no existe en el calendario.
            raise forms.ValidationError(f"{nombre} debe tener el formato MM/AAAA.")
        return date(anio, mes, 1)

    def clean(self):
        datos = super().clean()
        inicio, fin = datos.get("mes_inicio"), datos.get("mes_finalizacion")
        if inicio is None or fin is None:
            return datos

        meses = (fin.year - inicio.year) * 12 + fin.month - inicio.month + 1
        if inicio > fin:
            raise forms.ValidationError(
                "El mes de inicio no puede ser posterior al de finalización."
            )
        if not 2 <= meses <= 12:
            raise forms.ValidationError("El período debe abarcar de 2 a 12 meses.")
        if fin >= timezone.localdate().replace(day=1):
            raise forms.ValidationError("El período solo puede incluir meses terminados.")

        siguiente = date(fin.year + fin.month // 12, fin.month % 12 + 1, 1)
        datos["desde"] = inicio
        datos["hasta"] = siguiente - timedelta(days=1)
        return datos

    def meses_en_texto(self):
        """El primer y el último mes como se leen en los textos: "mayo del 2026"."""
        return tuple(
            f"{MESES[dia.month - 1].lower()} del {dia.year}"
            for dia in (self.cleaned_data["desde"], self.cleaned_data["hasta"])
        )
