"""
La conexión con Google para el ingreso con Google — Gestión Gama.

Las dos únicas funciones que hablan con Google: la dirección de su página, a la
que se lleva a la persona para que elija su cuenta, y el pedido de sus datos
cuando vuelve. El resto del sistema no sabe cómo se habla con Google.

La dirección de vuelta se arma con la dirección por la que se entró al sistema
(por ejemplo, http://localhost:8000 en la PC, o el dominio en el servidor), y
tiene que estar registrada tal cual en el cliente de Google Cloud Console. El
identificador y el secreto del cliente están en el .env.
"""

from urllib.parse import urlencode

import requests
from django.conf import settings
from django.urls import reverse


def url_de_google(request, state):
    """
    La dirección de la página de Google donde la persona elige su cuenta y
    autoriza que el sistema vea su nombre, su apellido y su correo. El código
    state vuelve igual, para comprobar que la vuelta corresponde a esta ida.
    """
    parametros = {
        "client_id": settings.GOOGLE_CLIENT_ID,
        "redirect_uri": request.build_absolute_uri(reverse("usuarios:vuelta_de_google")),
        "response_type": "code",
        "scope": "openid email profile",
        "state": state,
        "prompt": "select_account",
    }
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urlencode(parametros)


def datos_de_google(request, codigo):
    """
    Cambia el código con el que vuelve la persona por sus datos de Google: el
    identificador fijo de su cuenta, el nombre, el apellido, el correo y si
    Google verificó ese correo. Si Google no responde o no da los datos, el
    error se deja pasar: quien la usa informa que el ingreso no está disponible.
    """
    token = requests.post(
        "https://oauth2.googleapis.com/token",
        data={
            "code": codigo,
            "client_id": settings.GOOGLE_CLIENT_ID,
            "client_secret": settings.GOOGLE_CLIENT_SECRET,
            "redirect_uri": request.build_absolute_uri(reverse("usuarios:vuelta_de_google")),
            "grant_type": "authorization_code",
        },
        timeout=10,
    )
    token.raise_for_status()
    respuesta = requests.get(
        "https://openidconnect.googleapis.com/v1/userinfo",
        headers={"Authorization": f"Bearer {token.json()['access_token']}"},
        timeout=10,
    )
    respuesta.raise_for_status()
    datos = respuesta.json()
    return {
        "id": datos["sub"],
        "nombre": datos.get("given_name", ""),
        "apellido": datos.get("family_name", ""),
        "correo": datos.get("email", ""),
        "verificado": datos.get("email_verified") is True,
    }
