# Pruebas — Mutación 27 — Inventario

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de inventario: las modificaciones del producto bloquean el producto (D-530 a D-535) |
| **Código mutado** | `apps/inventario/models.py`, `apps/inventario/admin.py`, `apps/inventario/views/productos.py` y `apps/inventario/views/umbral.py` |
| **Pruebas** | `test_admin.py`, `test_models.py`, `test_vistas_modificar_producto.py`, `test_vistas_umbral.py` y `test_vistas_formula.py` de `apps/inventario/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_45.md](Pruebas_FVerde_Inventario_45.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **22** |
| Detectados | **17** |
| Sobreviven | **5** (4 huecos y 1 que no se puede probar de forma confiable) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| M01 modificar sin bloquear | Detectado | CP-1022 |
| M02 modificar sin releer | Detectado | CP-1020 |
| M03 modificar sin controlar la baja | Detectado | CP-1023 |
| U01 umbral sin bloquear | Sobrevive | — |
| U02 umbral sin releer | Detectado | CP-1024 |
| U03 umbral sin controlar la baja | Detectado | CP-1024 |
| F01 fraccionado sin bloquear | Sobrevive | — |
| F02 fraccionado sin releer | Detectado | CP-1025 |
| F03 fraccionado sin controlar la baja | Detectado | CP-1025 |
| R01 la fórmula sin bloquear | Detectado | CP-1026 |
| R02 la fórmula sin el orden de la clave | Sobrevive | — |
| R03 la fórmula con los dados de baja | Detectado | CP-117 |
| A01 se modifica un empaquetado dado de baja | Detectado | CP-1028 |
| A02 se modifica un fraccionado dado de baja | Detectado | CP-1028 |
| A03 el empaquetado se guarda sin las operaciones | Detectado | CP-1027 |
| A04 el admin no guarda el umbral | Detectado | CP-1027 |
| A05 el fraccionado se guarda sin la operación | Detectado | CP-1027 |
| A06 el alta del empaquetado con las operaciones | Sobrevive | — |
| A07 el alta del fraccionado con la operación | Sobrevive | — |
| V01 la modificación sin los errores generales | Detectado | CP-1029 |
| V02 el umbral sin los errores generales | Detectado | CP-1030 |
| V03 el error general en el nombre | Detectado | CP-1029 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| U01 y F01 | La modificación del umbral y la del fraccionado no bloquean el producto. | **Hueco.** Ningún caso verificaba que esperen a una venta en curso: sin el bloqueo, una venta que termina entre la relectura y el guardado se pierde. |
| A06 y A07 | El alta desde el admin (empaquetado y fraccionado) pasa por las operaciones de modificación. | **Hueco.** Ningún caso da de alta un producto desde el admin (D-533 dice que el alta no cambia). Con el mutante, el alta falla. |
| R02 | La fórmula bloquea los paquetes sin el orden de su clave. | **No se puede probar de forma confiable.** El orden evita que la fórmula y una venta se esperen una a la otra para siempre. Con pocos productos la base suele recorrerlos igual en ese orden, y provocar el cruce depende de tiempos que una prueba no controla. Decisión del autor (09/11/2026): queda como sobreviviente explicado; el orden se mantiene, como en la venta y el fraccionamiento. |

**Cierre aprobado por el autor (09/11/2026):** un paso nuevo en CP-1024 y otro en CP-1025 (esperan a la venta en curso), y CP-1031, nuevo (el alta desde el admin).

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_d530_*.txt`).
