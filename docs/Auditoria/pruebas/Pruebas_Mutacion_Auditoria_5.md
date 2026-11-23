# Pruebas — Mutación 5 — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Alcance** | Los logs de usuarios y de roles (D-1159 a D-1166) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_registro.py`, `apps/usuarios/tests/test_auditoria.py`, `apps/usuarios/tests/test_google.py` y `apps/roles/tests/test_auditoria.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_4.md](Pruebas_Mutacion_Auditoria_4.md) |
| **Implementación** | [IMPL-200](../implementaciones/IMPL-200_logs_de_usuarios_y_roles.md) |
| **Método** | 34 mutantes en una copia del proyecto igual a él: 7 sobre `apps/usuarios/auditoria.py`, 7 sobre `apps/usuarios/models.py` (la confirmación del correo, los vencimientos y el registro con Google), 4 sobre la vista del registro, 4 sobre las de Google, 6 sobre las de usuarios y Mi cuenta, 4 sobre `apps/roles/auditoria.py` y 2 sobre las vistas de roles. Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. Estas pruebas no vacían la base de prueba, así que se reusa entre mutantes. |

---

## 1. Resultado

**33 de 34 detectados y 1 equivalente.** En la primera corrida, 32: sobrevivió V07, la falla del log en la solicitud con Google, que ninguna prueba ejercitaba, y se agregó su control (respuestas 966 y 967); U05 no cambia nada de lo que se ve.

| Mutante | Qué cambia | Resultado |
|---|---|---|
| U01 | con el último inicio de sesión | Detectado (CP-2100, CP-2105, CP-2107) |
| U02 | con el tema | Detectado (CP-2100, CP-2105, CP-2107) |
| U03 | los roles sin ordenar | Detectado (CP-2107, CP-2108, CP-2113) |
| U04 | el usuario sin sus roles | Detectado (CP-2100, CP-2102, CP-2105, CP-2106, CP-2107, CP-2108, CP-2113) |
| U05 | el registro sin leerlo de la base | Equivalente (ver observaciones) |
| U07 | el vencimiento sin su log | Detectado (CP-2102, CP-2103, CP-2104) |
| M01 | la confirmación del correo sin su log | Detectado (CP-2100, CP-2101) |
| M02 | la confirmación sin la cuenta creada | Detectado (CP-2100) |
| M04 | el enlace fuera de plazo vence sin log | Detectado (CP-2103) |
| M05 | la falla de un vencimiento corta la tarea | Detectado (CP-2104) |
| M06 | los vencimientos sin una transacción por registro | Detectado (CP-2104) |
| M07 | el registro con Google vence el otro sin log | Detectado (CP-2102) |
| V01 | la solicitud sin su log | Detectado (CP-2098, CP-2099) |
| V02 | los mensajes de las fallas al revés | Detectado (CP-2099) |
| V04 | la confirmación que falla sin su aviso | Detectado (CP-2101) |
| V05 | la solicitud con Google sin su log | Detectado (CP-2102) |
| V06 | el rechazo de la solicitud con Google deshace lo guardado | Detectado (CP-1656) |
| V07 | la solicitud con Google que falla sin su aviso | Detectado (CP-2114), con el control agregado (respuesta 966) |
| V08 | la vinculación sin el antes | Detectado (CP-2110) |
| V09 | el alta de usuario sin el antes | Detectado (CP-2105) |
| V10 | el rechazo sin el antes | Detectado (CP-2106) |
| V11 | la modificación de roles sin el antes | Detectado (CP-2108) |
| V12 | la baja sin el antes | Detectado (CP-2109) |
| V13 | la reactivación sin el antes | Detectado (CP-2109) |
| V14 | la modificación de Mi cuenta sin el antes | Detectado (CP-2107) |
| R01 | los permisos sin ordenar | Detectado (CP-2111, CP-2112) |
| R02 | el segundo usuario pisa al primero | Detectado (CP-2113) |
| R03 | los usuarios afectados sin su correo | Detectado (CP-2113) |
| R04 | la baja sin los usuarios que tenían el rol | Detectado (CP-2113) |
| R05 | el alta de rol sin instancia | Detectado (CP-2111) |
| R06 | la modificación de rol sin el antes | Detectado (CP-2112) |
| U06 | el antes del vencimiento tomado después | Detectado (CP-2102, CP-2103) |
| M03 | el antes de la confirmación tomado después | Detectado (CP-2100) |
| V03 | la solicitud marcada como guardada antes del log | Detectado (CP-2099) |

## 2. Observaciones

- **U05** (el registro sin releerlo de la base), equivalente (respuesta 966): las dos funciones que lo usan, `vencer_con_log` y `Registro.confirmar`, guardan el registro con `save()` sobre el mismo objeto que después se lee.
- **V07** (respuestas 966 y 967): CP-2114, nuevo, hace fallar el log de la solicitud con Google: no se crea la cuenta, el registro sin confirmar con el mismo correo no vence, no hay log y la pantalla muestra el mensaje de D-1162.
- **V06** (el rechazo de la solicitud con Google deshace lo guardado) lo detecta CP-1656, una prueba de usuarios anterior a la auditoría, que simula otra solicitud con la misma cuenta de Google justo antes.
- El caso y su prueba se aprobaron en la respuesta 967.
