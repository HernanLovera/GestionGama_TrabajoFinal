"""
URL configuration for config project.

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/6.1/topics/http/urls/
Examples:
Function views
    1. Add an import:  from my_app import views
    2. Add a URL to urlpatterns:  path('', views.home, name='home')
Class-based views
    1. Add an import:  from other_app.views import Home
    2. Add a URL to urlpatterns:  path('', Home.as_view(), name='home')
Including another URLconf
    1. Import the include() function: from django.urls import include, path
    2. Add a URL to urlpatterns:  path('blog/', include('blog.urls'))
"""

from django.contrib import admin
from django.urls import include, path
from django.views.generic import RedirectView

urlpatterns = [
    path("admin/", admin.site.urls),
    # La raíz del sitio redirige al login, de modo que al entrar a
    # http://127.0.0.1:8000/ aparezca directamente esa pantalla.
    #
    # Se usa una redirección en lugar de apuntar la raíz a la vista del login
    # porque más adelante, cuando exista la pantalla principal, esta ruta va a
    # decidir a dónde mandar al usuario según si tiene sesión activa o no.
    path("", RedirectView.as_view(pattern_name="usuarios:login"), name="inicio"),
    # Rutas del módulo de usuarios, sin prefijo: el login queda en /login/
    path("", include("apps.usuarios.urls")),
    path("inventario/", include("apps.inventario.urls")),
    path("ventas/", include("apps.ventas.urls")),
    path("descuentos/", include("apps.descuentos.urls")),
    path("clientes/", include("apps.clientes.urls")),
    path("pedidos/", include("apps.pedidos.urls")),
    path("proveedores/", include("apps.proveedores.urls")),
    path("roles/", include("apps.roles.urls")),
    path("informes/", include("apps.informes.urls")),
    path("auditoria/", include("apps.auditoria.urls")),
    path("notificaciones/", include("apps.notificaciones.urls")),
]
