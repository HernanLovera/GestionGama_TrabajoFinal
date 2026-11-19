"""
Lectura del catálogo de precios de un proveedor — Gestión Gama.

Interpreta el archivo que manda el proveedor (.xlsx o .csv): encuentra las
columnas del código, del nombre y del precio por su título, en la fila 1 (o
usa las que eligió el usuario), y lee cada producto desde la fila 2,
controlando cada dato. Si el archivo no se puede usar, lo rechaza con los
problemas encontrados, para informarlos. También arma la muestra del archivo
que ve el usuario para elegir las columnas.

Solo lee: no guarda nada. Lo usan el alta y la modificación de un proveedor y,
más adelante, los catálogos que llegan por correo.
"""

import csv
import io
import os
import unicodedata
from decimal import Decimal, InvalidOperation

from django.core.exceptions import ValidationError
from openpyxl import load_workbook

# Cuántos problemas se muestran, después del total.
PROBLEMAS_A_MOSTRAR = 10

# Los títulos que acepta cada columna, sin mayúsculas ni tildes.
TITULOS = {
    "codigo": ("codigo", "codigo del producto"),
    "nombre": ("nombre", "nombre del producto"),
    "precio": ("precio", "precio unitario"),
}
FALTA_COLUMNA = {
    "codigo": "Falta la columna del código.",
    "nombre": "Falta la columna del nombre.",
    "precio": "Falta la columna del precio.",
}


def sin_tildes(texto):
    """El texto en minúsculas, sin tildes y con los espacios unificados."""
    descompuesto = unicodedata.normalize("NFKD", str(texto))
    sin_marcas = "".join(letra for letra in descompuesto if not unicodedata.combining(letra))
    return " ".join(sin_marcas.lower().split())


def filas_del_xlsx(contenido):
    """Las filas de la primera hoja del libro, como listas de valores."""
    try:
        libro = load_workbook(io.BytesIO(contenido), read_only=True, data_only=True)
        filas = [list(fila) for fila in libro.active.iter_rows(values_only=True)]
        libro.close()
    except Exception as error:
        raise ValidationError("No se pudo leer el archivo.") from error
    return filas


def filas_del_csv(contenido):
    """
    Las filas del texto, separado por punto y coma (como lo guarda Excel en
    español) o por coma. Se acepta UTF-8, con o sin la marca de Excel, y
    Windows-1252.
    """
    for codificacion in ("utf-8-sig", "cp1252"):
        try:
            texto = contenido.decode(codificacion)
            break
        except UnicodeDecodeError:
            continue
    else:
        raise ValidationError("No se pudo leer el archivo.")
    primera = texto.split("\n", 1)[0]
    separador = ";" if ";" in primera else ","
    return [fila for fila in csv.reader(io.StringIO(texto), delimiter=separador)]


def vacio(valor):
    return valor is None or (isinstance(valor, str) and not valor.strip())


def a_texto(valor):
    """Un dato de la planilla como texto (un número entero, sin el .0 de Excel)."""
    if isinstance(valor, float) and valor.is_integer():
        valor = int(valor)
    return str(valor).strip()


def a_precio(valor):
    """
    El precio de una celda: un número de Excel, o un texto como 1234,56,
    1.234,56 o 1234.56. Devuelve None si no es un número.
    """
    if isinstance(valor, bool):
        return None
    if isinstance(valor, (int, float, Decimal)):
        return Decimal(str(valor))
    texto = str(valor).strip().replace(" ", "")
    if "," in texto and "." in texto:
        texto = texto.replace(".", "").replace(",", ".")
    elif "," in texto:
        texto = texto.replace(",", ".")
    try:
        precio = Decimal(texto)
    except InvalidOperation:
        return None
    return precio if precio.is_finite() else None


def problemas_de_la_fila(numero, codigo, nombre, precio_crudo):
    """Los problemas de una fila, y el precio si es válido."""
    problemas = []
    if not codigo:
        problemas.append(f"Fila {numero}: falta el código.")
    elif len(codigo) > 50:
        # El código del proveedor: cualquier carácter, tal como lo usa él.
        problemas.append(f"Fila {numero}: el código no puede superar los 50 caracteres.")
    if not nombre:
        # Sin nombre la fila no sirve: con el nombre se vincula al inventario.
        problemas.append(f"Fila {numero}: falta el nombre.")
    elif len(nombre) > 300:
        problemas.append(f"Fila {numero}: el nombre no puede superar los 300 caracteres.")
    precio = None
    if vacio(precio_crudo):
        problemas.append(f"Fila {numero}: falta el precio.")
    else:
        precio = a_precio(precio_crudo)
        if precio is None:
            problemas.append(f"Fila {numero}: el precio no es un número.")
        elif precio < 0:
            problemas.append(f"Fila {numero}: el precio no puede ser negativo.")
        elif precio.normalize().as_tuple().exponent < -2:
            problemas.append(f"Fila {numero}: el precio tiene más de dos decimales.")
        elif precio > Decimal("99999999.99"):
            problemas.append(f"Fila {numero}: el precio no puede superar 99.999.999,99.")
    return problemas, precio


