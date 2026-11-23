"""
Modelo del módulo de Informes — Gestión Gama.

Un informe de ventas de un período de uno o más meses completos, con su PDF y
las ventas y reservas que entraron en él. El automático lo genera el sistema
cada mes, sin usuario; el manual lo genera el gerente. Un informe es una foto
del momento en que se generó: no se modifica ni se borra, y puede haber más de
uno del mismo período.
"""

from datetime import timedelta

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.db.models import DateField, ExpressionWrapper, F, Q
from django.db.models.functions import ExtractDay
from django.db.models.lookups import Exact
from django.utils import timezone


class InformeVenta(models.Model):
    """Informe de ventas de un período, con su archivo PDF."""

    cod_informe = models.CharField(
        "código",
        max_length=30,
        unique=True,
        # El código lo genera el sistema: el formato se controla solo como
        # protección, como en los pedidos, las consultas, las ventas y las reservas.
        validators=[RegexValidator(r"\AINF-[0-9]{8}\Z", "El código debe ser INF- y ocho dígitos.")],
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        null=True,
        blank=True,
        related_name="informes",
        verbose_name="usuario",
    )
    es_automatico = models.BooleanField("automático", default=False)
    fecha_hora_creacion = models.DateTimeField("fecha y hora de creación")
    periodo_desde = models.DateField("comienzo del período")
    periodo_hasta = models.DateField("fin del período")
    # La carpeta de los informes no se publica: el PDF solo se ve y se descarga
    # desde la pantalla de informes.
    archivo = models.FileField("archivo", upload_to="informes/", max_length=200)

    class Meta:
        verbose_name = "Informe de ventas"
        verbose_name_plural = "Informes de ventas"
        constraints = [
            models.CheckConstraint(
                condition=Q(cod_informe__regex=r"^INF-[0-9]{8}$"),
                name="informe_codigo_valido",
            ),
            # Sin usuario solo el automático.
            models.CheckConstraint(
                condition=Q(usuario__isnull=True, es_automatico=True)
                | Q(usuario__isnull=False, es_automatico=False),
                name="informe_usuario_segun_automatico",
            ),
            models.CheckConstraint(
                condition=Q(periodo_desde__day=1),
                name="informe_periodo_desde_primer_dia",
            ),
            # El día siguiente al fin es el primero de un mes: el fin es el
            # último día de su mes.
            models.CheckConstraint(
                condition=Exact(
                    ExtractDay(
                        ExpressionWrapper(
                            F("periodo_hasta") + timedelta(days=1), output_field=DateField()
                        )
                    ),
                    1,
                ),
                name="informe_periodo_hasta_ultimo_dia",
            ),
            models.CheckConstraint(
                condition=Q(periodo_desde__lte=F("periodo_hasta")),
                name="informe_periodo_ordenado",
            ),
            models.CheckConstraint(
                condition=~Q(archivo=""),
                name="informe_con_archivo",
            ),
        ]

    def __str__(self):
        return self.cod_informe

    @property
    def nombre_del_periodo(self):
        """
        El período como se muestra en la lista: "Octubre 2026" si es de un mes;
        "Mayo 2026 a Octubre 2026" si es de varios. Los meses se nombran como
        en el PDF y en el correo del informe.
        """
        from .graficos import MESES

        desde = f"{MESES[self.periodo_desde.month - 1]} {self.periodo_desde.year}"
        hasta = f"{MESES[self.periodo_hasta.month - 1]} {self.periodo_hasta.year}"
        return desde if desde == hasta else f"{desde} a {hasta}"

    @classmethod
    def generar(cls, desde, hasta, usuario=None):
        """
        Genera y guarda el informe del período: calcula los datos y los
        gráficos, arma el PDF y guarda el informe con el código siguiente, la
        fecha y hora del momento, el archivo y sus ventas y reservas. Sin
        usuario es el automático. Devuelve el informe.

        Todo pasa en una transacción, después de tomar el código (que lleva el
        PDF): si el PDF o el guardado fallan, no queda nada guardado, tampoco
        el archivo.
        """
        from weasyprint import HTML

        from apps.ventas.models import siguiente_codigo

        from .auditoria import registrar_informe
        from .graficos import graficos_del_informe
        from .pdf import html_del_informe
        from .servicios import datos_del_informe

        fecha_hora = timezone.now()
        datos = datos_del_informe(desde, hasta)
        graficos = graficos_del_informe(datos)
        with transaction.atomic():
            codigo = siguiente_codigo(cls, "INF", campo="cod_informe")
            html = html_del_informe(datos, graficos, codigo, fecha_hora, usuario)
            contenido = HTML(string=html).write_pdf()
            informe = cls(
                cod_informe=codigo,
                usuario=usuario,
                es_automatico=usuario is None,
                fecha_hora_creacion=fecha_hora,
                periodo_desde=desde,
                periodo_hasta=hasta,
            )
            informe.archivo.save(f"{codigo}.pdf", ContentFile(contenido), save=False)
            try:
                informe.save()
                InformeVenVenta.objects.bulk_create(
                    InformeVenVenta(informe=informe, venta=venta) for venta in datos["ventas"]
                )
                InformeVenReserva.objects.bulk_create(
                    InformeVenReserva(informe=informe, reserva=reserva)
                    for reserva in datos["reservas"]
                )
                # El log, junto con el informe: si falla, no queda nada.
                registrar_informe(informe)
            except Exception:
                # Lo que no quedó en la base no deja su archivo.
                informe.archivo.delete(save=False)
                raise
        return informe

    def clean(self):
        """
        Controla, cada error en su dato, que el usuario falte solo en el
        automático, que el período empiece el primer día de un mes y termine el
        último día de un mes, sin que el comienzo sea posterior al fin, y que la
        ruta del archivo tenga hasta 200 caracteres (el campo del archivo no lo
        controla solo).
        """
        errores = {}
        if (self.usuario_id is None) != self.es_automatico:
            errores["usuario"] = (
                "Un informe automático no tiene usuario."
                if self.es_automatico
                else "Falta el usuario que generó el informe."
            )
        if self.periodo_desde and self.periodo_desde.day != 1:
            errores["periodo_desde"] = "El período debe empezar el primer día de un mes."
        if self.periodo_hasta:
            if (self.periodo_hasta + timedelta(days=1)).day != 1:
                errores["periodo_hasta"] = "El período debe terminar el último día de un mes."
            elif self.periodo_desde and self.periodo_desde > self.periodo_hasta:
                errores["periodo_hasta"] = "El fin del período no puede ser anterior al comienzo."
        if self.archivo and len(self.archivo.name) > 200:
            errores["archivo"] = "La ruta del archivo no puede superar los 200 caracteres."
        if errores:
            raise ValidationError(errores)


