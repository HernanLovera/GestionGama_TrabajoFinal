from django.urls import path

from . import views

app_name = "ventas"

urlpatterns = [
    path("", views.ventas, name="ventas"),
    path("<int:pk>/productos/", views.productos_venta, name="productos_venta"),
    path("reservas/<int:pk>/productos/", views.productos_reserva, name="productos_reserva"),
    path("reservas/<int:pk>/cancelar/", views.cancelar_reserva, name="cancelar_reserva"),
    path(
        "reservas/<int:pk>/cancelar/aplicar/",
        views.aplicar_cancelacion_reserva,
        name="aplicar_cancelacion_reserva",
    ),
    path("reservas/<int:pk>/confirmar/", views.confirmar_reserva, name="confirmar_reserva"),
    path(
        "reservas/<int:pk>/confirmar/cobro/",
        views.cobro_confirmacion_reserva,
        name="cobro_confirmacion_reserva",
    ),
    path(
        "reservas/<int:pk>/confirmar/volver/",
        views.volver_confirmacion_reserva,
        name="volver_confirmacion_reserva",
    ),
    path(
        "reservas/<int:pk>/confirmar/aplicar/",
        views.aplicar_confirmacion_reserva,
        name="aplicar_confirmacion_reserva",
    ),
    path(
        "reservas/<int:pk>/confirmar/cobro/estado/",
        views.estado_cobro_reserva,
        name="estado_cobro_reserva",
    ),
    path(
        "reservas/<int:pk>/confirmar/cobro/cancelar/",
        views.cancelar_cobro_reserva,
        name="cancelar_cobro_reserva",
    ),
    path(
        "reservas/<int:pk>/confirmar/cobro/simular/",
        views.simular_pago_reserva,
        name="simular_pago_reserva",
    ),
    path("<int:pk>/anular/", views.anular_venta, name="anular_venta"),
    path("<int:pk>/anular/confirmar/", views.confirmar_anulacion, name="confirmar_anulacion"),
    path("<int:pk>/anular/volver/", views.volver_anulacion, name="volver_anulacion"),
    path("<int:pk>/anular/aplicar/", views.aplicar_anulacion, name="aplicar_anulacion"),
    path("historial-descuentos/", views.historial_descuentos, name="historial_descuentos"),
    path("registrar/", views.registrar_venta, name="registrar_venta"),
    path("registrar/agregar/", views.agregar_producto, name="agregar_producto"),
    path("registrar/quitar/", views.quitar_producto, name="quitar_producto"),
    path("registrar/confirmar/", views.confirmar_venta, name="confirmar_venta"),
    path("registrar/volver/", views.volver_venta, name="volver_venta"),
    path("registrar/cancelar/", views.cancelar_venta, name="cancelar_venta"),
    path("registrar/cobrar/", views.cobrar_venta, name="cobrar_venta"),
    path("registrar/cobro/estado/", views.estado_cobro, name="estado_cobro"),
    path("registrar/cobro/cancelar/", views.cancelar_cobro, name="cancelar_cobro"),
    path("registrar/cobro/simular/", views.simular_pago, name="simular_pago"),
    path("pasarela/aviso/", views.aviso_pasarela, name="aviso_pasarela"),
]
