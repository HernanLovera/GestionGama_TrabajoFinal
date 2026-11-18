# Pruebas — Mutación 20 — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: el ingreso con Google (paso 10) |
| **Pruebas** | `apps/usuarios/tests/test_google.py` y `test_models.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_17.md](Pruebas_FVerde_Usuarios_17.md) |
| **Método** | 32 mutantes del modelo, los formularios, las vistas y las plantillas, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura. |

---

## 1. Resultado

**28 de 32 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| El modelo (mensaje del correo, DNI y correo sin confirmar, cuenta de Google repetida, contraseña, rol, vencer el sin confirmar, estado, vínculo) | G01 a G09 | 8: sobrevive G04 |
| Los formularios (la cancelación, el state, el código, los errores del correo) | F01 a F04 | 2: sobreviven F03 y F04 |
| Las vistas (la ida, las acciones, el correo verificado, Google sin responder, las cuentas pendientes y dadas de baja, los anuncios, los rechazos del registro, el state de un solo uso, la sesión, el correo al gerente, Cancelar, la sesión iniciada) | V01 a V15 | 14: sobrevive V10 |
| Las plantillas (el botón, el pie, el correo, la copia oculta) | T01 a T04 | 4 |

## 2. Los que sobrevivieron

| Mutante | Por qué | Qué se hizo |
|---|---|---|
| F03 | Sin exigir el código de Google, una vuelta sin código seguía hasta pedir los datos. Ninguna prueba volvía sin código. | **Aprobado por el autor:** CP-1297, paso 6. |
| V10 | Sin borrar el código de la ida, la misma vuelta se podía repetir. Ninguna prueba la repetía. | **Aprobado por el autor:** CP-1297, paso 7 (con una cuenta de Google no vinculada, para que la sesión se conserve). |
| F04 | Si se perdían los errores del correo (una cuenta creada con ese correo después de volver de Google), ninguna prueba lo notaba. | **Aprobado por el autor:** CP-1299, paso 4. |
| G04 | Sin el control previo, la base igual rechaza la cuenta de Google repetida; la diferencia aparece si además otro dato falla. | **Aprobado por el autor:** CP-1292, paso 7, y D-691: el mensaje de la cuenta de Google tiene prioridad. |
