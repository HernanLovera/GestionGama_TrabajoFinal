# Pruebas — Fase verde 2 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: paso 2, el cálculo de los datos del informe (D-1059 a D-1068) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1972 a CP-1983 (`apps/informes/tests/test_calculo.py`) |
| **Documentos de pruebas** | [PRUEBAS_informes_calculo.md](PRUEBAS_informes_calculo.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_2.md](Pruebas_FRoja_Informes_2.md) |
| **Implementación** | [IMPL-187](../implementaciones/IMPL-187_calculo_del_informe.md) |
| **Cambios en el proyecto** | La implementación (`apps/informes/servicios.py`, nuevo), aprobada por el autor con sus funciones internas (respuesta 747, 21/11/2026), y la corrección de CP-1977 en la prueba (paso 2: los valores esperados de la facturación y del resultado neto estaban invertidos; el documento ya decía +100,0 % y +125,0 %). Después, el cambio de la mutación (respuestas 748 y 749). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2091 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1752 pasan).

**3843 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 12 pruebas que no cargaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Después de la mutación

Sin la condición del estado en las reservas de cada mes (C06, respuesta 748 a): `pytest apps/informes`, **33 pasan.** Los hooks pasan.
