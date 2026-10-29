from django.urls import path

from . import views

app_name = "ventas"

urlpatterns = [
    path("", views.ventas, name="ventas"),
    path("<int:pk>/productos/", views.productos_venta, name="productos_venta"),
    path("historial-descuentos/", views.historial_descuentos, name="historial_descuentos"),
    path("registrar/", views.registrar_venta, name="registrar_venta"),
    path("registrar/agregar/", views.agregar_producto, name="agregar_producto"),
    path("registrar/quitar/", views.quitar_producto, name="quitar_producto"),
    path("registrar/confirmar/", views.confirmar_venta, name="confirmar_venta"),
    path("registrar/volver/", views.volver_venta, name="volver_venta"),
    path("registrar/cancelar/", views.cancelar_venta, name="cancelar_venta"),
    path("registrar/cobrar/", views.cobrar_venta, name="cobrar_venta"),
]
