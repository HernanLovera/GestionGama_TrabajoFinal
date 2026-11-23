"""
Modelo del módulo de Auditoría — Gestión Gama.

El log de cada operación del sistema (altas, bajas, modificaciones, inicios y
cierres de sesión), con quién la hizo y el estado anterior y posterior de lo
que cambió; y los reportes de auditoría, con los logs que incluyen. Nada de
esto se modifica ni se borra: el modelo lo rechaza, y la base también (una
regla en la migración rechaza toda modificación y todo borrado).
"""

from django.conf import settings
from django.core.exceptions import ValidationError
from django.core.files.base import ContentFile
from django.core.validators import RegexValidator
from django.db import models, transaction
from django.db.models import F, Q
from django.utils import timezone

from .campos import JSONConOrden

INMUTABLE = "Los registros de auditoría no se modifican ni se borran."


class RegistrosQuerySet(models.QuerySet):
    """Los registros de auditoría, que tampoco se modifican ni se borran en lote."""

    def update(self, **kwargs):
        raise ValidationError(INMUTABLE)

    def delete(self):
        raise ValidationError(INMUTABLE)

    def bulk_update(self, objs, fields, batch_size=None):
        raise ValidationError(INMUTABLE)


class RegistroDeAuditoria(models.Model):
    """
    Lo común a los logs, los reportes y sus vínculos: una vez guardados, no se
    modifican ni se borran.
    """

    objects = RegistrosQuerySet.as_manager()

    class Meta:
        abstract = True

    def save(self, *args, **kwargs):
        if not self._state.adding:
            raise ValidationError(INMUTABLE)
        super().save(*args, **kwargs)

    def delete(self, *args, **kwargs):
        raise ValidationError(INMUTABLE)


class LogAuditoria(RegistroDeAuditoria):
    """
    Una operación del sistema: qué se hizo (el tipo y el nombre concreto), en
    qué módulo, cuándo, quién (el usuario, o el sistema) y cómo estaba lo que
    cambió antes y después. Su número es el id de la base.
    """

    class Tipo(models.TextChoices):
        ALTA = "Alta", "Alta"
        BAJA = "Baja", "Baja"
        MODIFICACION = "Modificación", "Modificación"
        INICIO_DE_SESION = "Inicio de sesión", "Inicio de sesión"
        CIERRE_DE_SESION = "Cierre de sesión", "Cierre de sesión"

    class Modulo(models.TextChoices):
        INVENTARIO = "Inventario", "Inventario"
        DESCUENTOS = "Descuentos", "Descuentos"
        VENTAS = "Ventas", "Ventas"
        CLIENTES = "Clientes", "Clientes"
        USUARIOS = "Usuarios", "Usuarios"
        ROLES = "Roles", "Roles"
        PROVEEDORES = "Proveedores", "Proveedores"
        PEDIDOS = "Pedidos", "Pedidos"
        INFORMES = "Informes", "Informes"
        AUDITORIA = "Auditoría", "Auditoría"

    SISTEMA = "Sistema"

    tipo_operacion = models.CharField("tipo de operación", max_length=20, choices=Tipo.choices)
    operacion = models.CharField("operación", max_length=100)
    modulo = models.CharField("módulo", max_length=20, choices=Modulo.choices)
    fecha_hora = models.DateTimeField("fecha y hora")
    # Sin restricción en la base: borrar al usuario no está impedido por sus
    # logs ni los modifica; el log conserva el número y el nombre.
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.DO_NOTHING,
        db_constraint=False,
        null=True,
        blank=True,
        related_name="logs",
        verbose_name="usuario",
    )
    nombre_usuario = models.CharField("nombre del usuario", max_length=101)
    # En el orden en que se guardaron: la ventana del log los muestra así.
    instancia_anterior = JSONConOrden("instancia anterior", null=True, blank=True)
    instancia_posterior = JSONConOrden("instancia posterior", null=True, blank=True)

    class Meta:
        verbose_name = "Log de auditoría"
        verbose_name_plural = "Logs de auditoría"
        constraints = [
            models.CheckConstraint(
                condition=Q(
                    tipo_operacion__in=[
                        "Alta",
                        "Baja",
                        "Modificación",
                        "Inicio de sesión",
                        "Cierre de sesión",
                    ]
                ),
                name="log_tipo_valido",
            ),
            models.CheckConstraint(
                condition=Q(
                    modulo__in=[
                        "Inventario",
                        "Descuentos",
                        "Ventas",
                        "Clientes",
                        "Usuarios",
                        "Roles",
                        "Proveedores",
                        "Pedidos",
                        "Informes",
                        "Auditoría",
                    ]
                ),
                name="log_modulo_valido",
            ),
            models.CheckConstraint(condition=~Q(operacion=""), name="log_con_operacion"),
            models.CheckConstraint(
                condition=Q(usuario__isnull=False) | Q(nombre_usuario="Sistema"),
                name="log_sistema_sin_usuario",
            ),
        ]

    def __str__(self):
        return f"{self.pk} — {self.operacion}"

    def clean(self):
        """Sin usuario, el log es del sistema: su nombre es "Sistema"."""
        if self.usuario_id is None and self.nombre_usuario != self.SISTEMA:
            raise ValidationError(
                {"nombre_usuario": 'Un log sin usuario es del sistema: su nombre es "Sistema".'}
            )


