"""
Formularios del módulo de Auditoría — Gestión Gama.
"""

from django import forms
from django.contrib.auth import get_user_model
from django.db.models import CharField
from django.db.models.functions import Cast
from django.utils import timezone

from .models import LogAuditoria

TODOS = ("", "Todos")
SISTEMA = "sistema"


class FiltroLogsForm(forms.Form):
    """
    La búsqueda y los filtros de la lista de logs: el texto buscado en el ID,
    el tipo de operación, el módulo, un día (el del campo de fecha, en formato
    aaaa-mm-dd) y el usuario ("sistema", para los logs sin usuario, o el
    número de un usuario). Llegan en la dirección y pueden escribirse a mano,
    así que ningún valor da error: el texto se toma sin los espacios de los
    extremos, y un valor que no se puede validar no restringe.
    """

    q = forms.CharField(required=False)
    tipo = forms.ChoiceField(required=False, choices=[TODOS, *LogAuditoria.Tipo.choices])
    modulo = forms.ChoiceField(required=False, choices=[TODOS, *LogAuditoria.Modulo.choices])
    fecha = forms.DateField(required=False, input_formats=["%Y-%m-%d"])
    usuario = forms.ChoiceField(required=False)

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        # Todos los usuarios, también los dados de baja: sus operaciones
        # siguen en los logs. Se leen al armar el formulario, no al cargar el
        # módulo, para que la lista esté al día.
        usuarios = get_user_model().objects.order_by("apellido_usuario", "nombre_usuario", "pk")
        self.fields["usuario"].choices = [
            TODOS,
            (SISTEMA, "Sistema"),
            *(
                (
                    str(usuario.pk),
                    f"{usuario.apellido_usuario}, {usuario.nombre_usuario}"
                    + (" (dado de baja)" if usuario.baja else ""),
                )
                for usuario in usuarios
            ),
        ]

    def filtros(self):
        """Los filtros validados; lo que no se pudo validar, vacío."""
        self.is_valid()
        return {
            "q": "",
            "tipo": "",
            "modulo": "",
            "fecha": None,
            "usuario": "",
            **self.cleaned_data,
        }

    def filtrar(self, logs):
        """Los logs que cumplen todos los filtros validados y la búsqueda."""
        filtros = self.filtros()
        if filtros["q"]:
            # El ID es un número: un texto que no lo es no coincide con ninguno.
            if not filtros["q"].isdigit():
                return logs.none()
            logs = logs.annotate(id_en_texto=Cast("pk", CharField())).filter(
                id_en_texto__contains=filtros["q"]
            )
        if filtros["tipo"]:
            logs = logs.filter(tipo_operacion=filtros["tipo"])
        if filtros["modulo"]:
            logs = logs.filter(modulo=filtros["modulo"])
        if filtros["fecha"]:
            # El día se toma en la hora local: __date convierte la fecha y hora
            # guardada a la zona horaria del sistema antes de comparar.
            logs = logs.filter(fecha_hora__date=filtros["fecha"])
        if filtros["usuario"] == SISTEMA:
            logs = logs.filter(usuario__isnull=True)
        elif filtros["usuario"]:
            logs = logs.filter(usuario_id=filtros["usuario"])
        return logs


class FiltroReportesForm(forms.Form):
    """
    La búsqueda y el filtro de la lista de reportes: el texto buscado en el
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

    def filtrar(self, reportes):
        """Los reportes que cumplen el filtro y la búsqueda validados."""
        filtros = self.filtros()
        if filtros["q"]:
            reportes = reportes.filter(cod_reporte__icontains=filtros["q"])
        if filtros["fecha"]:
            # El día se toma en la hora local: __date convierte la fecha y hora
            # guardada a la zona horaria del sistema antes de comparar.
            reportes = reportes.filter(fecha_hora_creacion__date=filtros["fecha"])
        return reportes


class PeriodoReporteForm(forms.Form):
    """
    El rango del reporte de auditoría: la fecha de inicio y la de finalización,
    elegidas con el calendario del navegador (llegan en formato aaaa-mm-dd).
    Las dos pueden ser hoy; ninguna, posterior. No hay un largo mínimo ni
    máximo. Una fecha que no existe o que no se puede leer (escrita a mano en
    la dirección) no es válida.
    """

    fecha_inicio = forms.DateField(
        label="Fecha de inicio",
        input_formats=["%Y-%m-%d"],
        error_messages={
            "required": "Ingrese la fecha de inicio.",
            "invalid": "La fecha de inicio no es una fecha válida.",
        },
    )
    fecha_finalizacion = forms.DateField(
        label="Fecha de finalización",
        input_formats=["%Y-%m-%d"],
        error_messages={
            "required": "Ingrese la fecha de finalización.",
            "invalid": "La fecha de finalización no es una fecha válida.",
        },
    )

    def clean(self):
        datos = super().clean()
        inicio, fin = datos.get("fecha_inicio"), datos.get("fecha_finalizacion")
        if inicio is None or fin is None:
            return datos
        if inicio > fin:
            raise forms.ValidationError(
                "La fecha de inicio no puede ser posterior a la de finalización."
            )
        if fin > timezone.localdate():
            raise forms.ValidationError("El rango no puede incluir fechas posteriores a hoy.")
        return datos
