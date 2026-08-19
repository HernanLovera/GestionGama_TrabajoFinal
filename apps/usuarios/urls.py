from django.urls import path

from . import views

app_name = "usuarios"

urlpatterns = [
    path("login/", views.login_vista, name="login"),
    path("logout/", views.cerrar_sesion, name="logout"),
    path("tema/", views.cambiar_tema, name="cambiar_tema"),
]
