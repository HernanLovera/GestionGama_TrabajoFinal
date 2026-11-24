"""
Formularios del módulo de Notificaciones — Gestión Gama.
"""

from django import forms
from django.db.models import Q

from .models import UsuarioNotificacion

NOTIFICACIONES_POR_PAGINA = 50

PERSONAL = UsuarioNotificacion.Canal.PERSONAL
GESTION = UsuarioNotificacion.Canal.GESTION

# Qué trae cada pestaña.
PESTANAS = {
    "todas": Q(canal=PERSONAL),
    "leidas": Q(canal=PERSONAL, leida=True),
    "no_leidas": Q(canal=PERSONAL, leida=False),
    "gestion": Q(canal=GESTION),
}


class FiltroNotificacionesForm(forms.Form):
    """
    La pestaña del panel y, para "Ver más", la última notificación que se
    mostró (el número de su destinatario). Llegan en la dirección y pueden
    escribirse a mano: sin pestaña es "Todas", y una pestaña que no existe o
    una última que no es del usuario no traen ninguna notificación. Solo se
    buscan las que le llegaron al usuario: "Gestión" no trae nada a quien no es
    el gerente, porque solo a él le llegan por ese canal.
    """

    filtro = forms.ChoiceField(
        required=False,
        choices=[
            ("todas", "Todas"),
            ("leidas", "Leídas"),
            ("no_leidas", "No leídas"),
            ("gestion", "Gestión"),
        ],
    )
    antes = forms.IntegerField(required=False)

    def pagina(self, usuario):
        """
        Las notificaciones de la pestaña que le llegaron al usuario, de la más
        reciente a la más antigua: las 50 siguientes a la última mostrada (o
        las 50 primeras), y los datos de "Ver más" si quedan otras (o None).
        """
        if not self.is_valid():
            return [], None
        filtro = self.cleaned_data["filtro"] or "todas"
        propias = UsuarioNotificacion.objects.filter(usuario=usuario)
        lista = propias.filter(PESTANAS[filtro]).select_related("notificacion")

        # "Ver más": desde la última que se mostró, aunque mientras tanto se
        # hayan leído algunas (contar por posición las haría saltear).
        antes = self.cleaned_data["antes"]
        if antes is not None:
            ultima = propias.filter(pk=antes).select_related("notificacion").first()
            if ultima is None:
                return [], None
            fecha = ultima.notificacion.fecha_hora
            lista = lista.filter(
                Q(notificacion__fecha_hora__lt=fecha)
                | Q(notificacion__fecha_hora=fecha, pk__lt=ultima.pk)
            )

        # Una de más, para saber si queda alguna para "Ver más".
        destinatarios = list(
            lista.order_by("-notificacion__fecha_hora", "-pk")[: NOTIFICACIONES_POR_PAGINA + 1]
        )
        if len(destinatarios) <= NOTIFICACIONES_POR_PAGINA:
            return destinatarios, None
        destinatarios = destinatarios[:NOTIFICACIONES_POR_PAGINA]
        return destinatarios, {"filtro": filtro, "antes": destinatarios[-1].pk}
