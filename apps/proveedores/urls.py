from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "proveedores:proveedores",
# evitando colisiones con nombres de otros módulos.
app_name = "proveedores"

urlpatterns = [
    path("", views.proveedores, name="proveedores"),
    path("agregar/", views.agregar_proveedor, name="agregar_proveedor"),
    path("catalogos/procesar/", views.procesar_correos, name="procesar_correos"),
    path("consultas/", views.consultas, name="consultas"),
    path("consultas/nueva/", views.nueva_consulta, name="nueva_consulta"),
    path("consultas/nueva/productos/", views.productos_consulta, name="productos_consulta"),
    path(
        "consultas/nueva/buscar/",
        views.buscar_producto_consulta,
        name="buscar_producto_consulta",
    ),
    path(
        "consultas/nueva/agregar/",
        views.agregar_producto_consulta,
        name="agregar_producto_consulta",
    ),
    path("consultas/nueva/confirmar/", views.confirmar_consulta, name="confirmar_consulta"),
    path("consultas/nueva/volver/", views.volver_consulta, name="volver_consulta"),
    path("consultas/nueva/aplicar/", views.aplicar_consulta, name="aplicar_consulta"),
    path("grafico/", views.grafico, name="grafico"),
    path("grafico/sugerencias/", views.sugerencias_grafico, name="sugerencias_grafico"),
    path("grafico/confirmar/", views.confirmar_precio, name="confirmar_precio"),
    path("grafico/aplicar/", views.aplicar_precio, name="aplicar_precio"),
    path(
        "agregar/confirmar/",
        views.confirmar_agregar_proveedor,
        name="confirmar_agregar_proveedor",
    ),
    path("agregar/volver/", views.volver_agregar_proveedor, name="volver_agregar_proveedor"),
    path("agregar/aplicar/", views.aplicar_agregar_proveedor, name="aplicar_agregar_proveedor"),
    path("<int:pk>/editar/", views.editar_proveedor, name="editar_proveedor"),
    path(
        "<int:pk>/editar/confirmar/",
        views.confirmar_editar_proveedor,
        name="confirmar_editar_proveedor",
    ),
    path(
        "<int:pk>/editar/volver/",
        views.volver_editar_proveedor,
        name="volver_editar_proveedor",
    ),
    path(
        "<int:pk>/editar/aplicar/",
        views.aplicar_editar_proveedor,
        name="aplicar_editar_proveedor",
    ),
    path("<int:pk>/baja/", views.baja_proveedor, name="baja_proveedor"),
    path("<int:pk>/baja/aplicar/", views.aplicar_baja_proveedor, name="aplicar_baja_proveedor"),
    path("<int:pk>/catalogo/", views.ver_catalogo, name="ver_catalogo"),
    path("<int:pk>/catalogo/descargar/", views.descargar_catalogo, name="descargar_catalogo"),
]
