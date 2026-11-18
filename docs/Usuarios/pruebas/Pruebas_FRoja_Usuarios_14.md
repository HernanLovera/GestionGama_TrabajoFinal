# Pruebas — Fase roja 14 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Vincular la cuenta de Google (CU-129) |
| **Pruebas** | Todas las del proyecto; nuevas: la sección 13 de `apps/usuarios/tests/test_models.py` (CP-1362 a CP-1364) y el archivo nuevo `apps/usuarios/tests/test_vincular_google.py` (CP-1365 a CP-1374); cambia CP-1265 en `test_mi_cuenta.py` |
| **Documentos de pruebas** | [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md) (D-753) y [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-754 a D-756) |
| **Ejecución anterior** | [Pruebas_FRoja_Usuarios_13.md](Pruebas_FRoja_Usuarios_13.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (13/11/2026). El código del sistema no cambia. |
| **Comando** | `pytest`, en dos partes (todo menos ventas, y ventas), en una copia del proyecto |

---

## 1. Resultado

| Parte | Pasan | Fallan | Errores | Omitidas |
|---|---|---|---|---|
| Todo menos ventas | 2040 | 20 | 0 | 6 |
| Ventas | 739 | 0 | 0 | — |

## 2. Por qué fallan

| Causa | Cuántas | Qué falta |
|---|---|---|
| No existe `vincular_google()` | 4 (CP-1362 ×2, CP-1363, CP-1364) | La vinculación en el modelo (D-753). |
| No existen las direcciones `usuarios:vincular_con_google`, `vincular_google`, `aplicar_vincular_google` y `cancelar_vincular_google` | 13 (CP-1365 a CP-1374) | La ida, la vuelta para vincular y la página (D-754, D-755). |
| El botón de Mi cuenta todavía no es un enlace | 1 (CP-1265) | El enlace a la ida a Google (D-754). |
| CP-1148 y CP-1149 (el botón Pedidos) | 2 | Fallan siempre: el módulo de pedidos no existe. |

CP-1375 (la falla inesperada al aceptar) se agregó después, con la aprobación del autor: el código ya tenía ese aviso sin un caso que lo probara. Pasó desde que se escribió; que controla algo real lo muestra el mutante V12 (ver la mutación 23).
