from django.urls import path

from . import views

app_name = "ventas"

urlpatterns = [
    path("", views.ventas, name="ventas"),
    path("<int:pk>/detalle/", views.detalle_venta, name="detalle_venta"),
]
