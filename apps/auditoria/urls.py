from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "auditoria:logs",
# evitando colisiones con nombres de otros módulos.
app_name = "auditoria"

urlpatterns = [
    path("", views.logs, name="logs"),
    path("<int:pk>/", views.ver_log, name="ver_log"),
    # La pestaña de los reportes y cada reporte, con su PDF y su descarga.
    path("reportes/", views.reportes, name="reportes"),
    path("reportes/<int:pk>/", views.ver_reporte, name="ver_reporte"),
    path("reportes/<int:pk>/pdf/", views.pdf_reporte, name="pdf_reporte"),
    path("reportes/<int:pk>/descargar/", views.descargar_reporte, name="descargar_reporte"),
    # Generar un reporte: una dirección por paso de las ventanas.
    path("reportes/nuevo/", views.nuevo_reporte, name="nuevo_reporte"),
    path("reportes/nuevo/confirmar/", views.confirmar_reporte, name="confirmar_reporte"),
    path("reportes/nuevo/volver/", views.volver_reporte, name="volver_reporte"),
    path("reportes/nuevo/aplicar/", views.aplicar_reporte, name="aplicar_reporte"),
]
