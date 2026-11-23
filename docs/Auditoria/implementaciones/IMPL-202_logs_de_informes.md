# IMPL-202: los logs de informes y el cierre del paso 2

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría (paso 2f): los logs de los informes y el control de que cada operación tenga su log verificado |
| **Tipo de cambio** | Paso 2f del plan del módulo: decisiones, pruebas, fase roja, implementación sin migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/11 y 23/11/2026): las respuestas 982 a 986; el documento y la fila de los cambios pendientes (987); las pruebas y sus nombres (988); la implementación y su nombre (989); el equivalente y la mutación de CP-2138 en el paso 6 (990). |
| **Decisiones** | D-1177 a D-1181 ([PRUEBAS_auditoria_informes.md](../pruebas/PRUEBAS_auditoria_informes.md)) |
| **Pruebas** | CP-2135 a CP-2137 (`apps/informes/tests/test_auditoria.py`) y CP-2138 (`apps/auditoria/tests/test_cobertura.py`) |

---

## 1. Qué se resolvió

- **Los informes dejan su log**, dentro de la transacción de su generación: &quot;Informe mensual generado&quot;, del sistema, y &quot;Informe de ventas generado&quot;, de quien lo pidió, con el informe (código, quién o automático, fecha y hora, período y archivo), sin sus ventas ni sus reservas. Si el log falla, no queda ni el informe ni su archivo, y se usa el aviso de la falla de la generación que ya existía.
- **La prueba de cierre del paso 2** (CP-2138) controla que cada operación de la lista tenga un caso que verifique su log, con una tabla de operación y caso. Hoy falla por las cinco operaciones de los pasos 3 y 6, a propósito (D-1180): deja de fallar al terminarlos. De las 67 operaciones de los pasos 2b a 2f, ninguna quedó sin caso.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/informes/auditoria.py` | Nuevo: `registrar_informe`. |
| `apps/informes/models.py` | `InformeVenta.generar` registra el log del informe, dentro de su transacción. |
| Pruebas | Nuevas: `apps/informes/tests/test_auditoria.py` (3 pruebas) y `apps/auditoria/tests/test_cobertura.py` (1). |
| Documentos | Nuevo: [PRUEBAS_auditoria_informes.md](../pruebas/PRUEBAS_auditoria_informes.md), con D-1177 a D-1181 y CP-2135 a CP-2138. En `Extras/Cambios_pendientes_documentacion3.md`, una fila más en la sección 1.13. |

## 3. Problemas al implementar

Ninguno.

## 4. Registros

- [Pruebas_FRoja_Auditoria_7.md](../pruebas/Pruebas_FRoja_Auditoria_7.md): 4 fallan, como se esperaba.
- [Pruebas_FVerde_Auditoria_7.md](../pruebas/Pruebas_FVerde_Auditoria_7.md): suite completa, 4029 pasan, 1 falla esperada (CP-2138) y 1 omitida (CP-281, pendiente para después del módulo).
- [Pruebas_Mutacion_Auditoria_7.md](../pruebas/Pruebas_Mutacion_Auditoria_7.md): 4 de 5 detectados y 1 equivalente; CP-2138 se muta en el paso 6.

## 5. Pendiente

- **Paso 3:** los inicios y cierres de sesión (cuatro operaciones), con sus casos en la tabla de CP-2138.
- **Paso 6:** el reporte de auditoría y su log, con su caso en la tabla de CP-2138, y la mutación de CP-2138.
- **Paso 8:** las acciones del admin de todos los módulos (D-1166).
