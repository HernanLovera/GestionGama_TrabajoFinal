"""
Las instancias de los logs de auditoría de usuarios — Gestión Gama.

Cómo se ven en el antes y el después de un log el registro de una cuenta y el
usuario, con sus roles como renglones. También registra el vencimiento de un
registro, junto con su log.
"""

from django.utils import timezone

from apps.auditoria.servicios import instancia, registrar_log

# Datos del usuario que no van en los logs: el último inicio de sesión (lo
# actualiza Django en cada ingreso; los ingresos tienen su propio log) y el
# tema elegido, que no es una operación.
FUERA_DEL_LOG = {"last_login", "tema"}


def datos_del_usuario(usuario):
    """Los datos del usuario, leído de la base, con sus roles por su nombre."""
    # Por su modelo: el usuario de la sesión llega envuelto (request.user).
    usuario = usuario._meta.model.objects.get(pk=usuario.pk)
    datos = {
        campo: valor for campo, valor in instancia(usuario).items() if campo not in FUERA_DEL_LOG
    }
    datos["roles"] = sorted(usuario.roles.values_list("nombre_rol", flat=True))
    return datos


def del_usuario(usuario):
    """El usuario, como parte de una instancia."""
    return {"usuario": datos_del_usuario(usuario)}


def del_registro(registro):
    """El registro de una cuenta, leído de la base."""
    return {"registro": instancia(type(registro).objects.get(pk=registro.pk))}


def vencer_con_log(registro):
    """
    Pasa el registro a Vencido y registra su log, del sistema, juntos. Se llama
    con el registro bloqueado, dentro de una transacción.
    """
    anterior = del_registro(registro)
    registro.estado = type(registro).Estado.VENCIDO
    registro.save(update_fields=["estado"])
    registrar_log("Vencimiento de registro", None, anterior, del_registro(registro))


# ---------------------------------------------------------------------------- las sesiones


def registrar_inicio(usuario, metodo, dispositivo):
    """El log del inicio de sesión: el método y el dispositivo."""
    registrar_log(
        "Inicio de sesión",
        usuario,
        None,
        {"sesión": {"método": metodo, "dispositivo": dispositivo}},
    )


def registrar_bloqueo(dispositivo, correo, intentos, hasta):
    """El log del bloqueo de un dispositivo, del sistema: hasta cuándo y el correo intentado."""
    registrar_log(
        "Inicio de sesión bloqueado",
        None,
        None,
        {
            "bloqueo": {
                "dispositivo": dispositivo,
                "correo": correo,
                "intentos": intentos,
                "hasta": timezone.localtime(hasta).isoformat(),
            }
        },
    )


def registrar_cierre(usuario):
    """El log del cierre de sesión: sin instancias, el log ya dice quién y cuándo."""
    registrar_log("Cierre de sesión", usuario)


def registrar_vencida(usuario, ultima_actividad, vencimiento):
    """El log de la sesión vencida, del sistema: de quién era y sus horarios."""
    registrar_log(
        "Sesión vencida",
        None,
        None,
        {
            "sesión": {
                "usuario": str(usuario),
                "última actividad": timezone.localtime(ultima_actividad).isoformat(),
                "vencimiento": timezone.localtime(vencimiento).isoformat(),
            }
        },
    )