class ReporteAuditoria(RegistroDeAuditoria):
    """
    Un reporte de auditoría de un rango de días, con su PDF y los logs que
    incluye. Lo genera el gerente; el código lo asigna el sistema.
    """

    cod_reporte = models.CharField(
        "código",
        max_length=30,
        unique=True,
        validators=[RegexValidator(r"\ARPA-[0-9]{8}\Z", "El código debe ser RPA- y ocho dígitos.")],
    )
    usuario = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.PROTECT,
        related_name="reportes_auditoria",
        verbose_name="usuario",
    )
    fecha_hora_creacion = models.DateTimeField("fecha y hora de creación")
    periodo_desde = models.DateField("comienzo del período")
    periodo_hasta = models.DateField("fin del período")
    archivo = models.FileField("archivo", upload_to="reportes/", max_length=200)

    class Meta:
        verbose_name = "Reporte de auditoría"
        verbose_name_plural = "Reportes de auditoría"
        constraints = [
            models.CheckConstraint(
                condition=Q(cod_reporte__regex=r"^RPA-[0-9]{8}$"),
                name="reporte_codigo_valido",
            ),
            models.CheckConstraint(
                condition=Q(periodo_desde__lte=F("periodo_hasta")),
                name="reporte_periodo_ordenado",
            ),
            models.CheckConstraint(condition=~Q(archivo=""), name="reporte_con_archivo"),
        ]

    def __str__(self):
        return self.cod_reporte

    @classmethod
    def generar(cls, desde, hasta, usuario):
        """
        Genera y guarda el reporte del período, pedido por el gerente: junta
        los logs del período, arma el PDF y guarda el reporte con el código
        siguiente, la fecha y hora del momento, el archivo, un vínculo por cada
        log y su propio log. Devuelve el reporte.

        Todo pasa en una transacción, después de tomar el código (que lleva el
        PDF): si el PDF, el guardado o el log fallan, no queda nada guardado,
        tampoco el archivo. El log del reporte se registra después de juntar
        los logs: no entra en su propio reporte.
        """
        from weasyprint import HTML

        from apps.ventas.models import siguiente_codigo

        from . import servicios
        from .reporte import html_del_reporte, logs_del_periodo

        fecha_hora = timezone.now()
        with transaction.atomic():
            codigo = siguiente_codigo(cls, "RPA", campo="cod_reporte")
            logs = list(logs_del_periodo(desde, hasta))
            html = html_del_reporte(logs, desde, hasta, codigo, fecha_hora, usuario)
            contenido = HTML(string=html).write_pdf()
            reporte = cls(
                cod_reporte=codigo,
                usuario=usuario,
                fecha_hora_creacion=fecha_hora,
                periodo_desde=desde,
                periodo_hasta=hasta,
            )
            reporte.archivo.save(f"{codigo}.pdf", ContentFile(contenido), save=False)
            try:
                reporte.save()
                LogReporte.objects.bulk_create(LogReporte(log=log, reporte=reporte) for log in logs)
                # El log, junto con el reporte: si falla, no queda nada.
                servicios.registrar_log(
                    "Reporte de auditoría generado",
                    usuario,
                    None,
                    {"reporte": servicios.instancia(cls.objects.get(pk=reporte.pk))},
                )
            except Exception:
                # Lo que no quedó en la base no deja su archivo.
                reporte.archivo.delete(save=False)
                raise
        return reporte

    def clean(self):
        """El fin del período no puede ser anterior al comienzo."""
        if self.periodo_desde and self.periodo_hasta and self.periodo_desde > self.periodo_hasta:
            raise ValidationError(
                {"periodo_hasta": "El fin del período no puede ser anterior al comienzo."}
            )


class LogReporte(RegistroDeAuditoria):
    """Un log que incluye un reporte (cada log, una sola vez por reporte)."""

    log = models.ForeignKey(
        LogAuditoria, on_delete=models.PROTECT, related_name="reportes", verbose_name="log"
    )
    reporte = models.ForeignKey(
        ReporteAuditoria, on_delete=models.PROTECT, related_name="logs", verbose_name="reporte"
    )

    class Meta:
        verbose_name = "Log del reporte"
        verbose_name_plural = "Logs del reporte"
        constraints = [
            models.UniqueConstraint(fields=["log", "reporte"], name="log_una_vez_por_reporte"),
        ]

    def __str__(self):
        return f"{self.reporte} — {self.log_id}"
