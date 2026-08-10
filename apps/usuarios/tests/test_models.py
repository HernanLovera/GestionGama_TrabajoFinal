import pytest

from apps.usuarios.models import Usuario


@pytest.mark.django_db
def test_usuario_nuevo_tiene_rol_empleado_y_esta_inactivo():
    usuario = Usuario.objects.create_user(email="test@gama.com", password="clave123")  # nosec B106
    assert usuario.rol == "empleado"  # nosec B101
    assert usuario.is_active is False  # nosec B101
