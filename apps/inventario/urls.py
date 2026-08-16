from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "inventario:inventario",
# evitando colisiones con nombres de otros módulos.
app_name = "inventario"

urlpatterns = [
    path("", views.inventario, name="inventario"),
]
