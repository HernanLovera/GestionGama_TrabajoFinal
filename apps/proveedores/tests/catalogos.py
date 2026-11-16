"""
Ayudas para armar archivos de catálogo en las pruebas — Gestión Gama.

Los archivos se arman en la prueba misma: el .xlsx con openpyxl y el
.csv como texto, con la codificación indicada.
"""

import io

from django.core.files.uploadedfile import SimpleUploadedFile
from openpyxl import Workbook

ENCABEZADOS = ("Código", "Nombre", "Precio")

# El catálogo de ejemplo de Distribuidora Pérez.
TRES_PRODUCTOS = [
    ("TOR001", "Caja de tornillos 6x40", 950),
    ("TOR002", "Caja de tornillos 8x60", 1200.5),
    ("CEM001", "Bolsa de cemento 25 kg", 8200),
]


def xlsx(filas, encabezados=ENCABEZADOS, nombre="lista_perez.xlsx"):
    """Un .xlsx con los títulos en la fila 1 y los productos desde la fila 2."""
    libro = Workbook()
    hoja = libro.active
    if encabezados is not None:
        hoja.append(list(encabezados))
    for fila in filas:
        hoja.append(list(fila))
    contenido = io.BytesIO()
    libro.save(contenido)
    return SimpleUploadedFile(nombre, contenido.getvalue())


def csv(texto, nombre="lista_perez.csv", codificacion="utf-8"):
    """Un .csv con ese texto, en esa codificación."""
    return SimpleUploadedFile(nombre, texto.encode(codificacion))


def archivo(contenido, nombre):
    """Un archivo cualquiera, con ese contenido en bytes."""
    return SimpleUploadedFile(nombre, contenido)
