from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "descuentos:descuentos",
# evitando colisiones con nombres de otros módulos.
app_name = "descuentos"

urlpatterns = [
    # Las dos pestañas comparten ruta y se distinguen por el parámetro GET
    # "pestana". Así el estado queda en la URL y el usuario puede guardarla o
    # compartirla, sin necesidad de dos vistas que harían lo mismo.
    path("", views.descuentos, name="descuentos"),
    path("agregar/", views.agregar_descuento, name="agregar_descuento"),
    path("agregar/buscar/", views.buscar_producto_descuento, name="buscar_producto_descuento"),
    path("agregar/confirmar/", views.confirmar_descuento, name="confirmar_descuento"),
    path("agregar/volver/", views.volver_descuento, name="volver_descuento"),
    path("agregar/aplicar/", views.aplicar_descuento, name="aplicar_descuento"),
    path("<int:pk>/editar/", views.editar_descuento, name="editar_descuento"),
    path(
        "<int:pk>/editar/confirmar/",
        views.confirmar_editar_descuento,
        name="confirmar_editar_descuento",
    ),
    path("<int:pk>/editar/volver/", views.volver_editar_descuento, name="volver_editar_descuento"),
    path(
        "<int:pk>/editar/aplicar/", views.aplicar_editar_descuento, name="aplicar_editar_descuento"
    ),
    path("<int:pk>/eliminar/", views.eliminar_descuento, name="eliminar_descuento"),
    path(
        "<int:pk>/eliminar/aplicar/",
        views.aplicar_eliminar_descuento,
        name="aplicar_eliminar_descuento",
    ),
    path(
        "<int:pk>/activar/",
        views.cambiar_estado_descuento,
        {"activar": True},
        name="activar_descuento",
    ),
    path(
        "<int:pk>/desactivar/",
        views.cambiar_estado_descuento,
        {"activar": False},
        name="desactivar_descuento",
    ),
    path("plazo/<int:pk>/productos/", views.productos_plazo, name="productos_plazo"),
    path("plazo/agregar/", views.agregar_plazo, name="agregar_plazo"),
    path("plazo/agregar/confirmar/", views.confirmar_plazo, name="confirmar_plazo"),
    path("plazo/agregar/volver/", views.volver_plazo, name="volver_plazo"),
    path("plazo/agregar/aplicar/", views.aplicar_plazo, name="aplicar_plazo"),
    path("plazo/agregar/buscar/", views.buscar_producto_plazo, name="buscar_producto_plazo"),
    path("plazo/<int:pk>/editar/", views.editar_plazo, name="editar_plazo"),
    path(
        "plazo/<int:pk>/editar/confirmar/",
        views.confirmar_editar_plazo,
        name="confirmar_editar_plazo",
    ),
    path("plazo/<int:pk>/editar/volver/", views.volver_editar_plazo, name="volver_editar_plazo"),
    path("plazo/<int:pk>/editar/aplicar/", views.aplicar_editar_plazo, name="aplicar_editar_plazo"),
    path("plazo/<int:pk>/eliminar/", views.eliminar_plazo, name="eliminar_plazo"),
    path(
        "plazo/<int:pk>/eliminar/aplicar/",
        views.aplicar_eliminar_plazo,
        name="aplicar_eliminar_plazo",
    ),
    path(
        "plazo/<int:pk>/activar/",
        views.cambiar_estado_plazo,
        {"activar": True},
        name="activar_plazo",
    ),
    path(
        "plazo/<int:pk>/desactivar/",
        views.cambiar_estado_plazo,
        {"activar": False},
        name="desactivar_plazo",
    ),
    path("expiracion/agregar/", views.agregar_expiracion, name="agregar_expiracion"),
    path(
        "expiracion/agregar/buscar/",
        views.buscar_producto_expirable,
        name="buscar_producto_expirable",
    ),
    path("expiracion/agregar/confirmar/", views.confirmar_expiracion, name="confirmar_expiracion"),
    path("expiracion/agregar/volver/", views.volver_expiracion, name="volver_expiracion"),
    path("expiracion/agregar/aplicar/", views.aplicar_expiracion, name="aplicar_expiracion"),
    path("expiracion/<int:pk>/editar/", views.editar_expiracion, name="editar_expiracion"),
    path(
        "expiracion/<int:pk>/editar/confirmar/",
        views.confirmar_editar_expiracion,
        name="confirmar_editar_expiracion",
    ),
    path(
        "expiracion/<int:pk>/editar/volver/",
        views.volver_editar_expiracion,
        name="volver_editar_expiracion",
    ),
    path(
        "expiracion/<int:pk>/editar/aplicar/",
        views.aplicar_editar_expiracion,
        name="aplicar_editar_expiracion",
    ),
    path("expiracion/<int:pk>/eliminar/", views.eliminar_expiracion, name="eliminar_expiracion"),
    path(
        "expiracion/<int:pk>/eliminar/aplicar/",
        views.aplicar_eliminar_expiracion,
        name="aplicar_eliminar_expiracion",
    ),
    path("expiracion/<int:pk>/lotes/", views.gestionar_lotes, name="gestionar_lotes"),
    path("expiracion/<int:pk>/lotes/confirmar/", views.confirmar_lotes, name="confirmar_lotes"),
    path("expiracion/<int:pk>/lotes/volver/", views.volver_lotes, name="volver_lotes"),
    path("expiracion/<int:pk>/lotes/aplicar/", views.aplicar_lotes, name="aplicar_lotes"),
]
