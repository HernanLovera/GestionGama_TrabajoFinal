from django.urls import path

from . import views

# app_name crea un namespace para las URLs de esta app. Permite referenciarlas
# como "usuarios:login" en lugar de solo "login", evitando colisiones cuando
# otros módulos definan rutas con nombres parecidos.
app_name = "usuarios"

urlpatterns = [
    path("login/", views.login_vista, name="login"),
]
