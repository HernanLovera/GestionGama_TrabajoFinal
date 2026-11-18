# Pruebas — Limpieza 1 — Inventario

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Gestión de inventario: limpieza de los casos de prueba (D-908, D-909) |
| **Documentos de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md), [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) |
| **Motivo** | Pedido del autor (respuestas 208 a 213 y 217, 16/11/2026). Se quitan los casos que otro caso ya cubre, los que se repiten o son muy similares (si al sacar uno y agregar un paso al que queda no se pierde nada) y los insignificantes. CP-01 a CP-05, CP-1314 y CP-1320 pasan de caja blanca a caja negra. |
| **Cambios en el proyecto** | Solo pruebas y documentos; el código del sistema no cambia (no hay IMPL). Antes de aplicarlo, el autor aprobó el diff de la copia. |

---

## 1. Casos que se quitan, con su prueba

| Caso | Por qué | Lo cubre ahora |
|---|---|---|
| CP-132, CP-133, CP-153, CP-182, CP-199, CP-234, CP-249, CP-270 | Los permisos de cada rol: ya los cubren los casos del modelo de usuarios | CP-1126, CP-1127 |
| CP-79 | Prueba un método interno; la operación real ya lo cubre | CP-63 |
| CP-318 | Ya cubierto | CP-809 |
| CP-329, CP-507 | Ya cubiertos por la tarea, que llama a la misma operación | CP-1318 |
| CP-341 | Repetido (los dos, sin descuento) | CP-104 |
| CP-552 | Insignificante: solo la posición del botón | — |
| CP-1328 | Decisión del autor (el botón &quot;Ver lotes&quot;) | — |

## 2. Casos que pasan a ser pasos de otro

| Caso que sale | Pasa a | Qué agrega al que queda |
|---|---|---|
| CP-118 | CP-09 | El redondeo justo en la mitad de un centavo |
| CP-117 | CP-12 | Un producto dado de baja conserva su precio |
| CP-342 | CP-104 | El mismo resultado con los descuentos dados de baja |
| CP-345, CP-346 | CP-344 | El mismo resultado con los descuentos activos y dados de baja |
| CP-176, CP-179 | CP-172 | Los desplegables de categoría, marca, modelo y tamaño y el contador que se reemplazan al filtrar |

## 3. Ejecución

En el proyecto, solo las pruebas que cambian (pedido del autor), no la suite completa:

| Prueba | Resultado |
|---|---|
| CP-09 `test_aplicar_redondea_a_dos_decimales` | PASÓ |
| CP-12 `test_modificar_recalcula_los_precios_de_todos_los_productos` | PASÓ |
| CP-104 `test_disminucion_de_stock_descuenta_de_los_lotes` (sin descuento y con los descuentos dados de baja) | PASÓ (2) |
| CP-344 `test_fraccionar_descuenta_y_propone` (ninguno, los dos, dados de baja) | PASÓ (3) |
| CP-508 `test_sus_lotes_no_se_descuentan_ni_se_devuelven` (sus datos ya no dependen de CP-507) | PASÓ |
| CP-172 `test_al_filtrar_se_actualizan_los_desplegables_y_el_contador` | PASÓ |
| `apps/usuarios/tests/test_servicios.py` (lo que queda del archivo) | 8 pasan |

Los hooks de pre-commit pasan sobre los seis archivos de pruebas.

## 4. Verificación por mutación de lo agregado

En una copia del proyecto, cada mutante se aplicó, se corrió la prueba y se restauró. **3 de 3 detectados.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| L01 | El recálculo de la fórmula incluye los productos dados de baja | CP-12 |
| L02 | La grilla de marca, modelo y tamaño llega sin `hx-swap-oob` | CP-172 |
| L03 | Los desplegables de categoría llegan sin `hx-swap-oob` | CP-172 |
