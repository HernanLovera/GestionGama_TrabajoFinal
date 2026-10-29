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
    path("plazo/<int:pk>/productos/", views.ver_productos_plazo, name="ver_productos_plazo"),
    path("plazo/agregar/", views.agregar_plazo, name="agregar_plazo"),
    path("plazo/agregar/confirmar/", views.confirmar_plazo, name="confirmar_plazo"),
    path("plazo/agregar/volver/", views.volver_plazo, name="volver_plazo"),
    path("plazo/agregar/aplicar/", views.aplicar_plazo, name="aplicar_plazo"),
    path("plazo/agregar/buscar/", views.buscar_producto_plazo, name="buscar_producto_plazo"),
    path(
        "plazo/agregar/seleccionar/",
        views.seleccionar_producto_plazo,
        name="seleccionar_producto_plazo",
    ),
    path("plazo/<int:pk>/editar/", views.editar_plazo, name="editar_plazo"),
    path(
        "plazo/<int:pk>/editar/confirmar/",
        views.confirmar_editar_plazo,
        name="confirmar_editar_plazo",
    ),
    path("plazo/<int:pk>/editar/volver/", views.volver_editar_plazo, name="volver_editar_plazo"),
    path("plazo/<int:pk>/editar/aplicar/", views.aplicar_editar_plazo, name="aplicar_editar_plazo"),
    path("plazo/<int:pk>/baja/", views.baja_plazo, name="baja_plazo"),
    path(
        "plazo/<int:pk>/baja/aplicar/",
        views.aplicar_baja_plazo,
        name="aplicar_baja_plazo",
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
    path(
        "expiracion/producto/<int:pk>/alta/",
        views.alta_automatica_expiracion,
        name="alta_automatica_expiracion",
    ),
    path(
        "expiracion/producto/<int:pk>/alta/aplicar/",
        views.aplicar_alta_automatica_expiracion,
        name="aplicar_alta_automatica_expiracion",
    ),
    path(
        "expiracion/producto/<int:pk>/alta/cancelar/",
        views.cancelar_alta_automatica_expiracion,
        name="cancelar_alta_automatica_expiracion",
    ),
    path("expiracion/agregar/", views.agregar_expiracion, name="agregar_expiracion"),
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
    path("expiracion/<int:pk>/baja/", views.baja_expiracion, name="baja_expiracion"),
    path(
        "expiracion/<int:pk>/baja/aplicar/",
        views.aplicar_baja_expiracion,
        name="aplicar_baja_expiracion",
    ),
    path("expiracion/<int:pk>/lotes/", views.ver_lotes, name="ver_lotes"),
    path("expiracion/<int:pk>/lotes/modificar/", views.modificar_lotes, name="modificar_lotes"),
    path("expiracion/<int:pk>/lotes/agregar/", views.agregar_lote, name="agregar_lote"),
    path("expiracion/<int:pk>/lotes/quitar/", views.quitar_lote, name="quitar_lote"),
    path("expiracion/<int:pk>/lotes/aplicar/", views.aplicar_lotes, name="aplicar_lotes"),
    path("expiracion/<int:pk>/lotes/cargar/", views.cargar_lotes, name="cargar_lotes"),
    path("expiracion/<int:pk>/lotes/propuesta/", views.propuesta_lotes, name="propuesta_lotes"),
    path(
        "expiracion/<int:pk>/lotes/propuesta/aceptar/",
        views.aceptar_propuesta,
        name="aceptar_propuesta",
    ),
]
