# Pruebas — Fase verde 1 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría: paso 1, el modelo (D-1128 a D-1135) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2042 a CP-2048 (`apps/auditoria/tests/test_models.py`) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_modelos.md](PRUEBAS_auditoria_modelos.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_1.md](Pruebas_FRoja_Auditoria_1.md) |
| **Implementación** | [IMPL-196](../implementaciones/IMPL-196_modelo_de_auditoria.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor con sus nombres nuevos (respuesta 892): `apps/auditoria/models.py` y la migración `auditoria/0001_inicial`, con la regla de la base. La migración se aplicó a la base de desarrollo con el permiso del autor (respuesta 893), después de respaldarla (`respaldos/gamagestion_antes_auditoria_20261122.dump`): quedaron las tres tablas vacías y sus tres reglas. En la prueba CP-2043 se corrigió un error de la prueba (pasaba el usuario dos veces a la ayuda que arma los datos), sin cambiar lo que verifica. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2106 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1821 pasan).

**3927 pasan, 0 fallan y 1 omitida (CP-281).** Pasan las 14 pruebas que no cargaban en la fase roja. Las pruebas que trabajan sin transacción (vacían las tablas con `TRUNCATE`, D-1131) siguen pasando con la regla de la base. Los hooks de pre-commit pasan; `makemigrations --check` no encuentra cambios.

## 2. Detalle

| Prueba | Resultado |
|---|---|
| CP-2042 a CP-2048 (14 pruebas) | pasan |

## 3. Después de la corrección de los nombres (respuesta 894)

Con los nombres que se muestran de los tipos y los módulos corregidos en el modelo y en la migración, y CP-2042 ampliado (aprobado, respuesta 895), se volvió a correr la suite completa en las mismas dos partes: **3927 pasan, 0 fallan y 1 omitida** (2106 y 1821). Los hooks pasan; `makemigrations --check` no encuentra cambios. La migración ya aplicada en la base de desarrollo no hace falta aplicarla de nuevo: las opciones no son parte de la base.
