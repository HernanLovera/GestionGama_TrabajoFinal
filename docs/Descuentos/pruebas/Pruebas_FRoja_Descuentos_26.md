# Pruebas — Fase roja 26 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: la carga de lotes por fecha, el hueco de la mutación 24 |
| **Pruebas** | `apps/descuentos/tests/test_models.py`, la prueba de CP-805 (ajustada) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (CP-805) |
| **Ejecución anterior** | [Pruebas_Mutacion_Descuentos_24.md](Pruebas_Mutacion_Descuentos_24.md) |
| **Cambios en el proyecto** | Solo el caso y su prueba, aprobados por el autor (07/11/2026). El código del sistema no cambia. |

---

## 1. Qué se ajustó

CP-805 verifica también lo que devuelve la carga: los lotes como quedaron en la base, con sus identificadores, cantidades y fechas, como dice D-411.

## 2. Ejecución

El sistema ya hace lo correcto, así que la prueba ajustada no puede fallar en el proyecto (pasan las 569 pruebas de descuentos). La fase roja se hizo en una copia, con el mutante que había sobrevivido aplicado:

| Mutante | Prueba que falla | Dónde falla |
|---|---|---|
| L12 devuelve solo los lotes recibidos | CP-805 | En la verificación nueva: lo devuelto no son los lotes guardados (los que no cambiaron vuelven sin identificador y con la cantidad recibida). |

La prueba falla en la verificación nueva, por el cambio que introduce el mutante. Black acepta la prueba ajustada sin cambios.
