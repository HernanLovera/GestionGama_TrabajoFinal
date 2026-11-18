# Pruebas — Fase roja 25 (TDD) — Descuentos

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de descuentos: la carga de lotes por fecha |
| **Pruebas** | `apps/descuentos/tests/test_models.py`: la clase nueva `TestCargaDeLotesPorFecha` (CP-805 a CP-809) y la clase `TestCargaDeLotes` (CP-312 a CP-321; la prueba de CP-314 se renombró como su título nuevo) |
| **Documento de pruebas** | [PRUEBAS_descuentos_modelos.md](PRUEBAS_descuentos_modelos.md) (D-410 a D-412, sección 27; CP-314) |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_23.md](Pruebas_FVerde_Descuentos_23.md) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |

---

## 1. Ejecución

En el proyecto, con las clases de la carga de lotes (`TestCargaDeLotes`, `TestCargaDeLotesPorFecha` y `TestCargaDeLotesConVentas`):

| Resultado | Ejecuciones |
|---|---|
| Fallan | 4 |
| Pasan | 24 |

## 2. Por qué fallan

| Pruebas que fallan | Ejecuciones | Por qué |
|---|---|---|
| La carga conserva los lotes que no cambian (CP-805) | 1 | La carga borra todos los lotes y los crea de nuevo: el lote que no cambió tiene otro identificador. |
| Dos lotes con la misma fecha en la carga (CP-806) | 2 | La carga no rechaza las fechas repetidas: guarda los dos lotes. |
| La base no admite dos lotes con la misma fecha (CP-807) | 1 | La base acepta el segundo lote con la misma fecha: todavía no tiene la restricción. |

Las cuatro fallan por lo que falta implementar.

**Lo que ya pasa, y por qué está bien:**
- **CP-808** (un lote vencido que no cambia rechaza la carga) y **CP-809** (una carga rechazada no aplica ningún cambio) verifican comportamientos que la carga ya tiene y que la nueva forma de guardar tiene que conservar: hoy valida todos los lotes de la lista y, si algo falla, no cambia nada. Son las pruebas que van a detectar si la implementación nueva los pierde, por ejemplo, si deja de validar un lote porque no cambió o si aplica una parte antes de rechazar.
- **CP-312 a CP-321 y CP-629 a CP-631** siguen pasando. CP-314 solo cambió su título y el nombre de su prueba.
