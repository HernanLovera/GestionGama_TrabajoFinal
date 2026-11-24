from django.urls import path

from . import views

# El namespace permite referenciar las rutas como "notificaciones:lista",
# evitando colisiones con nombres de otros módulos.
app_name = "notificaciones"

urlpatterns = [
    # El panel: la lista de cada pestaña, la ventana de cada notificación y el
    # punto de aviso.
    path("", views.lista, name="lista"),
    path("<int:pk>/abrir/", views.abrir, name="abrir"),
    path("punto/", views.punto, name="punto"),
]
