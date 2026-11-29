"""
Registro de las operaciones en los logs de auditoría — Gestión Gama.

Cada operación del sistema registra su log dentro de su misma transacción: si
el log no se puede guardar, la operación tampoco queda. El log toma el tipo y
el módulo de la lista de las operaciones, la fecha y hora del momento, quién la
hizo (o el sistema) y cómo estaba antes y después lo que cambió. Los datos
sensibles nunca se guardan.
"""

from datetime import date, datetime, time
from decimal import Decimal
from uuid import UUID

from django.db.models.fields.files import FieldFile
from django.utils import timezone

from .models import LogAuditoria

ALTA = LogAuditoria.Tipo.ALTA
BAJA = LogAuditoria.Tipo.BAJA
MODIFICACION = LogAuditoria.Tipo.MODIFICACION
INICIO = LogAuditoria.Tipo.INICIO_DE_SESION
CIERRE = LogAuditoria.Tipo.CIERRE_DE_SESION
M = LogAuditoria.Modulo

# Las operaciones que se registran, con su tipo y su módulo. Lo que no está
# acá (las consultas, los avisos de fallas) no es un log.
OPERACIONES = {
    # Inventario
    "Alta de categoría": (ALTA, M.INVENTARIO),
    "Alta de marca": (ALTA, M.INVENTARIO),
    "Alta de modelo": (ALTA, M.INVENTARIO),
    "Alta de tamaño": (ALTA, M.INVENTARIO),
    "Baja de categoría": (BAJA, M.INVENTARIO),
    "Baja de marca": (BAJA, M.INVENTARIO),
    "Baja de modelo": (BAJA, M.INVENTARIO),
    "Baja de tamaño": (BAJA, M.INVENTARIO),
    "Alta de producto": (ALTA, M.INVENTARIO),
    "Modificación de producto": (MODIFICACION, M.INVENTARIO),
    "Baja de producto": (BAJA, M.INVENTARIO),
    "Fraccionamiento de producto": (MODIFICACION, M.INVENTARIO),
    "Modificación de umbral mínimo": (MODIFICACION, M.INVENTARIO),
    "Carga de lotes": (ALTA, M.INVENTARIO),
    "Modificación de lotes": (MODIFICACION, M.INVENTARIO),
    "Vencimiento de lotes": (BAJA, M.INVENTARIO),
    "Modificación de fórmula de cálculo": (MODIFICACION, M.INVENTARIO),
    "Modificación de precio en masa": (MODIFICACION, M.INVENTARIO),
    # Descuentos
    "Alta de descuento por plazo": (ALTA, M.DESCUENTOS),
    "Alta de descuento por expiración": (ALTA, M.DESCUENTOS),
    "Modificación de descuento por plazo": (MODIFICACION, M.DESCUENTOS),
    "Modificación de descuento por expiración": (MODIFICACION, M.DESCUENTOS),
    "Baja de descuento por plazo": (BAJA, M.DESCUENTOS),
    "Baja de descuento por expiración": (BAJA, M.DESCUENTOS),
    "Activación de descuento por plazo": (MODIFICACION, M.DESCUENTOS),
    "Desactivación de descuento por plazo": (MODIFICACION, M.DESCUENTOS),
    "Inicio de descuento por expiración": (MODIFICACION, M.DESCUENTOS),
    "Fin de descuento por expiración": (MODIFICACION, M.DESCUENTOS),
    # Ventas
    "Registro de venta": (ALTA, M.VENTAS),
    "Anulación de venta": (MODIFICACION, M.VENTAS),
    "Confirmación de reserva": (MODIFICACION, M.VENTAS),
    "Cancelación de reserva": (MODIFICACION, M.VENTAS),
    "Cancelación automática de reserva": (MODIFICACION, M.VENTAS),
    "Pago sin registrar": (MODIFICACION, M.VENTAS),
    # Clientes
    "Alta de cliente": (ALTA, M.CLIENTES),
    "Modificación de cliente": (MODIFICACION, M.CLIENTES),
    "Baja de cliente": (BAJA, M.CLIENTES),
    "Reactivación de cliente": (MODIFICACION, M.CLIENTES),
    "Nueva reserva": (ALTA, M.CLIENTES),
    # Usuarios
    "Solicitud de registro": (ALTA, M.USUARIOS),
    "Confirmación de correo": (MODIFICACION, M.USUARIOS),
    "Alta de usuario": (ALTA, M.USUARIOS),
    "Rechazo de registro": (BAJA, M.USUARIOS),
    "Vencimiento de registro": (MODIFICACION, M.USUARIOS),
    "Modificación de usuario": (MODIFICACION, M.USUARIOS),
    "Modificación de roles": (MODIFICACION, M.USUARIOS),
    "Baja de usuario": (BAJA, M.USUARIOS),
    "Reactivación de usuario": (MODIFICACION, M.USUARIOS),
    "Vinculación con Google": (MODIFICACION, M.USUARIOS),
    "Inicio de sesión": (INICIO, M.USUARIOS),
    "Inicio de sesión bloqueado": (INICIO, M.USUARIOS),
    "Cierre de sesión": (CIERRE, M.USUARIOS),
    "Sesión vencida": (CIERRE, M.USUARIOS),
    # Roles
    "Alta de rol": (ALTA, M.ROLES),
    "Modificación de rol": (MODIFICACION, M.ROLES),
    "Baja de rol": (BAJA, M.ROLES),
    # Proveedores
    "Alta de proveedor": (ALTA, M.PROVEEDORES),
    "Modificación de proveedor": (MODIFICACION, M.PROVEEDORES),
    "Baja de proveedor": (BAJA, M.PROVEEDORES),
    "Actualización de catálogo": (MODIFICACION, M.PROVEEDORES),
    "Modificación manual de catálogo": (MODIFICACION, M.PROVEEDORES),
    "Aplicación de precio de compra": (MODIFICACION, M.PROVEEDORES),
    "Consulta de disponibilidad": (ALTA, M.PROVEEDORES),
    "Reposición automática": (ALTA, M.PROVEEDORES),
    "Respuesta de consulta": (MODIFICACION, M.PROVEEDORES),
    "Cierre de consulta": (MODIFICACION, M.PROVEEDORES),
    "Consulta finalizada": (MODIFICACION, M.PROVEEDORES),
    # Pedidos
    "Pedido de mercancía": (ALTA, M.PEDIDOS),
    "Pedido de reposición automática": (ALTA, M.PEDIDOS),
    "Llegada de pedido": (MODIFICACION, M.PEDIDOS),
    "Rechazo de pedido": (MODIFICACION, M.PEDIDOS),
    # Informes y auditoría
    "Informe mensual generado": (ALTA, M.INFORMES),
    "Informe de ventas generado": (ALTA, M.INFORMES),
    "Reporte de auditoría generado": (ALTA, M.AUDITORIA),
}

