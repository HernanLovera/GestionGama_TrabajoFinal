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
    path("consultas/<int:pk>/", views.ver_consulta, name="ver_consulta"),
    path("consultas/<int:pk>/respuestas/", views.respuestas_consulta, name="respuestas_consulta"),
    path("consultas/<int:pk>/finalizar/", views.finalizar_consulta, name="finalizar_consulta"),
    path(
        "consultas/<int:pk>/finalizar/aplicar/",
        views.aplicar_finalizar_consulta,
        name="aplicar_finalizar_consulta",
    ),
    path("grafico/", views.grafico, name="grafico"),
    path("grafico/sugerencias/", views.sugerencias_grafico, name="sugerencias_grafico"),
    path("grafico/confirmar/", views.confirmar_precio, name="confirmar_precio"),
    path("grafico/aplicar/", views.aplicar_precio, name="aplicar_precio"),
    path(
        "agregar/confirmar/",
        views.confirmar_agregar_proveedor,
        name="confirmar_agregar_proveedor",
    ),
    path(
        "agregar/columnas/",
        views.columnas_agregar_proveedor,
        name="columnas_agregar_proveedor",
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
        "<int:pk>/editar/columnas/",
        views.columnas_editar_proveedor,
        name="columnas_editar_proveedor",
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
    path("<int:pk>/pendientes/", views.pendientes_proveedor, name="pendientes_proveedor"),
    path("<int:pk>/catalogo/", views.ver_catalogo, name="ver_catalogo"),
    path("<int:pk>/catalogo/descargar/", views.descargar_catalogo, name="descargar_catalogo"),
    path("<int:pk>/catalogo/editar/", views.editar_catalogo, name="editar_catalogo"),
    path("<int:pk>/catalogo/confirmar/", views.confirmar_catalogo, name="confirmar_catalogo"),
    path("<int:pk>/catalogo/volver/", views.volver_catalogo, name="volver_catalogo"),
    path("<int:pk>/catalogo/aplicar/", views.aplicar_catalogo, name="aplicar_catalogo"),
    # La página del enlace que recibe el proveedor en el correo de la
    # consulta: no pide sesión.
    path("responder/<str:codigo>/", views.responder_consulta, name="responder_consulta"),
    path(
        "responder/<str:codigo>/confirmar/",
        views.confirmar_respuesta,
        name="confirmar_respuesta",
    ),
    path("responder/<str:codigo>/aplicar/", views.aplicar_respuesta, name="aplicar_respuesta"),
    path(
        "responder/<str:codigo>/cancelar/",
        views.cancelar_respuesta,
        name="cancelar_respuesta",
    ),
]
