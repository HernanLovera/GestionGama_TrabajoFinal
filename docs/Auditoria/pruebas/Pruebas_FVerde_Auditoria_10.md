# Pruebas — Fase verde 10 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 5, el contenido y el PDF del reporte (D-1205 a D-1213) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2164 a CP-2175 (`apps/auditoria/tests/test_reporte_pdf.py`), CP-2115, CP-2117 y CP-2119 (`apps/proveedores/tests/test_auditoria.py`) y CP-2138 |
| **Documentos de pruebas** | [PRUEBAS_auditoria_reporte_pdf.md](PRUEBAS_auditoria_reporte_pdf.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_10.md](Pruebas_FRoja_Auditoria_10.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 1038): `apps/auditoria/reporte.py` y las plantillas `auditoria/reporte.html` y `auditoria/partials/_tabla_chica.html`; el proveedor en la instancia del catálogo (`apps/proveedores/auditoria.py` y sus dos llamadas en `apps/proveedores/models.py`); la corrección de CP-2171 y la regla de la identificación que cambió en D-1209. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2209 pasan, 1 falla, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4066 pasan, 1 falla (CP-2138, esperada) y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

**La falla esperada.** CP-2138 (D-1180) falla solo por &quot;Reporte de auditoría generado&quot;, que tendrá su caso en el paso 6.

## 2. Lo que pasó antes, en la copia

- **CP-2171 tomaba la lista equivocada.** La prueba que verifica el &quot;→&quot; entre las tablas de los lotes tomaba la primera lista del detalle del log 123 (&quot;Items&quot;, de la venta); el reporte estaba bien. Se corrigió la prueba para elegir la lista por su nombre (respuesta 1038).
- Con eso, en la copia pasaron las 764 pruebas de auditoría y de proveedores, salvo CP-2138.

## 3. Después de la fase verde

La mutación mostró un defecto y tres huecos (respuesta 1040): un dato de la identificación guardado vacío no se omitía; no había casos de una lista vacía en la línea ni de una identificación que cambió. Se corrigió el código (`identificacion`, en `apps/auditoria/reporte.py`) y se agregaron los casos a CP-2168 y CP-2173, en las pruebas y en el documento. En el proyecto, después de copiarlos: `pytest apps/auditoria apps/proveedores`, 764 pasan y 1 falla (CP-2138, esperada); los hooks pasan y `makemigrations --check` no encuentra cambios. El cambio de código solo lo usa el reporte, que no se usa fuera de esas pruebas.

## 4. Detalle

| Prueba | Resultado |
|---|---|
| CP-2164 a CP-2175 (12 pruebas) | pasan |
| CP-2115, CP-2117, CP-2119 | pasan (con el proveedor del catálogo) |
| CP-2138 | falla, esperada (D-1180): solo por el reporte de auditoría |