class InformeVenVenta(models.Model):
    """Una venta que entró en un informe."""

    informe = models.ForeignKey(
        InformeVenta,
        on_delete=models.PROTECT,
        related_name="ventas",
        verbose_name="informe",
    )
    venta = models.ForeignKey(
        "ventas.Venta",
        on_delete=models.PROTECT,
        related_name="informes",
        verbose_name="venta",
    )

    class Meta:
        verbose_name = "Venta del informe"
        verbose_name_plural = "Ventas del informe"
        constraints = [
            models.UniqueConstraint(
                fields=["informe", "venta"],
                name="informe_venta_unica",
            ),
        ]

    def __str__(self):
        return f"{self.informe} - {self.venta}"


class InformeVenReserva(models.Model):
    """Una reserva que entró en un informe."""

    informe = models.ForeignKey(
        InformeVenta,
        on_delete=models.PROTECT,
        related_name="reservas",
        verbose_name="informe",
    )
    reserva = models.ForeignKey(
        "ventas.Reserva",
        on_delete=models.PROTECT,
        related_name="informes",
        verbose_name="reserva",
    )

    class Meta:
        verbose_name = "Reserva del informe"
        verbose_name_plural = "Reservas del informe"
        constraints = [
            models.UniqueConstraint(
                fields=["informe", "reserva"],
                name="informe_reserva_unica",
            ),
        ]

    def __str__(self):
        return f"{self.informe} - {self.reserva}"
