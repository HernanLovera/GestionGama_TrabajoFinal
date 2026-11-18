# IMPL-066: sesión del usuario (duración y pedidos de HTMX sin sesión)

| | |
|---|---|
| **Fecha** | 22/10/2026 |
| **Alcance** | Todo el sistema: configuración, middleware común y pantalla de inicio de sesión |
| **Tipo de cambio** | Corrección general: pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (22/10/2026): decisiones, pruebas e implementación |
| **Decisiones** | D-245 a D-247 (en [PRUEBAS_general.md](../pruebas/PRUEBAS_general.md)) |
| **Pruebas** | CP-467 a CP-471 (8 casos), en `apps/comun/tests/test_sesion.py` |

---

## 1. Qué se resolvió

El problema apareció al definir la ventana de modificación de lotes (paso 11b de descuentos). Si un pedido de HTMX llegaba sin sesión, `@login_required` respondía con la redirección normal al inicio de sesión. El navegador la seguía por su cuenta y HTMX colocaba la pantalla de inicio de sesión completa donde iba su respuesta, por ejemplo dentro de una ventana. Pasaba con cualquier botón de HTMX del sistema. Un pedido "sin sesión" ocurre si la sesión vence o si se cerró en otra pestaña.

Además, la sesión duraba dos semanas desde el inicio de sesión, que es el valor por defecto de Django. El autor pidió reducirla a dos horas.

## 2. Decisiones del autor

- **D-245.** La sesión vence después de dos horas sin actividad: cada pedido renueva el plazo. Cerrar el navegador no la cierra.
- **D-246.** Un pedido de HTMX sin sesión lleva la página entera al inicio de sesión (`HX-Redirect`), con el aviso "Su sesión venció. Inicie sesión nuevamente.". Se resuelve en un solo lugar para todo el sistema. Los pedidos normales siguen redirigiendo como antes.
- **D-247.** Después de iniciar sesión se va siempre al inventario, como antes. Volver a la pantalla donde estaba el usuario queda para más adelante; la forma de hacerlo está anotada en la decisión.

El autor aprobó que el aviso use el mismo recuadro rojo que los errores de credenciales, después de verlo en una captura de la pantalla real. También decidió reunir en `docs/general/` lo que no es propio de un módulo, así que la decisión de Escape (D-227) y su IMPL-063 pasaron a esta carpeta.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 5 CP con su documentación. Aprobados por el autor. | [PRUEBAS_general.md](../pruebas/PRUEBAS_general.md) |
| Fase roja | En una copia, sin cambiar el código: **4 casos fallan por su regla**. Los 4 que pasan verifican lo que no debe cambiar. | [Pruebas_FRoja_General_1.md](../pruebas/Pruebas_FRoja_General_1.md) |
| Implementación | Verificada en una copia (1067 pasan) y aprobada. | — |
| Fase verde | **1067 pasan, 0 fallan, 10 omitidas.** | [Pruebas_FVerde_General_1.md](../pruebas/Pruebas_FVerde_General_1.md) |
| Mutación | 8 mutaciones, 8 detectadas. | [Pruebas_Mutacion_General_1.md](../pruebas/Pruebas_Mutacion_General_1.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `config/settings/base.py` | `SESSION_COOKIE_AGE = 2 * 60 * 60` y `SESSION_SAVE_EVERY_REQUEST = True`: cada pedido guarda la sesión y renueva el plazo. `SesionVencidaHtmxMiddleware` se agrega a `MIDDLEWARE` después del de HTMX. |
| `apps/comun/middleware.py` (nuevo) | `SesionVencidaHtmxMiddleware`. Si el pedido es de HTMX, no hay usuario conectado y la respuesta es la redirección al inicio de sesión, la reemplaza por `HttpResponseClientRedirect` (de `django-htmx`) hacia el inicio de sesión con `?sesion_vencida=1`. No hubo que tocar ninguna vista con `@login_required`. |
| `apps/usuarios/views.py` | Al mostrar el formulario de inicio de sesión con `sesion_vencida` en la dirección, muestra el aviso en el recuadro de error que la pantalla ya tenía. |
| Pruebas | `apps/comun/tests/test_sesion.py` (nuevo). |
| Documentación | `docs/general/` (nuevo): el documento de pruebas general y esta carpeta de implementaciones. D-227 e IMPL-063 se movieron desde la carpeta de descuentos. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1067 pasan, 0 fallan, 10 omitidas** (fase verde 1 general). |
| Verificación manual | A cargo del autor: con una ventana abierta, cerrar la sesión en otra pestaña y presionar un botón. La página entera tiene que ir al inicio de sesión, con el aviso. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-467 a CP-471 quedan aprobados a partir de la fase verde 1 general.

## 7. Próximo paso

Retomar el paso 11b de descuentos (ver y modificar los lotes). Sus pruebas están propuestas, con la lista de la ventana guardada en la sesión (D-244).
