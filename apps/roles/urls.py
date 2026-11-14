from django.urls import path

from . import views

app_name = "roles"

urlpatterns = [
    path("", views.roles, name="roles"),
    path("agregar/", views.agregar_rol, name="agregar_rol"),
    path("agregar/confirmar/", views.confirmar_agregar_rol, name="confirmar_agregar_rol"),
    path("agregar/volver/", views.volver_agregar_rol, name="volver_agregar_rol"),
    path("agregar/aplicar/", views.aplicar_agregar_rol, name="aplicar_agregar_rol"),
    path("<int:pk>/editar/", views.editar_rol, name="editar_rol"),
    path("<int:pk>/editar/confirmar/", views.confirmar_editar_rol, name="confirmar_editar_rol"),
    path("<int:pk>/editar/volver/", views.volver_editar_rol, name="volver_editar_rol"),
    path("<int:pk>/editar/aplicar/", views.aplicar_editar_rol, name="aplicar_editar_rol"),
    path("<int:pk>/permisos/", views.ver_permisos, name="ver_permisos"),
    path("<int:pk>/usuarios/", views.ver_usuarios, name="ver_usuarios"),
    path("<int:pk>/baja/", views.baja_rol, name="baja_rol"),
    path("<int:pk>/baja/aplicar/", views.aplicar_baja_rol, name="aplicar_baja_rol"),
]
