from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "informes:informes",
# evitando colisiones con nombres de otros módulos.
app_name = "informes"

urlpatterns = [
    path("", views.informes, name="informes"),
    path("<int:pk>/", views.ver_informe, name="ver_informe"),
    path("<int:pk>/pdf/", views.pdf_informe, name="pdf_informe"),
    path("<int:pk>/descargar/", views.descargar_informe, name="descargar_informe"),
    # Generar un informe a pedido: una dirección por paso de las ventanas.
    path("nuevo/", views.nuevo_informe, name="nuevo_informe"),
    path("nuevo/confirmar/", views.confirmar_informe, name="confirmar_informe"),
    path("nuevo/volver/", views.volver_informe, name="volver_informe"),
    path("nuevo/aplicar/", views.aplicar_informe, name="aplicar_informe"),
]
