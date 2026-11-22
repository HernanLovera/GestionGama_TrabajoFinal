# Pruebas — Fase verde 1 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Módulo** | Informes estadísticos: paso 1, el modelo (D-1047 a D-1049, D-1051) |
| **Pruebas** | CP-1959 a CP-1965 (`apps/informes/tests/test_models.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_1.md](Pruebas_FRoja_Informes_1.md) |
| **Implementación** | [IMPL-185](../implementaciones/IMPL-185_modelo_de_informes.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (20/11/2026; los nombres de las relaciones, respuesta 704), y la migración `informes/0001_inicial`, aplicada con su permiso después del respaldo `gamagestion_antes_informes_20261120.dump`. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/inventario apps/descuentos apps/ventas` (2198 pasan, 1 omitida) y `pytest apps/clientes apps/comun apps/informes apps/pedidos apps/proveedores apps/roles apps/usuarios` (1619 pasan).

**3817 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 21 que no cargaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Después de la mutación

Con la respuesta 705 del autor se reacomodaron los datos de CP-1965 (cada protección se prueba sola). En el proyecto, `pytest apps/informes`: 21 pasan; los hooks pasan.
