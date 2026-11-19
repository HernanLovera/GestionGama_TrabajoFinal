# Pruebas — Mutación 17 — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Alcance** | La edición manual del catálogo, el nombre obligatorio y la carga que actualiza solo el precio (D-968 a D-974): la lectura, la regla de la base y la migración, la carga, `revisar_cambios`, `modificar_filas`, el formulario y las vistas |
| **Pruebas** | Para cada mutante: `test_catalogo.py`, la clase del catálogo de `test_tablas.py` y `test_vistas_ver_catalogo.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Proveedores_16.md](Pruebas_Mutacion_Proveedores_16.md) |
| **Implementación** | [IMPL-168](../implementaciones/IMPL-168_edicion_manual_del_catalogo.md) |
| **Método** | 25 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. La regla de la base se cambia en la migración, que es la que arma la base de las pruebas. El script del modo edición no se muta: las pruebas no ejecutan JavaScript. |

---

## 1. Resultado

**25 de 25 detectados**, después de agregar un caso. En la primera corrida sobrevivió F01 (el control de las filas repetidas en el envío): ningún caso mandaba la misma fila dos veces. El autor aprobó agregarlo como paso 3 de CP-1790, datos alterados (respuesta 474); con ese paso, F01 se detecta.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| N01 | la lectura acepta una fila sin nombre | `catalogo.py` | Detectado (CP-1485, CP-1769) |
| N02 | la base acepta un nombre vacío | `0007_nombre_obligatorio_del_catalogo.py` | Detectado (CP-1432, CP-1770, CP-1771) |
| N03 | la migración no pone Sin nombre | `0007_nombre_obligatorio_del_catalogo.py` | Detectado (CP-1771) |
| C01 | la carga vuelve a actualizar el nombre | `models.py` | Detectado (CP-1495, CP-1518, CP-1713, CP-1772, CP-1773, CP-1781) |
| R01 | no controla el proveedor dado de baja | `models.py` | Detectado (CP-1779) |
| R02 | acepta una fila que no es del catálogo | `models.py` | Detectado (CP-1777, CP-1790) |
| R03 | no compara lo mostrado con lo actual | `models.py` | Detectado (CP-1777, CP-1780, CP-1789) |
| R04 | no pasa el código a mayúsculas | `models.py` | Detectado (CP-1775) |
| R05 | sin cambios no se informa | `models.py` | Detectado (CP-1778, CP-1786) |
| R06 | acepta un producto dado de baja | `models.py` | Detectado (CP-1776) |
| R07 | acepta un código repetido en otra fila | `models.py` | Detectado (CP-1776) |
| R08 | acepta un nombre vacío a mano | `models.py` | Detectado (CP-1776, CP-1788) |
| R09 | acepta un nombre de 301 a mano | `models.py` | Detectado (CP-1776) |
| R10 | acepta un precio negativo a mano | `models.py` | Detectado (CP-1776) |
| R11 | acepta tres decimales a mano | `models.py` | Detectado (CP-1776) |
| R12 | acepta un precio mayor al máximo a mano | `models.py` | Detectado (CP-1776) |
| M01 | no bloquea el catálogo | `models.py` | Detectado (CP-1780) |
| M02 | no vacía los códigos antes de intercambiarlos | `models.py` | Detectado (CP-1775) |
| F01 | acepta filas repetidas en el envío | `forms.py` | Detectado (CP-1790) (con el paso agregado a CP-1790, respuesta 474) |
| F02 | acepta listas desparejas | `forms.py` | Detectado (CP-1790) |
| V01 | el botón también con el proveedor dado de baja | `views/proveedores.py` | Detectado (CP-1782) |
| V02 | el catálogo que cambió vuelve con lo escrito | `views/proveedores.py` | Detectado (CP-1789) |
| V03 | la confirmación sin la línea del código | `views/proveedores.py` | Detectado (CP-1785, CP-1793) |
| V04 | la confirmación sin la línea del nombre | `views/proveedores.py` | Detectado (CP-1785) |
| V05 | la confirmación sin la línea del precio | `views/proveedores.py` | Detectado (CP-1785) |
