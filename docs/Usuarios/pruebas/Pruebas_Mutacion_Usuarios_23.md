# Pruebas — Mutación 23 — Usuarios

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | Vincular la cuenta de Google (D-753 a D-756) |
| **Pruebas** | Las del modelo de usuarios, la vinculación con Google, Mi cuenta y el ingreso con Google |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_20.md](Pruebas_FVerde_Usuarios_20.md) |
| **Método** | 22 mutantes, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura |

---

## 1. Resultado

**Primera ejecución: 21 de 22 detectados.** Después de cerrar el hueco (aprobado por el autor, 13/11/2026): **22 de 22**. Los estilos nuevos (el enlace de Mi cuenta, la cuenta vinculada y la pregunta de la página) no se mutaron: son solo cómo se ven, y los revisa el autor en la pantalla.

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| G01 | Sin controlar la cuenta ya vinculada | CP-1363 |
| G02 | Sin controlar la cuenta de Google de otra cuenta | CP-1363 |
| G03 | Sin controlar el correo de otra cuenta | CP-1363 |
| G04 | El correo propio cuenta como de otra cuenta | CP-1362 |
| G05 | La vinculación no relee el usuario | CP-1364 |
| G06 | La vinculación no vuelve a controlar | CP-1363 |
| G07 | La vinculación no guarda | CP-1362 |
| V01 | La vuelta no atiende la vinculación | CP-1367 |
| V02 | La vuelta para vincular sin la sesión iniciada | CP-1374 |
| V03 | La vuelta no controla el `state` | CP-1367 |
| V04 | La vuelta no controla el correo verificado | CP-1372 |
| V05 | Google no responde, con otro mensaje | CP-1373 |
| V06 | La vuelta no controla la vinculación | CP-1370 |
| V07 | La ida guarda otra acción | CP-1366 |
| V08 | Aceptar deja los datos de Google en la sesión | **Sobrevivió**; CP-1368, paso 3 (nuevo) |
| V09 | Cancelar no borra los datos de Google | CP-1369 |
| V10 | El anuncio con otro nombre | CP-1368 |
| V11 | Sin el mensaje de éxito | CP-1368 |
| V12 | La falla inesperada al aceptar no se informa | CP-1375 |
| V13 | La ida sin pedir la sesión iniciada | CP-1366 |
| T01 | Mi cuenta siempre ofrece vincular | CP-1365 |
| T02 | La página sin el correo de Google | CP-1367 |

## 2. El hueco y cómo se cerró

- **V08:** D-754 dice que Aceptar borra los datos de Google de la sesión, pero ningún paso lo probaba; si quedaban, la página de la vinculación seguía abriéndose con los datos viejos (volver a aceptar no vinculaba nada: el modelo lo rechaza). CP-1368 suma el paso 3: después de aceptar, pedir la página lleva a la primera pantalla, como después de Cancelar (CP-1369).
