# Pruebas — Mutación 14 — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Alcance** | El código del producto del proveedor y la comparación por nombre (D-952) y la ventana del catálogo (D-953): la lectura, las filas repetidas, la comparación por el código del proveedor, la vinculación con el inventario, los cambios, el aviso al gerente, la ventana y la migración |
| **Pruebas** | Para cada mutante, solo los casos que verifican esa regla (CP-1710 a CP-1721) |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_13.md](Pruebas_Mutacion_Proveedores_13.md) |
| **Implementación** | [IMPL-165](../implementaciones/IMPL-165_codigo_del_proveedor_en_el_catalogo.md) |
| **Método** | 23 mutantes, en una copia del proyecto igual a él: cada uno cambia una regla, se corren sus casos y se restaura. Los de las reglas de la base se aplican sobre la migración, que es la que arma la base de las pruebas. |

---

## 1. Resultado

**22 de 23 detectados. L01 era equivalente y su código se quitó (respuesta 406).**

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| L01 | la lectura no quita los espacios de los extremos del código | `catalogo.py` | Equivalente: `a_texto` ya los quita; el `.strip()` repetido se quitó del código |
| L02 | el código puede tener 51 caracteres | `catalogo.py` | Detectado (CP-1711) |
| L03 | la lectura pasa el código a mayúsculas | `catalogo.py` | Detectado (CP-1711) |
| R01 | las filas idénticas no se juntan | `models.py` | Detectado (CP-1714) |
| R02 | el código repetido con otros datos se carga | `models.py` | Detectado (CP-1714) |
| R03 | las filas guardadas que no vienen no cuentan para los nombres | `models.py` | Detectado (CP-1715) |
| V01 | una fila vinculada vuelve a buscar su producto | `models.py` | Detectado (CP-1715) |
| V02 | los nombres se comparan tal como vienen | `models.py` | Detectado (CP-1712) |
| V03 | el nombre repetido en el catálogo no impide vincular | `models.py` | Detectado (CP-1714) |
| V04 | cuenta un producto dado de baja | `models.py` | Detectado (CP-1712) |
| V05 | con más de un producto con ese nombre, toma el primero | `models.py` | Detectado (CP-1712) |
| V06 | toma un producto ya vinculado a otra fila | `models.py` | Detectado (CP-1721) |
| C01 | una fila que se vincula no cuenta como cambio | `models.py` | Detectado (CP-1716) |
| C02 | se guarda sin el código del sistema | `models.py` | Detectado (CP-1713) |
| A01 | sin cambios no se avisa al gerente | `models.py` | Detectado (CP-1716) |
| A02 | el aviso sin quien subió el archivo | `models.py` | Detectado (CP-1717) |
| A03 | la notificación para todos, no solo para el gerente | `tasks.py` | Detectado (CP-1712) |
| A04 | sin el correo al gerente | `tasks.py` | Detectado (CP-1712) |
| P01 | la ventana ordenada por el código del proveedor | `views/proveedores.py` | Detectado (CP-1720) |
| P02 | la ventana sin el código del sistema | `_modal_catalogo.html` | Detectado (CP-1720) |
| G01 | la migración no vacía las tablas | `0006_codigo_del_proveedor.py` | Detectado (CP-1719) |
| G02 | la base no deja dos filas sin código del sistema | `0006_codigo_del_proveedor.py` | Detectado (CP-1710) |
| G03 | la base deja repetir el código del proveedor | `0006_codigo_del_proveedor.py` | Detectado (CP-1710) |
