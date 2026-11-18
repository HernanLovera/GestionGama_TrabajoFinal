# Pruebas — Fase roja 23 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de descuentos: reparto de las unidades entre los descuentos |
| **Pruebas** | `apps/descuentos/tests/test_servicios.py` (CP-593 a CP-604) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (D-333) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_21.md](Pruebas_FVerde_Descuentos_21.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Motivo

El paso 2 del módulo de ventas necesita la función de descuentos que reparte las unidades de un producto entre sus descuentos (D-303, D-333). Sus pruebas están en el documento de descuentos.

## 2. Ejecución en el proyecto

`pytest apps/descuentos/tests/test_servicios.py --create-db`: el archivo no llega a ejecutarse (`ImportError: cannot import name 'repartir_en_descuentos'`), porque la función no existe todavía. Eso impide ejecutar también las pruebas anteriores del archivo.

## 3. Ejecución en una copia con un esqueleto

En una copia del proyecto se agregó `repartir_en_descuentos(producto, cantidad, fecha)`, que solo lanza `NotImplementedError`. Corrió junto con la fase roja 6 de ventas ([Pruebas_FRoja_Ventas_6.md](../../Ventas/pruebas/Pruebas_FRoja_Ventas_6.md)).

| Dato | Valor |
|---|---|
| Casos nuevos ejecutados | **19** (12 CP) |
| Fallaron | **19** |
| Pasaron | **0** |
| Casos anteriores del archivo | 28, todos pasan |

| CP | Fallan | Pasan |
|---|---|---|
| CP-593 | 1 | 0 |
| CP-594 | 4 | 0 |
| CP-595 | 1 | 0 |
| CP-596 | 1 | 0 |
| CP-597 | 2 | 0 |
| CP-598 | 3 | 0 |
| CP-599 | 1 | 0 |
| CP-600 | 1 | 0 |
| CP-601 | 1 | 0 |
| CP-602 | 1 | 0 |
| CP-603 | 2 | 0 |
| CP-604 | 1 | 0 |

Todas las nuevas fallan con `NotImplementedError`. Ninguna falla por un error de las pruebas.
