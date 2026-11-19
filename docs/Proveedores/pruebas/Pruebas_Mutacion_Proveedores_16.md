# Pruebas — Mutación 16 — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Alcance** | Elegir las columnas del catálogo en la carga manual y las observaciones en la confirmación (D-963 a D-967): la lectura con las columnas elegidas, la muestra, la ventana, su Aceptar y su Cancelar, el registro con las columnas y las observaciones |
| **Pruebas** | Para cada mutante: `test_catalogo.py` (sección 19) y `test_vistas_catalogo.py` entero (con CP-1754 a CP-1768 y los casos anteriores del catálogo en el alta y la modificación) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_15.md](Pruebas_Mutacion_Proveedores_15.md) |
| **Implementación** | [IMPL-167](../implementaciones/IMPL-167_columnas_del_catalogo.md) |
| **Método** | 23 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. En la tabla, los casos nuevos que lo detectan (los anteriores también, cuando lo detectan solo ellos). |

---

## 1. Resultado

**23 de 23 detectados.** No sobrevive ninguno.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| L01 | las columnas elegidas se toman desde 0 | `catalogo.py` | Detectado (CP-1751, CP-1752, CP-1756, CP-1757, CP-1760, CP-1761, CP-1762, CP-1763, CP-1765, CP-1766, CP-1767, CP-1768) |
| L02 | el rechazo por columnas que faltan no se distingue | `catalogo.py` | Detectado (CP-1754, CP-1755, CP-1756, CP-1757, CP-1758, CP-1759, CP-1760, CP-1761, CP-1762, CP-1763, CP-1764, CP-1765, CP-1768) |
| L03 | un archivo vacío no se rechaza en la muestra | `catalogo.py` | Detectado (CP-1757) |
| L04 | un archivo de dos columnas no se rechaza | `catalogo.py` | Detectado (CP-1757) |
| L05 | la muestra trae cuatro filas | `catalogo.py` | Detectado (CP-1753, CP-1755) |
| L06 | las columnas encontradas se numeran desde 0 | `catalogo.py` | Detectado (CP-1753, CP-1754, CP-1756, CP-1757, CP-1761, CP-1762, CP-1763, CP-1765, CP-1766, CP-1767) |
| F01 | una columna que falta rechaza el archivo en la carga manual | `forms.py` | Detectado (CP-1754, CP-1755, CP-1756, CP-1757, CP-1758, CP-1759, CP-1760, CP-1761, CP-1762, CP-1763, CP-1764, CP-1765, CP-1768) |
| F02 | la referencia no lleva las columnas al registro | `forms.py` | Detectado (CP-1760, CP-1761, CP-1768) |
| F03 | la confirmación lee el temporal sin las columnas | `forms.py` | Detectado (CP-1760, CP-1761, CP-1768) |
| F04 | acepta un número de columna fuera del archivo | `forms.py` | Detectado (CP-1759) |
| F05 | acepta dos datos en la misma columna | `forms.py` | Detectado (CP-1758) |
| V01 | la confirmación no muestra las observaciones | `views/proveedores.py` | Detectado (CP-1765, CP-1767, CP-1768) |
| V02 | la ventana no se abre en el alta | `views/proveedores.py` | Detectado (CP-1754, CP-1755, CP-1758, CP-1759, CP-1760, CP-1762, CP-1764, CP-1765, CP-1768) |
| V03 | las columnas encontradas no vienen elegidas | `views/proveedores.py` | Detectado (CP-1754) |
| V04 | una columna sin título no dice Columna N | `views/proveedores.py` | Detectado (CP-1754, CP-1756) |
| V05 | las celdas vacías sin la raya | `views/proveedores.py` | Detectado (CP-1754) |
| V06 | un rechazo después de elegir no borra el temporal | `views/proveedores.py` | Detectado (CP-1762) |
| V07 | un rechazo en la modificación no se avisa al gerente | `views/proveedores.py` | Detectado (CP-1762) |
| V08 | el registro del alta sin las columnas | `views/proveedores.py` | Detectado (CP-1760, CP-1768) |
| V09 | la referencia de la confirmación sin las columnas | `views/proveedores.py` | Detectado (CP-1760, CP-1761, CP-1768) |
| M01 | la carga del catálogo no usa las columnas | `models.py` | Detectado (CP-1760, CP-1761, CP-1768) |
| T01 | el desplegable sin la opción vacía elegida | `_modal_columnas_catalogo.html` | Detectado (CP-1754, CP-1756) |
| T02 | la ventana no lleva los datos ocultos | `_modal_columnas_catalogo.html` | Detectado (CP-1754, CP-1758, CP-1759, CP-1760, CP-1761, CP-1762, CP-1763, CP-1764, CP-1765, CP-1768) |
