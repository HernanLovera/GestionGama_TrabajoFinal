# Pruebas — Fase roja 13 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: el diseño de Mi cuenta (D-698) |
| **Pruebas** | CP-1265 y CP-1266 (modificados) y CP-1303 (nuevo), en `apps/usuarios/tests/test_mi_cuenta.py` |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-698) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest apps/usuarios/tests/test_mi_cuenta.py`, en una copia con la plantilla de antes |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan (CP-1265, CP-1266 y CP-1303) | 3 |
| Pasan (los demás de Mi cuenta) | 10 |

## 2. Por qué fallan

La ventana de antes es una lista simple ("Nombre: Juan", "Roles: Cajero, Empleado") con los botones "Modificar datos" y "Cerrar": no tiene la X, la cabecera con el nombre y el botón de Google, los datos en sus recuadros, los roles en filas ni las pestañas. Falta implementar el diseño.

## 3. Una corrección en la prueba

Al escribir CP-1265, dos expresiones de búsqueda quedaron con un carácter de control en lugar de `\b` (un error al generar el archivo). Se corrigió, y se volvió a correr la fase roja contra la plantilla de antes: los tres casos siguen fallando por el diseño, como se espera.