def rechazar(problemas, code=None):
    """
    Rechaza el catálogo con el total de problemas y los primeros diez. El
    código distingue el rechazo por las columnas que faltan, que en la carga
    manual se resuelve eligiéndolas.
    """
    total = len(problemas)
    if total == 1:
        encabezado = "El catálogo tiene 1 problema:"
    elif total <= PROBLEMAS_A_MOSTRAR:
        encabezado = f"El catálogo tiene {total} problemas:"
    else:
        encabezado = (
            f"El catálogo tiene {total} problemas "
            f"(se muestran los primeros {PROBLEMAS_A_MOSTRAR}):"
        )
    raise ValidationError(
        [
            ValidationError(mensaje, code=code)
            for mensaje in [encabezado] + problemas[:PROBLEMAS_A_MOSTRAR]
        ]
    )


def filas_del_archivo(archivo):
    """
    Las filas del archivo del catálogo, como listas de valores. Lo rechaza si
    no es .xlsx o .csv, si supera los 5 MB o si no se puede leer.
    """
    extension = os.path.splitext(archivo.name or "")[1].lower()
    if extension not in (".xlsx", ".csv"):
        raise ValidationError("El archivo debe ser .xlsx o .csv.")
    archivo.seek(0)
    contenido = archivo.read()
    if len(contenido) > 5 * 1024 * 1024:
        raise ValidationError("El archivo supera los 5 MB.")
    return filas_del_xlsx(contenido) if extension == ".xlsx" else filas_del_csv(contenido)


def columnas_por_titulo(filas):
    """
    Las columnas del código, del nombre y del precio que se reconocen por su
    título en la fila 1, numeradas desde 1 ({"nombre": 2, "precio": 5}); las
    que no se reconocen no están.
    """
    titulos = [
        sin_tildes(valor) if not vacio(valor) else "" for valor in (filas[0] if filas else [])
    ]
    encontradas = {}
    for dato, aceptados in TITULOS.items():
        numero = next((i for i, titulo in enumerate(titulos, 1) if titulo in aceptados), None)
        if numero is not None:
            encontradas[dato] = numero
    return encontradas


def muestra_del_catalogo(archivo):
    """
    Lo que ve el usuario para elegir las columnas: los títulos de la fila 1
    (vacío si una columna no tiene; hay tantas columnas como celdas tenga la
    fila más larga), las primeras 3 filas con datos desde la fila 2, como
    textos tal como vienen (vacío si la celda lo está), y las columnas que sí
    se reconocen por su título.

    Rechaza el archivo que no se arregla eligiendo columnas: el que no tiene
    ningún dato y el de menos de tres columnas.
    """
    filas = filas_del_archivo(archivo)
    if not any(not vacio(valor) for fila in filas for valor in fila):
        rechazar(["El catálogo no tiene productos."])
    ancho = max(len(fila) for fila in filas)
    if ancho < 3:
        rechazar(["El catálogo debe tener al menos tres columnas: código, nombre y precio."])

    def como_textos(fila):
        celdas = list(fila) + [None] * (ancho - len(fila))
        return ["" if vacio(valor) else a_texto(valor) for valor in celdas]

    con_datos = [fila for fila in filas[1:] if not all(vacio(valor) for valor in fila)]
    return (
        como_textos(filas[0]),
        [como_textos(fila) for fila in con_datos[:3]],
        columnas_por_titulo(filas),
    )


def leer_catalogo(archivo, columnas=None):
    """
    Lee el catálogo del archivo (.xlsx o .csv, hasta 5 MB) y devuelve sus
    productos, cada uno como (código, nombre, precio), en el orden del archivo,
    también los repetidos (se resuelven al cargarlo). El código es el del
    proveedor: sin los espacios de los extremos, tal como viene; el precio, con
    dos decimales.

    Las columnas, si se indican, son las que eligió el usuario, numeradas desde
    1 ({"codigo": 3, "nombre": 2, "precio": 5}): cada dato se lee de la suya,
    sin mirar los títulos. Si no, se buscan por su título; si falta alguna, el
    rechazo lleva el código "faltan_columnas". La fila 1 es siempre la de los
    títulos.

    Si el archivo no se puede usar, lo rechaza (ValidationError) con los
    mensajes: uno solo si no es .xlsx o .csv, supera los 5 MB o no se puede
    leer; si no, el total de problemas y los primeros diez, con su fila.
    """
    filas = filas_del_archivo(archivo)

    if columnas is None:
        columnas = columnas_por_titulo(filas)
        faltan = [FALTA_COLUMNA[dato] for dato in TITULOS if dato not in columnas]
        if faltan:
            rechazar(faltan, code="faltan_columnas")

    def celda(fila, dato):
        columna = columnas[dato] - 1
        return fila[columna] if columna < len(fila) else None

    productos = []
    problemas = []
    for numero, fila in enumerate(filas[1:], start=2):
        if all(vacio(valor) for valor in fila):
            continue
        codigo = "" if vacio(celda(fila, "codigo")) else a_texto(celda(fila, "codigo"))
        nombre = "" if vacio(celda(fila, "nombre")) else a_texto(celda(fila, "nombre"))
        de_la_fila, precio = problemas_de_la_fila(numero, codigo, nombre, celda(fila, "precio"))
        problemas.extend(de_la_fila)
        if not de_la_fila:
            productos.append((codigo, nombre, precio.quantize(Decimal("0.01"))))

    if problemas:
        rechazar(problemas)
    if not productos:
        rechazar(["El catálogo no tiene productos."])
    return productos
