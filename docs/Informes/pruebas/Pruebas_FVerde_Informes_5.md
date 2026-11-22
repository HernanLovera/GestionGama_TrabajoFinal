# Pruebas — Fase verde 5 (TDD) — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Módulo** | Informes estadísticos: paso 5, el informe mensual automático (D-1100 a D-1105) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2011 a CP-2017 (`apps/informes/tests/test_automatico.py`) |
| **Documentos de pruebas** | [PRUEBAS_informes_automatico.md](PRUEBAS_informes_automatico.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Informes_5.md](Pruebas_FRoja_Informes_5.md) |
| **Implementación** | [IMPL-191](../implementaciones/IMPL-191_informe_automatico.md) |
| **Cambios en el proyecto** | La implementación (`apps/informes/tasks.py`, nuevo), aprobada por el autor con sus funciones internas (respuesta 808), y la entrada &quot;generar-informe-mensual&quot; de `CELERY_BEAT_SCHEDULE` en `config/settings/base.py`, agregada a mano por el autor (verificada igual a la de la copia). Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2092 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1785 pasan).

**3877 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 7 pruebas que no cargaban en la fase roja. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.
