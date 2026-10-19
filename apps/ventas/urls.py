from django.urls import path

from . import views

app_name = "ventas"

urlpatterns = [
    path("", views.ventas, name="ventas"),
    path("<int:pk>/detalle/", views.detalle_venta, name="detalle_venta"),
    path("registrar/", views.registrar_venta, name="registrar_venta"),
    path("registrar/cancelar/", views.confirmar_cancelar_venta, name="confirmar_cancelar_venta"),
    path("registrar/volver/", views.volver_registrar_venta, name="volver_registrar_venta"),
    path("registrar/descartar/", views.descartar_venta, name="descartar_venta"),
    path("registrar/buscar/", views.buscar_por_codigo, name="buscar_por_codigo"),
    path("registrar/confirmar/", views.confirmar_venta, name="confirmar_venta"),
    path("registrar/aplicar/", views.aplicar_venta, name="aplicar_venta"),
]
