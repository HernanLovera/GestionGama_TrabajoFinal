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
    path("registro/correo/<str:codigo>/", views.confirmar_correo, name="confirmar_correo"),
    path(
        "google/iniciar-sesion/", views.iniciar_sesion_con_google, name="iniciar_sesion_con_google"
    ),
    path("google/registrarse/", views.registrarse_con_google, name="registrarse_con_google"),
    path("google/vuelta/", views.vuelta_de_google, name="vuelta_de_google"),
    path("google/registro/", views.registro_con_google, name="registro_con_google"),
    path("google/vincular/", views.vincular_con_google, name="vincular_con_google"),
    path("google/vincular/confirmar/", views.vincular_google, name="vincular_google"),
    path(
        "google/vincular/aceptar/",
        views.aplicar_vincular_google,
        name="aplicar_vincular_google",
    ),
    path(
        "google/vincular/cancelar/",
        views.cancelar_vincular_google,
        name="cancelar_vincular_google",
    ),
    path(
        "google/registro/confirmar/",
        views.confirmar_registro_con_google,
        name="confirmar_registro_con_google",
    ),
    path(
        "google/registro/aplicar/",
        views.aplicar_registro_con_google,
        name="aplicar_registro_con_google",
    ),
    path(
        "google/registro/cancelar/",
        views.cancelar_registro_con_google,
        name="cancelar_registro_con_google",
    ),
    path("usuarios/", views.usuarios, name="usuarios"),
    path("usuarios/<int:pk>/roles/", views.roles_usuario, name="roles_usuario"),
    path(
        "usuarios/<int:pk>/solicitud/confirmar/",
        views.confirmar_solicitud,
        name="confirmar_solicitud",
    ),
    path(
        "usuarios/<int:pk>/solicitud/confirmar/aplicar/",
        views.aplicar_confirmar_solicitud,
        name="aplicar_confirmar_solicitud",
    ),
    path(
        "usuarios/<int:pk>/solicitud/rechazar/",
        views.rechazar_solicitud,
        name="rechazar_solicitud",
    ),
    path(
        "usuarios/<int:pk>/solicitud/rechazar/aplicar/",
        views.aplicar_rechazar_solicitud,
        name="aplicar_rechazar_solicitud",
    ),
    path("usuarios/<int:pk>/roles/editar/", views.editar_roles, name="editar_roles"),
    path("usuarios/<int:pk>/roles/buscar/", views.buscar_roles, name="buscar_roles"),
    path("usuarios/<int:pk>/roles/confirmar/", views.confirmar_roles, name="confirmar_roles"),
    path("usuarios/<int:pk>/roles/volver/", views.volver_roles, name="volver_roles"),
    path("usuarios/<int:pk>/roles/aplicar/", views.aplicar_roles, name="aplicar_roles"),
    path("usuarios/<int:pk>/baja/", views.baja_usuario, name="baja_usuario"),
    path(
        "usuarios/<int:pk>/baja/aplicar/",
        views.aplicar_baja_usuario,
        name="aplicar_baja_usuario",
    ),
    path("usuarios/<int:pk>/reactivar/", views.reactivar_usuario, name="reactivar_usuario"),
    path(
        "usuarios/<int:pk>/reactivar/aplicar/",
        views.aplicar_reactivar_usuario,
        name="aplicar_reactivar_usuario",
    ),
    path("mi-cuenta/", views.mi_cuenta, name="mi_cuenta"),
    path("mi-cuenta/editar/", views.editar_mi_cuenta, name="editar_mi_cuenta"),
    path("mi-cuenta/confirmar/", views.confirmar_mi_cuenta, name="confirmar_mi_cuenta"),
    path("mi-cuenta/volver/", views.volver_mi_cuenta, name="volver_mi_cuenta"),
    path("mi-cuenta/aplicar/", views.aplicar_mi_cuenta, name="aplicar_mi_cuenta"),
    path("tema/", views.cambiar_tema, name="cambiar_tema"),
]
