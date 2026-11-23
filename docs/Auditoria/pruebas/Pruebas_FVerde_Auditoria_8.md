# Pruebas — Fase verde 8 (TDD) — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Auditoría: paso 3, los logs de los inicios y cierres de sesión (D-1182 a D-1187) |
| **Pruebas** | Todas las del proyecto; detalle de CP-2139 a CP-2145 (`apps/usuarios/tests/test_auditoria_sesiones.py`) y CP-2138 (`apps/auditoria/tests/test_cobertura.py`) |
| **Documentos de pruebas** | [PRUEBAS_auditoria_sesiones.md](PRUEBAS_auditoria_sesiones.md) |
| **Ejecución anterior** | [Pruebas_FRoja_Auditoria_8.md](Pruebas_FRoja_Auditoria_8.md) |
| **Implementación** | [IMPL-203](../implementaciones/IMPL-203_logs_de_las_sesiones.md) |
| **Cambios en el proyecto** | La implementación, aprobada por el autor (respuesta 999): las funciones de los logs de sesión en `apps/usuarios/auditoria.py`; los logs del inicio (con contraseña y con Google) y del cierre en las vistas, del bloqueo en `LoginForm` y de las sesiones vencidas en su tarea. Sin migraciones. |

---

## 1. Ejecución

En el proyecto, la suite completa en dos partes, creando la base de prueba en cada una: `pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios` (2179 pasan, 1 falla, 1 omitida) y `pytest apps/informes apps/pedidos apps/proveedores apps/ventas` (1857 pasan).

**4036 pasan, 1 falla (CP-2138, esperada) y 1 omitida (CP-281).** Los hooks de pre-commit pasan sin cambiar ningún archivo; `makemigrations --check` no encuentra cambios.

**La falla esperada.** CP-2138 (D-1180) falla ahora solo por &quot;Reporte de auditoría generado&quot;, que tendrá su caso en el paso 6: las cuatro operaciones de sesión ya tienen el suyo en la tabla.

## 2. Lo que pasó antes, en la copia

Ruff marcó una línea demasiado larga en un docstring de `apps/usuarios/auditoria.py`; se acortó. Con la implementación, en la copia pasaron las 336 pruebas de usuarios y de auditoría, salvo CP-2138, que falló por la misma operación.

## 3. Detalle

| Prueba | Resultado |
|---|---|
| CP-2139 a CP-2145 (7 pruebas) | pasan |
| CP-2138 | falla, esperada (D-1180): solo por el reporte de auditoría |
| Las pruebas de la sesión y de Google | pasan, sin cambios |
