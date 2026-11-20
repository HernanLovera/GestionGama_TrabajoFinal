from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "pedidos:pedidos",
# evitando colisiones con nombres de otros módulos.
app_name = "pedidos"

urlpatterns = [
    path("", views.pedidos, name="pedidos"),
    path("<int:pk>/", views.ver_pedido, name="ver_pedido"),
    path("<int:pk>/llegada/", views.confirmar_llegada, name="confirmar_llegada"),
    path("<int:pk>/llegada/aplicar/", views.aplicar_llegada, name="aplicar_llegada"),
    path("<int:pk>/rechazo/", views.confirmar_rechazo, name="confirmar_rechazo"),
    path("<int:pk>/rechazo/aplicar/", views.aplicar_rechazo, name="aplicar_rechazo"),
    # Crear un pedido: una dirección por paso de las ventanas.
    path("nuevo/", views.nuevo_pedido, name="nuevo_pedido"),
    path("nuevo/productos/", views.productos_pedido, name="productos_pedido"),
    path("nuevo/buscar/", views.buscar_producto_pedido, name="buscar_producto_pedido"),
    path("nuevo/agregar/", views.agregar_producto_pedido, name="agregar_producto_pedido"),
    path("nuevo/confirmar/", views.confirmar_pedido, name="confirmar_pedido"),
    path("nuevo/volver/", views.volver_pedido, name="volver_pedido"),
    path("nuevo/cancelar/", views.cancelar_pedido, name="cancelar_pedido"),
    path("nuevo/aplicar/", views.aplicar_pedido, name="aplicar_pedido"),
    # Realizar un pedido desde una consulta: la respuesta del proveedor elegido.
    path("consulta/<int:pk>/", views.pedido_desde_consulta, name="pedido_desde_consulta"),
    path(
        "consulta/<int:pk>/buscar/",
        views.buscar_producto_pedido_consulta,
        name="buscar_producto_pedido_consulta",
    ),
    path(
        "consulta/<int:pk>/agregar/",
        views.agregar_producto_pedido_consulta,
        name="agregar_producto_pedido_consulta",
    ),
    path(
        "consulta/<int:pk>/confirmar/",
        views.confirmar_pedido_consulta,
        name="confirmar_pedido_consulta",
    ),
    path("consulta/<int:pk>/volver/", views.volver_pedido_consulta, name="volver_pedido_consulta"),
    path(
        "consulta/<int:pk>/cancelar/",
        views.cancelar_pedido_consulta,
        name="cancelar_pedido_consulta",
    ),
    path(
        "consulta/<int:pk>/aplicar/", views.aplicar_pedido_consulta, name="aplicar_pedido_consulta"
    ),
]
