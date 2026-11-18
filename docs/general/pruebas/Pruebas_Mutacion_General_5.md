# Pruebas — Mutación 5 — General

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | La configuración del servidor (D-760 a D-763) y el tiempo del bloqueo por intentos fallidos (D-765) |
| **Pruebas** | `apps/comun/tests/test_produccion.py` (CP-1377 a CP-1385) y `apps/usuarios/tests/test_sesion.py` (CP-1151, CP-1152, CP-1162 y el resto del inicio de sesión) |
| **Ejecución anterior** | [Pruebas_FVerde_General_5.md](Pruebas_FVerde_General_5.md) |
| **Método** | 21 mutantes, en una copia del proyecto; cada uno se aplica, se corren las pruebas y se restaura. CP-1148 y CP-1149 (el botón Pedidos) fallan con todos los mutantes, como siempre, y no se cuentan. |

---

## 1. Resultado

**Primera ejecución: 19 de 21 detectados.** Después de cerrar el hueco de M11 (aprobado por el autor, 14/11/2026): **20 de 21**. M14 queda sin prueba por decisión del autor (ver la sección 2).

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| M01 | El servidor acepta cualquier dominio | CP-1377 |
| M02 | Acepta también `localhost` | CP-1377 |
| M03 | Sin el aviso de HTTPS de Nginx (`SECURE_PROXY_SSL_HEADER`) | CP-1377, CP-1379, CP-1380, CP-1381, CP-1382, CP-1383 |
| M04 | Sin la redirección a https | CP-1378 |
| M05 | La cookie de la sesión sin `Secure` | CP-1380 |
| M06 | La cookie del token CSRF sin `Secure` | CP-1380 |
| M07 | Sin HSTS | CP-1379 |
| M08 | HSTS sin los subdominios | CP-1379 |
| M09 | HSTS de un día | CP-1379 |
| M10 | `DETRAS_DE_PROXY = False` en el servidor | CP-1383 |
| M11 | `DEBUG = True` en el servidor | **Sobrevivió**; CP-1377, paso 5 (nuevo), con la corrección de la ayuda de las pruebas |
| M12 | El registro escribe también lo informativo | CP-1385 |
| M13 | El registro sin el manejador de la consola | CP-1385 |
| M14 | Se vuelve a avisar la advertencia de la lista *preload* | **Sobrevivió**; sin prueba, por decisión del autor |
| M15 | Siempre la dirección de la conexión, también detrás de Nginx | CP-1383 |
| M16 | Siempre `X-Real-IP`, también en la PC | CP-1384 |
| M17 | Detrás de Nginx, sin `X-Real-IP`, texto vacío | CP-1383 |
| M18 | El bloqueo de 5 minutos | CP-1152 |
| M19 | El bloqueo de 21 segundos | CP-1152 |
| M20 | El bloqueo de 19 segundos | CP-1152 |
| M21 | El mensaje dice 5 minutos | CP-1151, CP-1152, CP-1162, CP-1383, CP-1384 |

Los 12 casos del paso tienen al menos un mutante propio que los hace fallar.

## 2. Los huecos y cómo se cerraron

- **M11:** D-760 dice que en el servidor los errores no se muestran, pero ninguna prueba lo controlaba. CP-1377 suma el paso 5: pedir una dirección que no existe (`/no-existe/`) responde 404 sin la lista de direcciones del sistema (la que Django muestra con `DEBUG = True`). Al verificarlo, el paso 5 tampoco detectaba el mutante: la ayuda `produccion` aplicaba solo los ajustes de `production.py` distintos de los de `base.py`, y `base.py` también tiene `DEBUG = True`, así que las pruebas seguían con el `DEBUG = False` de pytest. La ayuda aplica ahora siempre el `DEBUG` del servidor (opción a, elegida por el autor; solo cambia las pruebas). Verificado en la copia: CP-1377 falla con `DEBUG = True` y también sin la línea `DEBUG`, y pasa con `production.py` como está.
- **M14:** el ajuste solo cambia lo que avisa `manage.py check --deploy`, una herramienta del desarrollador; no cambia nada de lo que recibe el usuario. Queda sin prueba (opción a, elegida por el autor).

Una ejecución de los mutantes con otra corrección de la ayuda (aplicar todos los ajustes del servidor salvo los de las pruebas, opción b) se detuvo a mitad, al elegir el autor la opción a; la copia se restauró desde el proyecto antes de volver a correr los 21 mutantes.

## 3. Después de los cierres

En el proyecto, `test_produccion.py` y `test_sesion.py`: **49 pasan, 2 fallan (CP-1148 y CP-1149, esperado)**. El cambio de la ayuda y el paso 5 solo tocan las pruebas; el resto de la suite no cambia respecto de la [fase verde 5](Pruebas_FVerde_General_5.md).
