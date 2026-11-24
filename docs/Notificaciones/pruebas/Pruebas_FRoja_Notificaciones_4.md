# Pruebas — Fase roja 4 (TDD) — Notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones: paso 4, el registro de las notificaciones (D-1262 a D-1269) |
| **Pruebas** | CP-2228 a CP-2237 (`apps/notificaciones/tests/test_registro.py`) y las pruebas de otros módulos que verificaban `solo_gerente` |
| **Ejecución anterior** | [Pruebas_FVerde_Notificaciones_3.md](Pruebas_FVerde_Notificaciones_3.md) |
| **Cambios en el proyecto** | El documento de pruebas ([PRUEBAS_notificaciones_registro.md](PRUEBAS_notificaciones_registro.md)) y las notas de D-1266 en D-463, D-590, D-600 y D-1025, aprobados por el autor (respuestas 1134 a 1143, 23/11/2026). Las pruebas nuevas, y en 13 archivos de pruebas de otros módulos (auditoría, clientes, informes, pedidos, proveedores, usuarios y ventas) se quitó lo que verificaba `solo_gerente` (D-1266), aprobadas por el autor (respuesta 1144). Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba: `pytest apps/notificaciones` y los 13 archivos de pruebas cambiados. Los hooks pasan.

## 2. Resumen

- **18 fallan y 474 pasan.**
- Fallan 9 de las 10 pruebas nuevas: todavía no hay quien cree las notificaciones, los anuncios siguen llevando `solo_gerente` y el botón no consulta después de cada pedido. Pasa CP-2232 (la operación que se deshace no deja notificación), que tiene que seguir pasando con la implementación.
- Fallan 9 pruebas de otros módulos que comparan el anuncio completo: el código todavía envía `solo_gerente`, que ya no esperan. Las que solo dejaron de mirar ese dato pasan.

## 3. Detalle

| Prueba | Resultado | Por qué |
|---|---|---|
| CP-2228, CP-2229, CP-2230, CP-2234, CP-2235 | falla | No se crea ninguna notificación. |
| CP-2231 | falla | La operación fuera de la tabla no deja aviso en el registro del servidor. |
| CP-2233 | falla | No hay falla que registrar (no se intenta crear la notificación). |
| CP-2236 | falla | 16 anuncios llevan todavía `solo_gerente`. |
| CP-2237 | falla | El botón no consulta el punto al terminar cada pedido. |
| CP-2232 | pasa | Sin quien cree notificaciones, no queda ninguna. |
| Clientes: `test_falla_del_envio_a_un_cliente` y `test_falla_del_correo_al_gerente` (2) | falla | El anuncio todavía lleva `solo_gerente`. |
| Ventas: las fallas del correo de la cancelación automática y a mano (2) | falla | Ídem. |
| Proveedores: `test_mas_de_un_catalogo_adjunto`, dos del catálogo en la modificación y `test_falla_uno` de la consulta manual (4) | falla | Ídem. |
| Las demás de los 13 archivos y el resto del módulo | pasan | |
