# Pruebas — Fase verde 15 (TDD) — Proveedores

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores: el código del producto del proveedor y la comparación por nombre en los catálogos (D-952), y la ventana del catálogo con los dos códigos (D-953) |
| **Pruebas** | CP-1710 a CP-1721 y los casos existentes adaptados (ver la fase roja) |
| **Ejecución anterior** | [Pruebas_FRoja_Proveedores_21.md](Pruebas_FRoja_Proveedores_21.md) |
| **Implementación** | [IMPL-165](../implementaciones/IMPL-165_codigo_del_proveedor_en_el_catalogo.md) |
| **Cambios en el proyecto** | La implementación y la migración `proveedores/0006_codigo_del_proveedor`, aplicada en desarrollo con respaldo (`respaldos/gamagestion_antes_codigo_del_proveedor_20261118.dump`), aprobadas por el autor (respuestas 404 y 405, 18/11/2026). Después de la mutación, se quitó un `.strip()` repetido de la lectura (respuesta 406). |

---

## 1. Ejecución

En el proyecto, la suite completa: **3359 pasan, 0 fallan y 7 omitidas.** Pasan las 60 que fallaban en la fase roja. Los hooks de pre-commit pasan; no hay migraciones pendientes. La migración vació las tablas del módulo en la base de desarrollo (sin proveedores, catálogos ni consultas), como se decidió.

Después de quitar el `.strip()` repetido (respuesta 406): `pytest apps/proveedores`, **507 pasan.** Los hooks pasan.
