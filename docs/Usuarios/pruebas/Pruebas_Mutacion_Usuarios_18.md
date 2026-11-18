# Pruebas — Mutación 18 — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: la confirmación del correo del registro |
| **Pruebas** | `apps/usuarios/tests/test_models.py`, `test_registro.py` y `test_confirmar_registro.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_15.md](Pruebas_FVerde_Usuarios_15.md) |
| **Método** | 35 mutantes del modelo `Registro`, el formulario, la tarea y su programación, Aceptar, la página del enlace y las plantillas, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura. |

---

## 1. Resultado

**32 de 35 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| Los controles del registro (DNI y correo sin confirmar, vencidos, mensajes, orden, espacios, vencer al registrar, contraseña cifrada, choque simultáneo) | R01 a R09 | 8: sobrevive R05 |
| La confirmación (hora, estado, rol, estado final, vencido, cuenta activa, contraseña, firma, vencer) | C01 a C09 | 8: sobrevive C02 |
| El formulario, la tarea y su programación | F01, K01, K02 | 3 |
| Aceptar (transacción, enlace, mensaje, correo que no sale, destinatarios) | A01 a A05 | 5 |
| El enlace (anuncio, correo al gerente, después de guardar, con sesión, inválido) | E01 a E05 | 4: sobrevive E05 |
| Las plantillas (mensajes del inicio de sesión, errores generales del registro, el texto de abajo, sin botones) | T01 a T04 | 4 |

## 2. Los que sobrevivieron

| Mutante | Por qué | Qué se hizo |
|---|---|---|
| R05 | Si el mensaje de pendiente pisara al de la cuenta existente en el mismo dato, ninguna prueba armaba ese caso. | **Aprobado por el autor:** CP-1282 suma el paso 5 (una cuenta y un registro sin confirmar con el mismo DNI: va primero la cuenta). |
| C02 | Un registro confirmado que se intenta confirmar otra vez se rechaza igual, pero pasaba a Vencido sin que ninguna prueba lo mirara. | **Aprobado por el autor:** CP-1283, paso 2: el registro de Juan sigue Confirmado. |
| E05 | La página del enlace inválido podía mostrar además el texto de lo que sigue, y la prueba no lo controlaba. | **Aprobado por el autor:** CP-1289 controla que ese texto no aparezca (el documento ya decía que muestra solo el aviso). |
