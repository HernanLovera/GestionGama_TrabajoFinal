from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "clientes:clientes",
# evitando colisiones con nombres de otros módulos.
app_name = "clientes"

urlpatterns = [
    path("", views.clientes, name="clientes"),
    path("agregar/", views.agregar_cliente, name="agregar_cliente"),
    path("agregar/confirmar/", views.confirmar_agregar_cliente, name="confirmar_agregar_cliente"),
    path("agregar/volver/", views.volver_agregar_cliente, name="volver_agregar_cliente"),
    path("agregar/aplicar/", views.aplicar_agregar_cliente, name="aplicar_agregar_cliente"),
    path("<int:pk>/editar/", views.editar_cliente, name="editar_cliente"),
    path(
        "<int:pk>/editar/confirmar/",
        views.confirmar_editar_cliente,
        name="confirmar_editar_cliente",
    ),
    path("<int:pk>/editar/volver/", views.volver_editar_cliente, name="volver_editar_cliente"),
    path("<int:pk>/editar/aplicar/", views.aplicar_editar_cliente, name="aplicar_editar_cliente"),
    path("<int:pk>/baja/", views.baja_cliente, name="baja_cliente"),
    path("<int:pk>/baja/aplicar/", views.aplicar_baja_cliente, name="aplicar_baja_cliente"),
    path("<int:pk>/reactivar/", views.reactivar_cliente, name="reactivar_cliente"),
    path(
        "<int:pk>/reactivar/aplicar/",
        views.aplicar_reactivar_cliente,
        name="aplicar_reactivar_cliente",
    ),
    # La página del enlace de reserva que recibe el cliente: no pide sesión.
    path("reservar/<str:codigo>/", views.reservar, name="reservar"),
    path("reservar/<str:codigo>/confirmar/", views.confirmar_reserva, name="confirmar_reserva"),
    path("reservar/<str:codigo>/aplicar/", views.aplicar_reserva, name="aplicar_reserva"),
    path("reservar/<str:codigo>/cancelar/", views.cancelar_reserva, name="cancelar_reserva"),
]
