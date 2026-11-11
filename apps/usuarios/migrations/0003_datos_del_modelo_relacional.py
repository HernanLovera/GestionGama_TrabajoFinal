"""
El usuario pasa a tener los datos del modelo relacional, su estado y sus roles.

Los datos que ya existían cambian de nombre (no se pierden). Los usuarios que
existían pasan al estado Activo si podían iniciar sesión, o Pendiente si no, y
reciben el rol que tenían con el rol provisorio de texto: el de gerente o el
Empleado. Después se quitan el rol de texto y los datos que el sistema ya no usa.

Las reglas de los datos (largos, obligatorios y la coherencia entre el estado y
la baja) se agregan en la migración siguiente, cuando todos los usuarios tienen
sus datos completos.
"""

from django.db import migrations, models


def pasar_a_estado_y_roles(apps, schema_editor):
    Usuario = apps.get_model("usuarios", "Usuario")
    Rol = apps.get_model("roles", "Rol")
    rol_de = {"gerente": Rol.objects.filter(pk=1), "empleado": Rol.objects.filter(pk=2)}
    for usuario in Usuario.objects.all():
        usuario.estado = "Activo" if usuario.is_active else "Pendiente"
        usuario.save(update_fields=["estado"])
        usuario.roles.set(rol_de.get(usuario.rol, Rol.objects.none()))


class Migration(migrations.Migration):

    dependencies = [
        ("usuarios", "0002_usuario_tema"),
        ("roles", "0002_datos_iniciales"),
    ]

    operations = [
        migrations.RenameField("usuario", "first_name", "nombre_usuario"),
        migrations.RenameField("usuario", "last_name", "apellido_usuario"),
        migrations.RenameField("usuario", "email", "correo_usuario"),
        migrations.RenameField("usuario", "dni", "dni_usuario"),
        migrations.RenameField("usuario", "telefono", "telefono_usuario"),
        migrations.RenameField("usuario", "direccion", "direccion_usuario"),
        migrations.AddField(
            model_name="usuario",
            name="estado",
            field=models.CharField(default="Pendiente", max_length=10),
        ),
        migrations.AddField(
            model_name="usuario",
            name="baja",
            field=models.BooleanField(default=False),
        ),
        migrations.AddField(
            model_name="usuario",
            name="roles",
            field=models.ManyToManyField(blank=True, related_name="usuarios", to="roles.rol"),
        ),
        migrations.RunPython(pasar_a_estado_y_roles, migrations.RunPython.noop),
        migrations.RemoveField(model_name="usuario", name="rol"),
        migrations.RemoveField(model_name="usuario", name="is_active"),
        migrations.RemoveField(model_name="usuario", name="date_joined"),
    ]
