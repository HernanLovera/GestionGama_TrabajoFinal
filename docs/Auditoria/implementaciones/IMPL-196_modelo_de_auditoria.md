# IMPL-196: el modelo del módulo de auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Auditoría (modelo) |
| **Tipo de cambio** | Paso 1 del plan del módulo: decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/11/2026): el plan (878); las respuestas 880 a 889; el documento (890); las pruebas y sus nombres (891); la implementación (892); el permiso para aplicar la migración (893); la corrección de los nombres que se muestran (894, 895). La aplicación y su lugar en `INSTALLED_APPS` los agregó Claude a pedido del autor (880). |
| **Decisiones** | D-1128 a D-1135 ([PRUEBAS_auditoria_modelos.md](../pruebas/PRUEBAS_auditoria_modelos.md)) |
| **Pruebas** | CP-2042 a CP-2048 (`apps/auditoria/tests/test_models.py`) |

---

## 1. Qué se resolvió

- **La aplicación `auditoria`**, con tres modelos:
  - `LogAuditoria`, el log de una operación;
  - `ReporteAuditoria`, el reporte de un rango de días;
  - `LogReporte`, los logs que incluye cada reporte.
- **El log** tiene:
  - el número (el id);
  - la fecha y hora;
  - el tipo, uno de cinco: Alta, Baja, Modificación, Inicio de sesión o Cierre de sesión (las consultas no se registran);
  - la operación concreta, una de la sección 6 del documento;
  - el módulo afectado;
  - el usuario, una referencia sin restricción en la base, y su nombre del momento, o &quot;Sistema&quot;;
  - las instancias anterior y posterior, en JSON.

  Los tipos y los módulos se muestran con su nombre completo, con tildes.
- **El reporte** tiene el código &quot;RPA-00000001&quot;, la fecha y hora, el gerente que lo generó, el rango de días y el archivo `reportes/…`.
- **Nada se modifica ni se borra**, en dos niveles:
  - el modelo lo rechaza, también en lote, con el error &quot;Los registros de auditoría no se modifican ni se borran.&quot;;
  - la base lo rechaza con una regla de PostgreSQL (`UPDATE` y `DELETE`) sobre las tres tablas. `TRUNCATE` queda permitido porque lo usan las pruebas (respuesta 889).
- **Borrar un usuario** (solo lo hacen los scripts de desarrollo) no está impedido por sus logs ni los cambia.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/` | Nueva aplicación: `__init__.py`, `apps.py` (`AuditoriaConfig`), `models.py` (`INMUTABLE`, `RegistrosQuerySet`, `RegistroDeAuditoria`, `LogAuditoria`, `ReporteAuditoria`, `LogReporte`) y `migrations/0001_inicial.py` (las tablas, sus restricciones y la regla de la base: la función `auditoria_rechazar_cambios` y una regla `..._inmutable` por tabla). |
| `config/settings/base.py` | `apps.auditoria` en `INSTALLED_APPS`. |
| Pruebas | Nuevos: `apps/auditoria/tests/conftest.py` y `test_models.py`. |
| Documentos | Nuevo: [PRUEBAS_auditoria_modelos.md](../pruebas/PRUEBAS_auditoria_modelos.md), con D-1128 a D-1135, CP-2042 a CP-2048 y la lista de las operaciones. En `Extras/Cambios_pendientes_documentacion3.md`, las filas de `log_auditoria` y `reporte_auditoria` (sección 1.1) y la sección nueva 1.13 (Auditoría). |

## 3. Base de datos

Con el permiso del autor (respuesta 893), la migración `auditoria/0001_inicial` se aplicó a la base de desarrollo, después del respaldo `respaldos/gamagestion_antes_auditoria_20261122.dump`. Quedaron las tres tablas vacías y sus tres reglas (verificado en `pg_trigger`). La corrección de los nombres que se muestran (894) no cambia la base.

## 4. Registros

- [Pruebas_FRoja_Auditoria_1.md](../pruebas/Pruebas_FRoja_Auditoria_1.md): las pruebas no cargan (no existían los modelos).
- [Pruebas_FVerde_Auditoria_1.md](../pruebas/Pruebas_FVerde_Auditoria_1.md): suite completa, 3927 pasan, 0 fallan y 1 omitida (CP-281), antes y después de la corrección de los nombres.
- [Pruebas_Mutacion_Auditoria_1.md](../pruebas/Pruebas_Mutacion_Auditoria_1.md): 29 de 29 detectados.

## 5. Pendiente

- **Paso 2:** cómo se registran las operaciones (qué guarda cada una en sus instancias y cómo se captura).
- **En el servidor:** aplicar la migración en el paso 10 (despliegue).
