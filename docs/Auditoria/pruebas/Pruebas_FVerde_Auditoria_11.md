# Pruebas — Fase verde 11 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 7, la pantalla de los reportes (D-1214 a D-1222) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2176 a CP-2183 (`apps/auditoria/tests/test_vistas_reportes.py`) y CP-2138 |
| **Documentos de pruebas** | [PRUEBAS_auditoria_pantalla_reportes.md](PRUEBAS_auditoria_pantalla_reportes.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_11.md](Pruebas_FRoja_Auditoria_11.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 1061): `FiltroReportesForm`; las vistas de la pestaña de reportes (`apps/auditoria/views/reportes.py`) y sus cuatro direcciones; las plantillas `auditoria/reportes.html`, `partials/_tabla_reportes.html` y `partials/_modal_reporte.html`; la pestaña &quot;Reportes&quot; de la pantalla de logs, que ahora lleva a la de reportes; los estilos de la ventana del reporte en `static/css/auditoria.css`. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2217 pasan, 1 falla, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4074 pasan, 1 falla (CP-2138, esperada) y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

**La falla esperada.** CP-2138 (D-1180) falla solo por &quot;Reporte de auditoría generado&quot;, que tendrá su caso en el paso 6.

## 2. Lo que pasó antes, en la copia

Con la implementación, en la copia pasaron las 65 pruebas de auditoría, salvo CP-2138. Al copiar al proyecto, la migración del paso 4 difería entre la copia y el proyecto solo en el formato (el hook black la había reformateado en el proyecto); la copia se igualó con la del proyecto.

## 3. Detalle

| Prueba | Resultado |
|---|---|
| CP-2176 a CP-2183 (8 pruebas) | pasan |
| CP-2147 y CP-2162 (las pestañas de la pantalla de logs) | pasan, sin cambios |
| CP-2138 | falla, esperada (D-1180): solo por el reporte de auditoría |

## 4. Después de la fase verde

La mutación mostró que el aviso &quot;El reporte no existe.&quot; no tenía decisión ni caso (mutante V08). Con el acuerdo del autor (respuesta 1062), se agregó a D-1218 y un paso a CP-2181, en la prueba y en el documento. En el proyecto, las 8 pruebas de la pantalla pasan (`pytest apps/auditoria/tests/test_vistas_reportes.py`) y el hook black pasa; el cambio es solo de la prueba.
