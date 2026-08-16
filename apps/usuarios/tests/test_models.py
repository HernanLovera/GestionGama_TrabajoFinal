"""
Tests del modelo Usuario — Gestión Gama.
"""

import pytest
from django.db import IntegrityError

from apps.usuarios.models import Usuario


@pytest.mark.django_db
class TestModeloUsuario:

    def test_usuario_nuevo_tiene_rol_empleado_y_esta_inactivo(self):
        """
        RF-17: toda cuenta nueva nace con rol Empleado y sin poder ingresar
        hasta que el gerente la apruebe (CU-18).
        """
        usuario = Usuario.objects.create_user(
            email="test@gama.com",
            password="clave-segura-123",
        )

        assert usuario.rol == "empleado"
        assert usuario.is_active is False

    def test_el_correo_es_unico(self):
        """
        Al ser el USERNAME_FIELD, el correo identifica al usuario: dos cuentas
        con el mismo correo harían ambigua la autenticación.
        """
        Usuario.objects.create_user(email="test@gama.com", password="clave-123")

        with pytest.raises(IntegrityError):
            Usuario.objects.create_user(email="test@gama.com", password="otra-456")

    def test_el_modelo_no_tiene_campo_username(self):
        """
        RF-17: la autenticación es por correo. El campo username heredado de
        AbstractUser fue eliminado, y USERNAME_FIELD apunta al correo.
        """
        campos = [campo.name for campo in Usuario._meta.get_fields()]

        assert "username" not in campos
        assert Usuario.USERNAME_FIELD == "email"

    def test_representacion_en_texto(self):
        usuario = Usuario.objects.create_user(
            email="test@gama.com",
            password="clave-segura-123",
            first_name="Ana",
            last_name="Gomez",
        )

        assert "test@gama.com" in str(usuario)

    def test_acepta_los_campos_propios_del_dominio(self):
        """Campos que AbstractUser no provee y se agregaron al modelo."""
        usuario = Usuario.objects.create_user(
            email="test@gama.com",
            password="clave-segura-123",
            dni="30111222",
            telefono="3764-111222",
            direccion="Av. Mitre 1234",
        )

        assert usuario.dni == "30111222"
        assert usuario.telefono == "3764-111222"
        assert usuario.direccion == "Av. Mitre 1234"
