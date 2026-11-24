"""
El reporte de auditoría de un período — Gestión Gama.

Los logs del período, el HTML del reporte (a partir del cual WeasyPrint arma el
PDF) y el PDF. La plantilla auditoria/reporte.html es la base fija del reporte
(el encabezado, el pie, la tabla, las notas y los estilos); acá se arma el
detalle de cada log: lo que cambió de cada instancia, o todos sus datos si la
instancia está de un solo lado.
"""

import re

from django.conf import settings
from django.template.loader import render_to_string
from django.utils import timezone

from .models import LogAuditoria
from .presentacion import (
    DATOS_DE_LA_OPERACION,
    celda,
    con_formato,
    con_mayuscula,
    nombre_del_dato,
    partes_del_log,
)
from .servicios import PROTEGIDO

LOGO = settings.BASE_DIR / "static" / "img" / "icono_gestiongama_1024.png"
PERSONAS = {"cliente", "usuario", "registro"}


def logs_del_periodo(desde, hasta):
    """
    Los logs de los días del período, extremos incluidos, en hora de
    Argentina: por fecha y hora, del más antiguo al más reciente, y a la misma
    hora por el ID.
    """
    return LogAuditoria.objects.filter(
        fecha_hora__date__gte=desde, fecha_hora__date__lte=hasta
    ).order_by("fecha_hora", "pk")


def identificacion(nombre, datos):
    """
    Los datos que identifican a la instancia, según su nombre (las numeradas,
    como "producto 2", por el de su nombre sin el número), y cómo se leen: las
    personas, "Nombre Apellido (correo)"; lo demás, separado por " – ". Si
    falta un dato, se omite.
    """
    cuadro = {
        "categoría": ("nombre",),
        "marca": ("nombre",),
        "modelo": ("nombre",),
        "tamaño": ("nombre",),
        "producto": ("cod_producto", "nombre"),
        "fraccionado": ("cod_producto", "nombre"),
        "descuento": ("nombre_desc",),
        "descuento por expiración": ("nombre_desc",),
        "venta": ("cod_venta",),
        "reserva": ("cod_reserva",),
        "consulta": ("cod_consulta",),
        "pedido": ("cod_pedido",),
        "informe": ("cod_informe",),
        "cliente": ("nombre_cliente", "apellido_cliente", "correo_cliente"),
        "usuario": ("nombre_usuario", "apellido_usuario", "correo_usuario"),
        "registro": ("nombre_registro", "apellido_registro", "correo_registro"),
        "enlace": ("cliente", "descuento"),
        "rol": ("nombre_rol",),
        "proveedor": ("nombre_proveedor",),
        "respuesta": ("proveedor", "consulta"),
        "catálogo": ("proveedor",),
    }
    base = re.sub(r" \d+$", "", nombre)
    claves = cuadro.get(base, ())
    # Un dato que no está o que está vacío falta: se omite.
    valores = [
        con_formato(datos[clave]) if datos.get(clave) not in (None, "") else "" for clave in claves
    ]
    if base in PERSONAS:
        nombre_y_apellido = " ".join(valor for valor in valores[:2] if valor)
        texto = f"{nombre_y_apellido} ({valores[2]})" if valores[2] else nombre_y_apellido
    else:
        texto = " – ".join(valor for valor in valores if valor)
    return claves, texto.strip()


def en_linea(valor):
    """Un valor en la línea del detalle: una lista de valores sueltos, separados por comas."""
    if isinstance(valor, list):
        return ", ".join(con_formato(elemento) for elemento in valor) or "—"
    return con_formato(valor)


def es_tabla(valor):
    """Si el valor se muestra como una tabla: una lista de objetos, o un objeto."""
    return "encabezados" in celda(valor)


