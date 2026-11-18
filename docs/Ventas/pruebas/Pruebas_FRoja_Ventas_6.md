# Pruebas — Fase roja 6 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 27/10/2026 |
| **Módulo** | Gestión de ventas: paso 2, armar y registrar la venta |
| **Pruebas** | `apps/ventas/tests/test_registro.py` (CP-605 a CP-627) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-330 a D-338) |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_5.md](Pruebas_FRoja_Ventas_5.md) |
| **Cambios en el proyecto** | **Ninguno.** El esqueleto se armó en una copia. |

---

## 1. Método

En una copia del proyecto se agregaron a `Venta` las dos operaciones con su firma (D-331, D-332), `armar(cargas, fecha=None)` y `registrar(usuario, items, metodo_de_pago, comentario, fecha_hora=None)`, que solo lanzan `NotImplementedError`. Lo mismo con `repartir_en_descuentos` en descuentos (ver [Pruebas_FRoja_Descuentos_23.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_23.md)). Las dos fases rojas corrieron juntas.

**Ejecución** (en la copia): `pytest apps/ventas/tests/test_registro.py apps/descuentos/tests/test_servicios.py --create-db`.

## 2. Resultado

| Dato | Valor |
|---|---|
| Casos ejecutados | **50** (23 CP) |
| Fallaron | **50** |
| Pasaron | **0** |

| CP | Fallan | Pasan |
|---|---|---|
| CP-605 | 2 | 0 |
| CP-606 | 1 | 0 |
| CP-607 | 1 | 0 |
| CP-608 | 2 | 0 |
| CP-609 | 2 | 0 |
| CP-610 | 1 | 0 |
| CP-611 | 10 | 0 |
| CP-612 | 4 | 0 |
| CP-613 | 1 | 0 |
| CP-614 | 1 | 0 |
| CP-615 | 2 | 0 |
| CP-616 | 1 | 0 |
| CP-617 | 1 | 0 |
| CP-618 | 4 | 0 |
| CP-619 | 1 | 0 |
| CP-620 | 1 | 0 |
| CP-621 | 1 | 0 |
| CP-622 | 1 | 0 |
| CP-623 | 8 | 0 |
| CP-624 | 2 | 0 |
| CP-625 | 1 | 0 |
| CP-626 | 1 | 0 |
| CP-627 | 1 | 0 |

Todas fallan con `NotImplementedError`, al llamar a `armar` o a `registrar`. Ninguna pasa sin la implementación: cada una verifica algo que hace la operación (los items y los importes, un error en el dato que corresponde, lo que queda en la base o la espera de la segunda conexión). Ninguna falla por un error de las pruebas: las de los registros simultáneos (CP-626 y CP-627) llegan a ejecutar la operación en la conexión principal.
