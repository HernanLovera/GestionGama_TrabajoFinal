# Pruebas — Fase verde 3 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: paso 3, los gráficos del informe (D-1070 a D-1080) |
| **Pruebas** | Todas las del proyecto; detalle de CP-1984 a CP-1993 (`apps/informes/tests/test_graficos.py`) |
| **Documentos de pruebas** | [PRUEBAS_informes_graficos.md](PRUEBAS_informes_graficos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_3.md](Pruebas_FRoja_Informes_3.md) |
| **Implementación** | [IMPL-188](../implementaciones/IMPL-188_graficos_del_informe.md) |
| **Cambios en el proyecto** | La implementación (`apps/informes/graficos.py`, nuevo), aprobada por el autor después de ver el PDF de muestra (respuesta 762), con el `escape` del módulo `html` (respuesta 764: el de `xml.sax.saxutils` hacía fallar el hook bandit, B406). La corrección del ayudante `de_mayo_a_octubre` de la prueba (recibía los cambios con claves numéricas como `**{7: ...}`; ahora, un diccionario; respuesta 762), sin cambiar su nombre (respuesta 763). Después, los pasos de la mutación (respuestas 765 y 766). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2091 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1762 pasan).

**3853 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 10 pruebas que no cargaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Después de la mutación

Con los pasos 2 y 3 de CP-1990 (respuestas 765 y 766): `pytest apps/informes`, **43 pasan.** El hook black pasa.
