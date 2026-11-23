# Pruebas — Fase verde 12 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 6, generar el reporte (D-1223 a D-1231) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2184 a CP-2195 (`apps/auditoria/tests/test_generar_reporte.py`) y CP-2138 (`apps/auditoria/tests/test_cobertura.py`) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_generar_reporte.md](PRUEBAS_auditoria_generar_reporte.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_12.md](Pruebas_FRoja_Auditoria_12.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 1065): `ReporteAuditoria.generar`; la línea &quot;Registros incluidos&quot; hasta la hora de la generación (`html_del_reporte`); `PeriodoReporteForm`; la tarea `generar_reporte` (`apps/auditoria/tasks.py`); las vistas de `apps/auditoria/views/generar.py` y sus cuatro direcciones; las ventanas del rango y de la confirmación; el botón &quot;Generar reporte&quot; y sus estilos. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2239 pasan, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4096 pasan, ninguna falla y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

**CP-2138 pasa**: con el caso del log del reporte (CP-2190), deja de ser una falla esperada (D-1180).

## 2. Lo que pasó antes, en la copia

- **Ruff marcó el orden de las importaciones** de `apps/auditoria/views/__init__.py`; se ordenaron alfabéticamente.
- **CP-2189 buscaba el log del primer reporte después de generar el segundo**, cuando ya había dos; se corrigió la prueba (respuesta 1065).
- Con eso, en la copia pasaron las 87 pruebas de auditoría.

## 3. Después de la fase verde

La mutación mostró que CP-2186 mandaba las fechas directamente a &quot;Cancelar&quot;, sin usar las que lleva ocultas la confirmación (mutante T03). Con el acuerdo del autor (respuesta 1066), se cambió la prueba para usarlas, como el navegador. Al escribir el cambio, un heredoc convirtió el `\b` de la expresión en un carácter de retroceso y la prueba falló sin mutante; se corrigió con un script. En el proyecto, después de copiarla: `pytest apps/auditoria/tests/test_generar_reporte.py apps/auditoria/tests/test_cobertura.py`, 22 pasan; los hooks pasan. El cambio es solo de la prueba.

## 4. Detalle

| Prueba | Resultado |
|---|---|
| CP-2184 a CP-2195 (21 pruebas, con las parametrizadas) | pasan |
| CP-2138 | pasa |
