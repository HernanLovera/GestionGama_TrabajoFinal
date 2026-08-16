"""
Tests de las vistas del módulo de usuarios — Gestión Gama.

Cubren el CU-24 (Iniciar sesión) en sus tres caminos: el flujo exitoso, el
rechazo por credenciales inválidas y el bloqueo de cuentas todavía no aprobadas
por el gerente.
"""

import pytest
from django.urls import reverse

from apps.usuarios.models import Usuario

CLAVE = "clave-segura-123"


@pytest.fixture
def gerente(db):
    """Gerente activo, equivalente al creado con createsuperuser."""
    return Usuario.objects.create_superuser(email="gerente@gama.com", password=CLAVE)


@pytest.fixture
def pendiente(db):
    """
    Cuenta recién registrada, todavía sin aprobación del gerente.

    create_user() la deja con is_active=False (RF-17, RF-18).
    """
    return Usuario.objects.create_user(email="pendiente@gama.com", password=CLAVE)


@pytest.mark.django_db
class TestVistaLogin:

    def test_get_muestra_el_formulario(self, client):
        respuesta = client.get(reverse("usuarios:login"))

        assert respuesta.status_code == 200
        assert "usuarios/login.html" in [t.name for t in respuesta.templates]

    def test_login_exitoso_redirige_al_inventario(self, client, gerente):
        respuesta = client.post(
            reverse("usuarios:login"),
            {"email": gerente.email, "password": CLAVE},
        )

        assert respuesta.status_code == 302
        assert respuesta.url == reverse("inventario:inventario")

    def test_login_exitoso_deja_la_sesion_iniciada(self, client, gerente):
        client.post(
            reverse("usuarios:login"),
            {"email": gerente.email, "password": CLAVE},
        )

        # El id del usuario autenticado queda guardado en la sesión.
        assert client.session.get("_auth_user_id") == str(gerente.pk)

    def test_contrasena_incorrecta_muestra_error(self, client, gerente):
        respuesta = client.post(
            reverse("usuarios:login"),
            {"email": gerente.email, "password": "incorrecta"},
        )

        assert respuesta.status_code == 200
        assert "incorrectos" in respuesta.content.decode()
        assert "_auth_user_id" not in client.session

    def test_correo_inexistente_devuelve_el_mismo_mensaje(self, client):
        """
        CU-24: el mensaje no distingue si falló el correo o la contraseña.

        Especificar cuál de los dos es incorrecto le confirmaría a un atacante
        qué correos están registrados en el sistema.
        """
        respuesta = client.post(
            reverse("usuarios:login"),
            {"email": "nadie@gama.com", "password": CLAVE},
        )

        assert respuesta.status_code == 200
        assert "incorrectos" in respuesta.content.decode()

    def test_cuenta_pendiente_no_puede_ingresar(self, client, pendiente):
        """
        RF-17/RF-18: las cuentas creadas quedan inactivas hasta que el gerente
        las confirme (CU-18), y no pueden iniciar sesión mientras tanto.
        """
        respuesta = client.post(
            reverse("usuarios:login"),
            {"email": pendiente.email, "password": CLAVE},
        )

        assert respuesta.status_code == 200
        assert "_auth_user_id" not in client.session

    def test_correo_con_formato_invalido_muestra_error(self, client):
        respuesta = client.post(
            reverse("usuarios:login"),
            {"email": "no-es-un-correo", "password": CLAVE},
        )

        assert respuesta.status_code == 200
        assert "_auth_user_id" not in client.session

    def test_campos_vacios_muestran_error(self, client):
        respuesta = client.post(reverse("usuarios:login"), {"email": "", "password": ""})

        assert respuesta.status_code == 200
        assert "_auth_user_id" not in client.session

    def test_usuario_autenticado_es_redirigido(self, client, gerente):
        """
        Si ya hay sesión activa no tiene sentido mostrar el login: se lo manda
        directo al inventario.
        """
        client.force_login(gerente)

        respuesta = client.get(reverse("usuarios:login"))

        assert respuesta.status_code == 302
        assert respuesta.url == reverse("inventario:inventario")


@pytest.mark.django_db
class TestProteccionDeVistas:

    def test_inventario_requiere_sesion_iniciada(self, client):
        """
        El decorador @login_required es la protección real: ocultar el enlace
        en la sidebar es solo cosmético, ya que la URL puede escribirse a mano.
        """
        respuesta = client.get(reverse("inventario:inventario"))

        assert respuesta.status_code == 302
        assert reverse("usuarios:login") in respuesta.url

    def test_inventario_accesible_con_sesion_iniciada(self, client, gerente):
        client.force_login(gerente)

        respuesta = client.get(reverse("inventario:inventario"))

        assert respuesta.status_code == 200
