"""
A quién le llega cada notificación — Gestión Gama.

Cada operación que el sistema anuncia tiene una regla, que dice a quién le
llega su notificación cuando sale bien, por el canal "Personal":

    quien            a quien la hizo (las de poca importancia)
    quien_y_gerente  a quien la hizo y al gerente (las que otro usuario puede
                     hacer con un permiso que el gerente le da a su rol)
    todos            a todos los usuarios activos (las importantes y las
                     automáticas que no son administrativas)
    gerente          al gerente (las administrativas)
    nadie            a nadie: no se notifican

Además, toda notificación le llega al gerente por "Gestión", salvo las de
"nadie". Las fallas no se avisan a todos: le llegan a quien hizo la operación
(y al gerente por "Gestión"), o, si la hizo el sistema o es de una sesión, al
gerente por los dos canales.
"""

from apps.usuarios.models import Usuario

from .models import UsuarioNotificacion

PERSONAL = UsuarioNotificacion.Canal.PERSONAL
GESTION = UsuarioNotificacion.Canal.GESTION

QUIEN = "quien"
QUIEN_Y_GERENTE = "quien_y_gerente"
TODOS = "todos"
GERENTE = "gerente"
NADIE = "nadie"

CLASIFICACIONES = ("categoría", "marca", "modelo", "tamaño")

REGLAS = {
    # Inventario
    **{f"Alta de {clasificacion}": QUIEN for clasificacion in CLASIFICACIONES},
    **{f"Baja de {clasificacion}": QUIEN for clasificacion in CLASIFICACIONES},
    "Alta de producto": QUIEN,
    "Modificación de producto": QUIEN,
    "Baja de producto": QUIEN,
    "Fraccionamiento de producto": QUIEN,
    "Modificación de umbral mínimo": QUIEN,
    "Carga de lotes": QUIEN,
    "Modificación de lotes": QUIEN,
    "Modificación de fórmula de cálculo": TODOS,
    "Modificación de precio en masa": TODOS,
    "Vencimiento de lotes": TODOS,
    # Descuentos
    "Alta de descuento por expiración": QUIEN,
    "Modificación de descuento por expiración": QUIEN,
    "Baja de descuento por expiración": QUIEN,
    "Alta de descuento por plazo": QUIEN,
    "Modificación de descuento por plazo": QUIEN,
    "Baja de descuento por plazo": QUIEN,
    "Activación de descuento por plazo": TODOS,
    "Desactivación de descuento por plazo": TODOS,
    "Inicio de descuento por expiración": TODOS,
    "Fin de descuento por expiración": TODOS,
    "Inicio de descuento por plazo": TODOS,
    "Fin de descuento por plazo": TODOS,
    # Ventas
    "Registro de venta": QUIEN,
    "Anulación de venta": QUIEN,
    "Confirmación de reserva": QUIEN,
    "Cancelación de reserva": QUIEN,
    "Cancelación automática de reserva": TODOS,
    # El cajero que creó la orden y el gerente, que devuelve el dinero desde el
    # panel de Mercado Pago si corresponde.
    "Pago sin registrar": QUIEN_Y_GERENTE,
    # Clientes
    "Alta de cliente": QUIEN,
    "Modificación de cliente": QUIEN,
    "Baja de cliente": QUIEN,
    "Reactivación de cliente": QUIEN,
    "Nueva reserva": TODOS,
    "Notificación de promoción": NADIE,
    "Clientes sin notificar": GERENTE,
    "Correo no enviado": TODOS,
    # Usuarios
    "Inicio de sesión": NADIE,
    "Cierre de sesión": NADIE,
    "Sesión vencida": NADIE,
    "Inicio de sesión bloqueado": GERENTE,
    "Solicitud de registro": GERENTE,
    "Vencimiento de registro": GERENTE,
    "Alta de usuario": GERENTE,
    "Rechazo de registro": GERENTE,
    "Modificación de roles": GERENTE,
    "Baja de usuario": GERENTE,
    "Reactivación de usuario": GERENTE,
    "Modificación de usuario": QUIEN,
    "Vinculación con Google": QUIEN,
    # Roles
    "Alta de rol": GERENTE,
    "Modificación de rol": GERENTE,
    "Baja de rol": GERENTE,
    # Proveedores
    "Alta de proveedor": QUIEN,
    "Modificación de proveedor": QUIEN,
    "Baja de proveedor": QUIEN,
    "Actualización de catálogo": QUIEN,
    "Modificación manual de catálogo": QUIEN,
    "Catálogo rechazado": GERENTE,
    "Catálogo con observaciones": GERENTE,
    "Consulta de disponibilidad": QUIEN_Y_GERENTE,
    "Consulta finalizada": QUIEN_Y_GERENTE,
    "Respuesta de consulta": NADIE,
    "Respuestas de consulta listas": GERENTE,
    "Cierre de consulta": GERENTE,
    "Reposición automática": GERENTE,
    "Correos de consulta no enviados": QUIEN_Y_GERENTE,
    "Aplicación de precio de compra": TODOS,
    # Pedidos
    "Pedido de mercancía": TODOS,
    "Pedido de reposición automática": TODOS,
    "Llegada de pedido": TODOS,
    "Rechazo de pedido": TODOS,
    "Reposición no concretada": QUIEN_Y_GERENTE,
    # Informes
    "Informe mensual generado": GERENTE,
    "Informe mensual no generado": GERENTE,
    "Informe mensual sin enviar": GERENTE,
    "Informe de ventas generado": GERENTE,
    "Informe de ventas no generado": GERENTE,
    "Informe de ventas sin enviar": GERENTE,
    # Auditoría
    "Reporte de auditoría generado": GERENTE,
    "Reporte de auditoría no generado": GERENTE,
    "Reporte de auditoría sin enviar": GERENTE,
}

# Las operaciones de las sesiones: sus fallas le llegan al gerente.
SESIONES = {"Inicio de sesión", "Cierre de sesión", "Sesión vencida"}


def destinatarios(operacion, usuario, exito):
    """
    A quién le llega la notificación de la operación, hecha por el usuario (o
    por el sistema, sin usuario), que salió bien o falló: una lista de pares
    (usuario, canal), sin repetidos.
    """
    # Activos: ni dados de baja (la base no admite un usuario activo dado de
    # baja) ni con el registro pendiente.
    activos = Usuario.objects.filter(estado=Usuario.Estado.ACTIVO)
    gerente = activos.filter(roles__pk=1).first()
    regla = REGLAS[operacion]

    if not exito and usuario is not None and operacion not in SESIONES:
        # La falla de un usuario, solo a él.
        personales = [usuario]
    elif not exito or (usuario is None and regla in (QUIEN, QUIEN_Y_GERENTE)):
        # Las fallas del sistema y de las sesiones, y lo que hace el sistema
        # en lugar de un usuario, al gerente.
        personales = [gerente]
    elif regla == NADIE:
        return []
    else:
        personales = {
            QUIEN: [usuario],
            QUIEN_Y_GERENTE: [usuario, gerente],
            TODOS: list(activos.order_by("pk")),
            GERENTE: [gerente],
        }[regla]

    # Por "Personal", cada uno una sola vez; y el gerente, por "Gestión".
    lista = [(destinatario, PERSONAL) for destinatario in dict.fromkeys(personales)]
    lista.append((gerente, GESTION))
    return [(destinatario, canal) for destinatario, canal in lista if destinatario is not None]
