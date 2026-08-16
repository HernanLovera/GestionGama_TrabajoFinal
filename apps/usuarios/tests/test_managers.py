"""
Tests del UsuarioManager — Gestión Gama.

Verifican que la creación de usuarios respete las reglas del RF-17 y RF-18:
las cuentas nuevas quedan inactivas hasta que el gerente las apruebe, y el
gerente inicial creado con createsuperuser es la excepción que rompe ese
círculo.
"""

import pytest

from apps.usuarios.models import Usuario


@pytest.mark.django_db
class TestCrearUsuario:
    """Creación de cuentas comunes mediante create_user()."""

    def test_crea_usuario_con_los_valores_por_defecto(self):
        usuario = Usuario.objects.create_user(
            email="empleado@gama.com",
            password="clave-segura-123",
        )

        assert usuario.email == "empleado@gama.com"
        assert usuario.rol == "empleado"
        # RF-17/RF-18: la cuenta queda pendiente de aprobación del gerente.
        assert usuario.is_active is False
        assert usuario.is_staff is False
        assert usuario.is_superuser is False

    def test_la_contrasena_se_almacena_hasheada(self):
        """
        RNF-11: las contraseñas nunca deben guardarse en texto plano.

        check_password() compara contra el hash; el atributo password contiene
        el hash y no el valor original.
        """
        usuario = Usuario.objects.create_user(
            email="empleado@gama.com",
            password="clave-segura-123",
        )

        assert usuario.password != "clave-segura-123"
        assert usuario.check_password("clave-segura-123") is True
        assert usuario.check_password("otra-clave") is False

    def test_normaliza_el_dominio_del_correo(self):
        """
        normalize_email() pasa a minúsculas la parte del dominio, evitando que
        el mismo correo se registre dos veces escrito de formas distintas.
        """
        usuario = Usuario.objects.create_user(
            email="Empleado@GAMA.COM",
            password="clave-segura-123",
        )

        assert usuario.email == "Empleado@gama.com"

    def test_rechaza_la_creacion_sin_correo(self):
        """El correo es el identificador único del sistema: no puede faltar."""
        with pytest.raises(ValueError):
            Usuario.objects.create_user(email="", password="clave-segura-123")

    def test_permite_sobreescribir_los_valores_por_defecto(self):
        usuario = Usuario.objects.create_user(
            email="aprobado@gama.com",
            password="clave-segura-123",
            is_active=True,
            rol="gerente",
        )

        assert usuario.is_active is True
        assert usuario.rol == "gerente"


@pytest.mark.django_db
class TestCrearSuperusuario:
    """Creación del gerente inicial mediante create_superuser()."""

    def test_crea_gerente_activo(self):
        """
        El gerente inicial no puede ser aprobado por nadie, porque todavía no
        existe ningún gerente: por eso nace activo.
        """
        usuario = Usuario.objects.create_superuser(
            email="gerente@gama.com",
            password="clave-segura-123",
        )

        assert usuario.rol == "gerente"
        assert usuario.is_active is True
        assert usuario.is_staff is True
        assert usuario.is_superuser is True

    def test_rechaza_superusuario_sin_is_staff(self):
        with pytest.raises(ValueError):
            Usuario.objects.create_superuser(
                email="gerente@gama.com",
                password="clave-segura-123",
                is_staff=False,
            )

    def test_rechaza_superusuario_sin_is_superuser(self):
        with pytest.raises(ValueError):
            Usuario.objects.create_superuser(
                email="gerente@gama.com",
                password="clave-segura-123",
                is_superuser=False,
            )
