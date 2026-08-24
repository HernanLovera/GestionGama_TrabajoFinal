from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "inventario:inventario",
# evitando colisiones con nombres de otros módulos.
app_name = "inventario"

urlpatterns = [
    path("", views.inventario, name="inventario"),
    path("formula/modificar/", views.modificar_formula, name="modificar_formula"),
    path("formula/confirmar/", views.confirmar_formula, name="confirmar_formula"),
    path("formula/aplicar/", views.aplicar_formula, name="aplicar_formula"),
    path("categorias/", views.gestionar_categorias, name="gestionar_categorias"),
    path("categorias/crear/", views.crear_categoria, name="crear_categoria"),
    path("categorias/<int:pk>/eliminar/", views.eliminar_categoria, name="eliminar_categoria"),
    path("productos/agregar/", views.agregar_producto, name="agregar_producto"),
    path("productos/agregar/confirmar/", views.confirmar_agregar, name="confirmar_agregar"),
    path("productos/agregar/volver/", views.volver_agregar, name="volver_agregar"),
    path("productos/agregar/aplicar/", views.aplicar_agregar, name="aplicar_agregar"),
    path("productos/<str:tipo>/<int:pk>/umbral/", views.editar_umbral, name="editar_umbral"),
    path(
        "productos/<str:tipo>/<int:pk>/umbral/confirmar/",
        views.confirmar_umbral,
        name="confirmar_umbral",
    ),
    path(
        "productos/<str:tipo>/<int:pk>/umbral/aplicar/", views.aplicar_umbral, name="aplicar_umbral"
    ),
    path("productos/<str:tipo>/<int:pk>/editar/", views.editar_producto, name="editar_producto"),
    path(
        "productos/<str:tipo>/<int:pk>/editar/confirmar/",
        views.confirmar_producto,
        name="confirmar_producto",
    ),
    path(
        "productos/<str:tipo>/<int:pk>/editar/aplicar/",
        views.aplicar_producto,
        name="aplicar_producto",
    ),
    path(
        "productos/<str:tipo>/<int:pk>/eliminar/", views.eliminar_producto, name="eliminar_producto"
    ),
    path(
        "productos/<str:tipo>/<int:pk>/eliminar/aplicar/",
        views.aplicar_eliminar,
        name="aplicar_eliminar",
    ),
    path(
        "productos/fraccionado/<int:pk>/fraccionar/",
        views.fraccionar_producto,
        name="fraccionar_producto",
    ),
    path(
        "productos/fraccionado/<int:pk>/fraccionar/confirmar/",
        views.confirmar_fraccionar,
        name="confirmar_fraccionar",
    ),
    path(
        "productos/fraccionado/<int:pk>/fraccionar/volver/",
        views.volver_fraccionar,
        name="volver_fraccionar",
    ),
    path(
        "productos/fraccionado/<int:pk>/fraccionar/aplicar/",
        views.aplicar_fraccionar,
        name="aplicar_fraccionar",
    ),
]
