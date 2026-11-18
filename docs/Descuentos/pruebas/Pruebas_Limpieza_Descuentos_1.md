# Pruebas — Limpieza 1 — Descuentos

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Gestión de descuentos: limpieza de los casos de prueba (D-912, D-913) |
| **Documentos de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md), [PRUEBAS_descuentos_pantallas.md](PRUEBAS_descuentos_pantallas.md) |
| **Motivo** | Pedido del autor (respuestas 225 a 227, 16/11/2026), con los criterios de inventario: se quitan los casos que otro ya cubre, los repetidos o muy similares (si al sacar uno y agregar un paso al que queda no se pierde nada) y los insignificantes. |
| **Cambios en el proyecto** | Solo pruebas y documentos; el código del sistema no cambia (no hay IMPL). Antes de aplicarlo, el autor aprobó el diff de la copia. |

---

## 1. Casos que se quitan, con su prueba

| Caso | Por qué | Lo cubre ahora |
|---|---|---|
| CP-367 | Solo estético: que la pantalla no tenga un botón &quot;Buscar&quot; | — |
| CP-420 | No es significativo: el tachado de un producto dado de baja en la consulta | — |

## 2. Casos que pasan a ser pasos de otro

| Caso que sale | Pasa a | Qué agrega al que queda |
|---|---|---|
| CP-337 | CP-336 | El precio con descuento que cae justo en medio centavo (sube) |
| CP-361 | CP-360 | El total en singular, con un solo resultado |
| CP-510 | CP-1324 | El descuento nuevo de un producto que ya tuvo uno, ahora dado de baja |

Los pares &quot;datos inválidos / valores límite válidos&quot; de la misma regla quedan separados (respuesta 227).

## 3. Ejecución

En el proyecto, solo las pruebas que cambian:

| Prueba | Resultado |
|---|---|
| CP-336 `test_precio_con_descuento` (5 productos, con el de 2240,09 al 50 %) | PASÓ (5) |
| CP-1324 `test_crear_un_descuento_para_un_producto_con_lotes` y `test_un_producto_que_ya_tuvo_un_descuento_dado_de_baja` (paso 4) | PASÓ (2) |
| CP-360 `test_paginacion_y_total` (con el total en singular) | PASÓ |
| CP-418 `test_ver_cuenta_todos_los_productos` (usa el fixture que usaba CP-420) | PASÓ |

**9 pasan, 0 fallan.** Los hooks de pre-commit pasan sobre los tres archivos de pruebas.