# Los datos que nunca se guardan en un log: cualquiera permitiría entrar a algo.
SENSIBLES = {
    "password",
    "contrasena_registro",
    "id_google_usuario",
    "clave_cobro",
    "codigo_enlace",
}
PROTEGIDO = "(dato protegido)"
CAMBIADO = "(dato cambiado)"


def registrar_log(operacion, usuario=None, anterior=None, posterior=None):
    """
    Registra el log de la operación, con el tipo y el módulo de la lista, la
    fecha y hora del momento, el usuario (sin usuario, el sistema) y las
    instancias anterior y posterior, sin los datos sensibles. Se llama dentro de
    la transacción de la operación: si el log falla, la operación se deshace.
    """
    if operacion not in OPERACIONES:
        raise ValueError(f"La operación {operacion} no está en la lista de auditoría.")
    tipo, modulo = OPERACIONES[operacion]
    return LogAuditoria.objects.create(
        tipo_operacion=tipo,
        operacion=operacion,
        modulo=modulo,
        fecha_hora=timezone.now(),
        usuario=usuario,
        nombre_usuario=(
            LogAuditoria.SISTEMA
            if usuario is None
            else f"{usuario.nombre_usuario} {usuario.apellido_usuario}"
        ),
        instancia_anterior=_proteger(anterior, posterior),
        instancia_posterior=_proteger(posterior, anterior, es_posterior=True),
    )


def agregar_afectado(anterior, posterior, nombre, antes, despues, identificacion):
    """
    Suma a las dos instancias un objeto afectado por la operación, con su
    identificación (los datos de `identificacion`) y solo los datos que la
    operación le cambió. Si no le cambió nada, no se suma.
    """
    cambiados = [
        clave
        for clave in despues
        if clave not in identificacion and antes.get(clave) != despues[clave]
    ]
    if not cambiados:
        return
    anterior[nombre] = {clave: antes.get(clave) for clave in (*identificacion, *cambiados)}
    posterior[nombre] = {clave: despues[clave] for clave in (*identificacion, *cambiados)}


def instancia(objeto):
    """
    Los campos propios del objeto y sus valores: las referencias, por su
    nombre; los importes, las fechas y los archivos, en su formato exacto. Sin
    el número interno.
    """
    datos = {}
    for campo in objeto._meta.concrete_fields:
        if campo.primary_key:
            continue
        if campo.is_relation:
            relacionado = getattr(objeto, campo.name)
            datos[campo.name] = None if relacionado is None else str(relacionado)
        else:
            datos[campo.name] = _valor(getattr(objeto, campo.attname))
    return datos


def _valor(valor):
    """Un valor como se guarda en el JSON del log, sin formato."""
    if isinstance(valor, datetime):
        return (
            timezone.localtime(valor).isoformat() if timezone.is_aware(valor) else valor.isoformat()
        )
    if isinstance(valor, (date, time)):
        return valor.isoformat()
    if isinstance(valor, (Decimal, UUID)):
        return str(valor)
    if isinstance(valor, FieldFile):
        return valor.name or None
    return valor


def _proteger(datos, otros=None, es_posterior=False):
    """
    Una instancia sin los datos sensibles: con valor, "(dato protegido)";
    vacíos, nada; y en la posterior, si cambiaron respecto de la anterior,
    "(dato cambiado)". Recorre los objetos y sus renglones.
    """
    if isinstance(datos, dict):
        par = otros if isinstance(otros, dict) else {}
        resultado = {}
        for clave, valor in datos.items():
            if clave not in SENSIBLES:
                resultado[clave] = _proteger(valor, par.get(clave), es_posterior)
            elif valor in (None, ""):
                resultado[clave] = None
            elif es_posterior and clave in par and par[clave] != valor:
                resultado[clave] = CAMBIADO
            else:
                resultado[clave] = PROTEGIDO
        return resultado
    if isinstance(datos, list):
        par = otros if isinstance(otros, list) else []
        return [
            _proteger(valor, par[indice] if indice < len(par) else None, es_posterior)
            for indice, valor in enumerate(datos)
        ]
    return datos
