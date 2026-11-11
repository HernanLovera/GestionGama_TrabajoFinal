from django.urls import path

from . import views

app_name = "usuarios"

urlpatterns = [
    path("login/", views.login_vista, name="login"),
    path("logout/", views.cerrar_sesion, name="logout"),
    path("logout/confirmar/", views.confirmar_cierre, name="confirmar_cierre"),
    path("sin-rol/", views.sin_rol, name="sin_rol"),
    path("registro/", views.registro, name="registro"),
    path("registro/confirmar/", views.confirmar_registro, name="confirmar_registro"),
    path("registro/aplicar/", views.aplicar_registro, name="aplicar_registro"),
    path("usuarios/", views.usuarios, name="usuarios"),
    path("usuarios/<int:pk>/roles/", views.roles_usuario, name="roles_usuario"),
    path("tema/", views.cambiar_tema, name="cambiar_tema"),
]
