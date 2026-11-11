"""
Vista del cambio de tema — Gestión Gama.
"""

from django.contrib.auth.decorators import login_required
from django.http import JsonResponse
from django.views.decorators.http import require_POST

from ..models import Usuario


@login_required
@require_POST
def cambiar_tema(request):
    """
    Alterna el tema visual del usuario entre oscuro y claro (RNF-10).

    La preferencia se guarda en el perfil del usuario y NO en el navegador.
    El motivo es del contexto del negocio: en la ferretería hay un único equipo
    compartido entre el gerente y el empleado. Si el tema viviera en
    localStorage, el que eligiera uno le quedaría aplicado al otro. Guardándolo
    en la base, cada uno ve el sistema como lo configuró, sin importar desde qué
    equipo entre.

    Responde JSON en lugar de redirigir porque la llamada viene por fetch desde
    el navegador: la interfaz ya aplicó el cambio de forma inmediata y solo
    necesita confirmar que quedó persistido.
    """
    usuario = request.user

    if usuario.tema == Usuario.Tema.OSCURO:
        usuario.tema = Usuario.Tema.CLARO
    else:
        usuario.tema = Usuario.Tema.OSCURO

    # update_fields limita el UPDATE a esa única columna. Sin esto, Django
    # reescribiría todos los campos del usuario, lo que podría pisar cambios
    # hechos en paralelo desde otra sesión.
    usuario.save(update_fields=["tema"])

    return JsonResponse({"tema": usuario.tema})
