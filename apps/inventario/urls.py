from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "inventario:inventario",
# evitando colisiones con nombres de otros módulos.
app_name = "inventario"

urlpatterns = [
    path("", views.inventario, name="inventario"),
    path("formula/modificar/", views.modificar_formula, name="modificar_formula"),
    path("formula/confirmar/", views.confirmar_formula, name="confirmar_formula"),
    path("formula/volver/", views.volver_formula, name="volver_formula"),
    path("formula/aplicar/", views.aplicar_formula, name="aplicar_formula"),
    path("precio-en-masa/", views.mostrar_precio_en_masa, name="mostrar_precio_en_masa"),
    path(
        "precio-en-masa/confirmar/",
        views.confirmar_precio_en_masa,
        name="confirmar_precio_en_masa",
    ),
    path("precio-en-masa/volver/", views.volver_precio_en_masa, name="volver_precio_en_masa"),
    path(
        "precio-en-masa/aplicar/",
        views.aplicar_precio_en_masa,
        name="aplicar_precio_en_masa",
    ),
    path(
        "clasificaciones/<str:tipo>/",
        views.gestionar_clasificaciones,
        name="gestionar_clasificaciones",
    ),
    path(
        "clasificaciones/<str:tipo>/crear/",
        views.crear_clasificacion,
        name="crear_clasificacion",
    ),
    path(
        "clasificaciones/<str:tipo>/<int:pk>/baja/",
        views.solicitar_baja_clasificacion,
        name="solicitar_baja_clasificacion",
    ),
    path(
        "clasificaciones/<str:tipo>/<int:pk>/baja/confirmar/",
        views.confirmar_baja_clasificacion,
        name="confirmar_baja_clasificacion",
    ),
    path("productos/agregar/", views.agregar_producto, name="agregar_producto"),
    path("productos/agregar/confirmar/", views.confirmar_agregar, name="confirmar_agregar"),
    path("productos/agregar/volver/", views.volver_agregar, name="volver_agregar"),
    path("productos/agregar/aplicar/", views.aplicar_agregar, name="aplicar_agregar"),
    path("productos/<int:pk>/historial/", views.historial_producto, name="historial_producto"),
    path("productos/<int:pk>/lotes/", views.ver_lotes, name="ver_lotes"),
    path("productos/<int:pk>/lotes/modificar/", views.modificar_lotes, name="modificar_lotes"),
    path("productos/<int:pk>/lotes/agregar/", views.agregar_lote, name="agregar_lote"),
    path("productos/<int:pk>/lotes/quitar/", views.quitar_lote, name="quitar_lote"),
    path("productos/<int:pk>/lotes/aplicar/", views.aplicar_lotes, name="aplicar_lotes"),
    path("productos/<int:pk>/lotes/cargar/", views.cargar_lotes, name="cargar_lotes"),
    path("productos/<int:pk>/lotes/propuesta/", views.propuesta_lotes, name="propuesta_lotes"),
    path(
        "productos/<int:pk>/lotes/propuesta/aceptar/",
        views.aceptar_propuesta,
        name="aceptar_propuesta",
    ),
    path("productos/<int:pk>/umbral/", views.editar_umbral, name="editar_umbral"),
    path("productos/<int:pk>/umbral/confirmar/", views.confirmar_umbral, name="confirmar_umbral"),
    path("productos/<int:pk>/umbral/volver/", views.volver_umbral, name="volver_umbral"),
    path(
        "productos/<int:pk>/umbral/reponer/",
        views.iniciar_reposicion_desde_umbral,
        name="iniciar_reposicion_desde_umbral",
    ),
    path("productos/<int:pk>/umbral/aplicar/", views.aplicar_umbral, name="aplicar_umbral"),
    path("productos/<int:pk>/editar/", views.editar_producto, name="editar_producto"),
    path(
        "productos/<int:pk>/editar/confirmar/",
        views.confirmar_edicion_producto,
        name="confirmar_edicion_producto",
    ),
    path(
        "productos/<int:pk>/editar/volver/",
        views.volver_edicion_producto,
        name="volver_edicion_producto",
    ),
    path(
        "productos/<int:pk>/editar/aplicar/",
        views.aplicar_edicion_producto,
        name="aplicar_edicion_producto",
    ),
    path("productos/<int:pk>/eliminar/", views.eliminar_producto, name="eliminar_producto"),
    path("productos/<int:pk>/eliminar/aplicar/", views.aplicar_eliminar, name="aplicar_eliminar"),
    path(
        "productos/<int:pk>/fraccionar/",
        views.fraccionar_producto,
        name="fraccionar_producto",
    ),
    path(
        "productos/<int:pk>/fraccionar/confirmar/",
        views.confirmar_fraccionar,
        name="confirmar_fraccionar",
    ),
    path(
        "productos/<int:pk>/fraccionar/volver/",
        views.volver_fraccionar,
        name="volver_fraccionar",
    ),
    path(
        "productos/<int:pk>/fraccionar/aplicar/",
        views.aplicar_fraccionar,
        name="aplicar_fraccionar",
    ),
]
