# Pruebas — Mutación 8 — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | El paso 6: ver y descargar el catálogo (D-860 a D-868): las dos vistas, la ventana y el botón de la tabla |
| **Pruebas** | `apps/proveedores/tests/test_vistas_ver_catalogo.py` (CP-1537 a CP-1547) |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_9.md](Pruebas_FVerde_Proveedores_9.md) |
| **Método** | 23 mutantes, en una copia del proyecto. Cada uno se aplica, se corren las pruebas y se restaura. Después de la primera corrida se ajustaron tres casos (D-868, aprobados por el autor) y se volvieron a correr los sobrevivientes. |

---

## 1. Resultado

**Primera corrida: 20 de 23 detectados.** Sobrevivieron 3: K04, K09, K12.

**Con los ajustes de D-868: 23 de 23 detectados.** Los 11 casos del paso (CP-1537 a CP-1547) tienen al menos un mutante propio que los hace fallar.

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| K01 | Ver sin controlar el permiso | `proveedores.py` | CP-1546 |
| K02 | Ver sin controlar que exista el proveedor | `proveedores.py` | CP-1545 |
| K03 | Ver un archivo que no es el más reciente | `proveedores.py` | CP-1539 |
| K04 | La lista no se ordena por código | `proveedores.py` | CP-1539 (con los ajustes de D-868) |
| K05 | Ver sin el dado de baja | `proveedores.py` | CP-1541 |
| K06 | Ver sin pedir la sesión | `proveedores.py` | CP-1546 |
| K07 | Descargar sin controlar el permiso | `proveedores.py` | CP-1546 |
| K08 | Descargar un archivo que no es el más reciente | `proveedores.py` | CP-1543 |
| K09 | Descargar el archivo de cualquier proveedor | `proveedores.py` | CP-1544 (con los ajustes de D-868) |
| K10 | Descargar sin controlar que el archivo esté en el disco | `proveedores.py` | CP-1544 |
| K11 | El archivo se muestra en lugar de descargarse | `proveedores.py` | CP-1541, CP-1543 |
| K12 | Descargar con el nombre guardado | `proveedores.py` | CP-1543 (con los ajustes de D-868) |
| K13 | Descargar sin pedir la sesión | `proveedores.py` | CP-1546 |
| K14 | Sin el guion de un producto sin nombre | `_modal_catalogo.html` | CP-1538 |
| K15 | La cantidad siempre en plural | `_modal_catalogo.html` | CP-1538 |
| K16 | El precio sin separador de miles | `_modal_catalogo.html` | CP-1537 |
| K17 | La hora en otro formato | `_modal_catalogo.html` | CP-1537 |
| K18 | Otro aviso sin catálogo | `_modal_catalogo.html` | CP-1540 |
| K19 | Sin el botón Descargar | `_modal_catalogo.html` | CP-1537 |
| K20 | Sin el nombre del proveedor | `_modal_catalogo.html` | CP-1537, CP-1540 |
| K21 | El botón de la tabla cambia la dirección | `_tabla_proveedores.html` | CP-1547 |
| K22 | El botón de la tabla no abre la ventana | `_tabla_proveedores.html` | CP-1547 |
| K23 | La lista vacía aunque haya catálogo | `proveedores.py` | CP-1537, CP-1538, CP-1539, CP-1541, CP-1542 |

## 2. Observaciones

- **K04** (la lista por el orden en que se guardó): los productos de prueba se guardaban ya ordenados por código. CP-1539 carga un producto nuevo con un código anterior a uno que ya estaba.
- **K09** (se descarga el archivo de cualquier proveedor): en CP-1544 paso 2 no había otro proveedor con archivo. Ahora Pérez tiene el suyo, y la descarga de López no lo entrega.
- **K12** (la descarga con el nombre guardado): el nombre guardado y el original coincidían. CP-1543 paso 3 carga otro archivo con el mismo nombre, que se guarda con otro.
- El código no cambió: solo se ajustaron las pruebas.
