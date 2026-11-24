"""
Cómo se muestra un log en su ventana — Gestión Gama.

El log guarda cada dato con su nombre interno y su valor sin formato. Acá se
arma lo que ve el gerente: una tabla por instancia, con el nombre legible de
cada dato, sus valores con el formato del sistema y las filas que cambiaron.
Solo cambia cómo se muestra: el log guardado queda igual.
"""

import re
from datetime import date, datetime
from functools import cache

from django.apps import apps
from django.utils import timezone

VACIO = "—"
SIN_VALOR = object()
# El bloque de los datos sueltos de un log (D-1282).
DATOS_DE_LA_OPERACION = "Datos de la operación"

FECHA = re.compile(r"\d{4}-\d{2}-\d{2}")
FECHA_Y_HORA = re.compile(r"\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}(\.\d+)?([+-]\d{2}:\d{2}|Z)?")
DECIMAL = re.compile(r"-?\d+\.\d+")


@cache
def nombres_de_los_campos():
    """
    El nombre legible de cada campo de los modelos del sistema, por su nombre
    interno. Los modelos no cambian mientras el sistema corre: se arma una vez.
    """
    nombres = {}
    for modelo in apps.get_models():
        if not modelo.__module__.startswith("apps."):
            continue
        for campo in modelo._meta.concrete_fields:
            nombres.setdefault(campo.name, str(campo.verbose_name))
    return nombres


def con_mayuscula(texto):
    return texto[:1].upper() + texto[1:]


def nombre_del_dato(clave):
    """
    El nombre con que se muestra un dato: el de su campo en el modelo. Los que
    se llaman distinto según el modelo, y los lotes de un producto (que se
    llaman como un campo de la orden de pago, que no tiene log), siempre con
    el mismo nombre. Un dato que no es un campo, con los guiones bajos como
    espacios.
    """
    iguales = {
        "cod_producto": "Código del producto",
        "usuario": "Usuario",
        "nombre_usuario": "Nombre del usuario",
        "porcentaje_desc": "Porcentaje de descuento",
        "ganancia": "Ganancia (%)",
        "fecha_hora_registro": "Fecha y hora de registro",
        "lotes": "Lotes",
    }
    nombre = iguales.get(clave) or nombres_de_los_campos().get(clave) or clave.replace("_", " ")
    return con_mayuscula(nombre)


def con_formato(valor):
    """
    Un valor como lo lee el gerente: las fechas en dd/mm/aaaa, con la hora de
    Argentina si la tienen; los números con decimales con coma y punto de
    miles (sin "$": el log no distingue un importe de una cantidad); Sí y No;
    "—" si está vacío. Lo demás, tal cual.
    """
    if valor is None or valor == "":
        return VACIO
    if valor is True:
        return "Sí"
    if valor is False:
        return "No"
    texto = str(valor)
    try:
        if FECHA.fullmatch(texto):
            return date.fromisoformat(texto).strftime("%d/%m/%Y")
        if FECHA_Y_HORA.fullmatch(texto):
            momento = datetime.fromisoformat(texto)
            if timezone.is_aware(momento):
                momento = timezone.localtime(momento)
            return momento.strftime("%d/%m/%Y %H:%M:%S")
    except ValueError:
        # Parece una fecha pero no existe (por ejemplo, el 31/02): tal cual.
        return texto
    if DECIMAL.fullmatch(texto):
        signo = "-" if texto.startswith("-") else ""
        entero, _, decimales = texto.lstrip("-").partition(".")
        return f"{signo}{int(entero):,}".replace(",", ".") + f",{decimales}"
    return texto


def celda(valor):
    """
    Lo que muestra una celda: una lista de objetos, como una tabla con una
    columna por dato; una lista de valores sueltos, uno por renglón; una lista
    vacía o cualquier otro valor, como texto.
    """
    if isinstance(valor, dict):
        valor = [valor]
    if isinstance(valor, list) and valor:
        if all(isinstance(elemento, dict) for elemento in valor):
            claves = []
            for elemento in valor:
                claves.extend(clave for clave in elemento if clave not in claves)
            return {
                "encabezados": [nombre_del_dato(clave) for clave in claves],
                "filas": [
                    [con_formato(elemento.get(clave)) for clave in claves] for elemento in valor
                ],
            }
        return {"renglones": [con_formato(elemento) for elemento in valor]}
    if isinstance(valor, list):
        return {"texto": VACIO}
    return {"texto": con_formato(valor)}


def partes_del_log(log):
    """
    Lo que guardó el log, en el orden en que se muestra (primero lo de Después
    y luego lo que solo está en Antes), separado en sus objetos (con sus datos,
    como el producto o la fórmula) y sus datos sueltos (un valor solo, como los
    productos recalculados de la fórmula). Devuelve las dos instancias y los
    nombres de cada parte.
    """
    anterior = log.instancia_anterior or {}
    posterior = log.instancia_posterior or {}
    nombres = [*posterior, *(nombre for nombre in anterior if nombre not in posterior)]
    objetos, sueltos = [], []
    for nombre in nombres:
        valores = [v for v in (anterior.get(nombre), posterior.get(nombre)) if v is not None]
        (objetos if all(isinstance(v, dict) for v in valores) else sueltos).append(nombre)
    return anterior, posterior, objetos, sueltos


def instancias_del_log(log):
    """
    Las instancias del log, como las muestra su ventana: primero las de
    Después, en su orden, y después las que solo están en Antes. Cada una con
    su nombre y sus filas: primero los datos de Antes y después los que solo
    están en Después. Si la instancia está en los dos lados, se marca la fila
    cuyo valor cambió. Al final, si los hay, los datos sueltos, juntos en el
    bloque "Datos de la operación", con una fila por dato.
    """
    anterior, posterior, objetos, sueltos = partes_del_log(log)
    instancias = []
    for nombre in objetos:
        antes, despues = anterior.get(nombre), posterior.get(nombre)
        en_los_dos = antes is not None and despues is not None
        antes_, despues_ = antes or {}, despues or {}
        claves = [*antes_, *(clave for clave in despues_ if clave not in antes_)]
        filas = []
        for clave in claves:
            valor_antes = antes_.get(clave, SIN_VALOR)
            valor_despues = despues_.get(clave, SIN_VALOR)
            filas.append(
                {
                    "dato": nombre_del_dato(clave),
                    "antes": celda(None if valor_antes is SIN_VALOR else valor_antes),
                    "despues": celda(None if valor_despues is SIN_VALOR else valor_despues),
                    "cambiado": en_los_dos and valor_antes != valor_despues,
                }
            )
        instancias.append({"nombre": con_mayuscula(nombre), "filas": filas})
    if sueltos:
        filas = []
        for nombre in sueltos:
            valor_antes = anterior.get(nombre, SIN_VALOR)
            valor_despues = posterior.get(nombre, SIN_VALOR)
            en_los_dos = valor_antes is not SIN_VALOR and valor_despues is not SIN_VALOR
            filas.append(
                {
                    "dato": nombre_del_dato(nombre),
                    "antes": celda(None if valor_antes is SIN_VALOR else valor_antes),
                    "despues": celda(None if valor_despues is SIN_VALOR else valor_despues),
                    "cambiado": en_los_dos and valor_antes != valor_despues,
                }
            )
        instancias.append({"nombre": DATOS_DE_LA_OPERACION, "filas": filas})
    return instancias
