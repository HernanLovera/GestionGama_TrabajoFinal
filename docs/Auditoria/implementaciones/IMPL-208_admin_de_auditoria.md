# IMPL-208: el admin de auditoría y la limpieza

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría (paso 8): el admin y la limpieza |
| **Tipo de cambio** | Paso 8 del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): las respuestas 1067 a 1072 (el admin de auditoría, solo para consultar; el admin de los otros módulos, como está; sin pruebas para los comandos `poblar_*`; el script de la limpieza en `Extras`); el documento y la resolución de D-1166 (1073); las pruebas (1074); la implementación y sus nombres (1075); el mutante equivalente (1076). |
| **Decisiones** | D-1232 a D-1236 ([PRUEBAS_auditoria_admin.md](../pruebas/PRUEBAS_auditoria_admin.md)); D-1166 resuelta por D-1234 |
| **Pruebas** | CP-2196 y CP-2197 (`apps/auditoria/tests/test_admin.py`) |

---

## 1. Qué se resolvió

- **Los logs y los reportes en el admin**, solo para consultar, como los informes: listas con sus filtros y búsquedas, y detalles de solo lectura (los logs, con sus instancias; los reportes, con sus logs y el archivo como texto).
- **El admin de los otros módulos queda como está** (D-1234): lo que se hace desde él no deja log, como una limitación conocida; resuelve D-1166.
- **La limpieza y los datos de ejemplo no cambian** (D-1235): se verificó en el código que los `--limpiar` no borran logs ni reportes y que los comandos `poblar_*` no dejan logs; no llevan pruebas. El script de la limpieza se guardó en `Extras/limpiar_base.py`, fuera del proyecto, con la nota de D-1132.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/auditoria/admin.py` | Nuevo: `SoloConsulta`, `LogAuditoriaAdmin`, `LogReporteInline` y `ReporteAuditoriaAdmin` (con `nombre_del_archivo`). |
| Pruebas | Nueva: `apps/auditoria/tests/test_admin.py` (2 pruebas). |
| Documentos | Nuevo: [PRUEBAS_auditoria_admin.md](../pruebas/PRUEBAS_auditoria_admin.md), con D-1232 a D-1236 y CP-2196 y CP-2197. En [PRUEBAS_auditoria_usuarios_roles.md](../pruebas/PRUEBAS_auditoria_usuarios_roles.md), la resolución de D-1166. |
| Fuera del proyecto | `Extras/limpiar_base.py`, con la nota de que no toca logs ni reportes. |

## 3. Problemas al implementar

- **La lista de lo que permite el admin estaba incompleta** al plantear 1068: faltaban las altas de inventario y la edición de los descuentos. Se revisó con un script; el autor decidió dejar el admin como está (1071, 1072). La primera corrida de ese script dio todo negado por un usuario de prueba inactivo; se repitió con uno activo.

## 4. Registros

- [Pruebas_FRoja_Auditoria_13.md](../pruebas/Pruebas_FRoja_Auditoria_13.md): 2 fallan, como se esperaba.
- [Pruebas_FVerde_Auditoria_13.md](../pruebas/Pruebas_FVerde_Auditoria_13.md): suite completa, 4098 pasan, ninguna falla y 1 omitida (CP-281).
- [Pruebas_Mutacion_Auditoria_13.md](../pruebas/Pruebas_Mutacion_Auditoria_13.md): 12 de 13 detectados y 1 equivalente (R04).

## 5. Pendiente

- **Paso 9:** los recorridos completos (se deciden en ese paso, respuesta 1057).
- **Paso 10:** el despliegue.
- **Después del módulo:** CP-281.