def detalle_de_la_instancia(nombre, antes, despues):
    """
    El detalle de una instancia: su nombre, su identificación, sus datos y sus
    listas. En los dos lados, solo lo que cambió; de un solo lado, todos sus
    datos, sin los protegidos. La identificación no se repite en los datos,
    salvo que haya cambiado.
    """
    en_los_dos = antes is not None and despues is not None
    datos = despues if despues is not None else antes
    claves_id, texto_id = identificacion(nombre, datos)
    lineas, listas = [], []
    if en_los_dos:
        claves = [*antes, *(clave for clave in despues if clave not in antes)]
        for clave in claves:
            valor_antes, valor_despues = antes.get(clave), despues.get(clave)
            if valor_antes == valor_despues:
                continue
            if es_tabla(valor_antes) or es_tabla(valor_despues):
                listas.append(
                    {
                        "nombre": nombre_del_dato(clave),
                        "antes": celda(valor_antes),
                        "despues": celda(valor_despues),
                    }
                )
            else:
                lineas.append(
                    (nombre_del_dato(clave), f"{en_linea(valor_antes)} → {en_linea(valor_despues)}")
                )
    else:
        for clave, valor in datos.items():
            if clave in claves_id or valor == PROTEGIDO:
                continue
            if es_tabla(valor):
                listas.append({"nombre": nombre_del_dato(clave), "despues": celda(valor)})
            else:
                lineas.append((nombre_del_dato(clave), en_linea(valor)))
    return {
        "nombre": con_mayuscula(nombre),
        "identificacion": texto_id,
        "lineas": lineas,
        "listas": listas,
    }


def detalle_del_log(log):
    """
    Las instancias del log, como en su ventana (primero las de Después y luego
    las que solo están en Antes), cada una con su detalle. Al final, si los
    hay, los datos sueltos, juntos en el bloque "Datos de la operación": como
    los datos de una instancia, si está en los dos lados, solo los que
    cambiaron (antes → después); si no, su valor.
    """
    anterior, posterior, objetos, sueltos = partes_del_log(log)
    detalles = [
        detalle_de_la_instancia(nombre, anterior.get(nombre), posterior.get(nombre))
        for nombre in objetos
    ]
    lineas = []
    for nombre in sueltos:
        antes, despues = anterior.get(nombre), posterior.get(nombre)
        if antes is not None and despues is not None:
            if antes != despues:
                lineas.append((nombre_del_dato(nombre), f"{en_linea(antes)} → {en_linea(despues)}"))
        else:
            lineas.append((nombre_del_dato(nombre), en_linea(despues if antes is None else antes)))
    if lineas:
        detalles.append(
            {"nombre": DATOS_DE_LA_OPERACION, "identificacion": "", "lineas": lineas, "listas": []}
        )
    return detalles


def html_del_reporte(logs, desde, hasta, codigo, fecha_hora, usuario):
    """
    Completa la plantilla del reporte.

    Recibe: los logs del período (logs_del_periodo), el comienzo y el fin del
    período, el código, la fecha y hora en que se pidió (si el período llega
    hasta ese día, los logs incluidos llegan hasta esa hora) y el gerente que lo
    pidió.
    Devuelve: el HTML del reporte.
    """
    logs = list(logs)
    fecha = timezone.localtime(fecha_hora).strftime("%d/%m/%Y %H:%M")
    # Si el período llega hasta el día en que se pide, incluye los logs hasta
    # ese momento: el reporte lo dice con la hora.
    if hasta == timezone.localdate(fecha_hora):
        fin = timezone.localtime(fecha_hora).strftime("%d/%m/%Y %H:%M:%S")
    else:
        fin = f"{hasta:%d/%m/%Y} 23:59:59"
    cantidad = len(logs)
    return render_to_string(
        "auditoria/reporte.html",
        {
            "codigo": codigo,
            "logo": LOGO.as_uri(),
            "periodo": f"Período: {desde:%d/%m/%Y} al {hasta:%d/%m/%Y}",
            "incluidos": (
                f"Registros incluidos: todos los comprendidos entre el {desde:%d/%m/%Y} "
                f"00:00:00 y el {fin}."
            ),
            "pie": (
                f"Generado por GestionGama+ · Solicitud manual · {fecha} · "
                f"Usuario: {usuario.nombre_usuario} {usuario.apellido_usuario}"
            ),
            "registros": [(log, detalle_del_log(log)) for log in logs],
            "fin": f"Fin del reporte: {cantidad} registro{'' if cantidad == 1 else 's'}.",
        },
    )


def pdf_del_reporte(html):
    """El PDF del reporte, armado por WeasyPrint a partir de su HTML."""
    from weasyprint import HTML

    return HTML(string=html).write_pdf()
