# IMPL-074: modificar descuento por expiración (paso 13)

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos (vistas, formulario, ventana de modificación y pestaña por expiración); usuarios (permiso) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/10/2026): decisiones, pruebas e implementación |
| **Decisiones** | D-262 a D-268 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-495 a CP-506, en `apps/descuentos/tests/test_vistas_modificar_expiracion.py` |
| **Documentación** | CU-92, CO-107 y CO-108 y sus DSD, RNF-05, RNF-10, RF-20, RF-21; D-149, D-153, D-155, D-167, D-196, D-197, D-201 |

---

## 1. Qué se resolvió

La modificación de un descuento por expiración (CU-92) tenía una implementación anterior a la metodología con pruebas. Esa versión ya no funcionaba: usaba un atributo del modelo que no existe y respondía 404 en lugar de informar que el descuento no existe. Se rehízo con el ciclo completo, siguiendo el mismo flujo que la modificación por plazo.

## 2. Decisiones del autor

- **D-262. El flujo**, el mismo de plazo (D-196):
  - "Guardar" valida y pide la confirmación.
  - "Cancelar" vuelve al formulario con los cambios.
  - "Confirmar" guarda y recarga con el mensaje.
- **D-263. El formulario:**
  - nombre, porcentaje y días de anticipación, con sus valores actuales;
  - el producto, como información; si llega en el pedido, se ignora;
  - las validaciones del alta.
- **D-264. El cambio de estado.** El estado se recalcula con la nueva anticipación:
  - si el descuento pasa a aplicarse, el mensaje agrega "Comenzará a aplicarse inmediatamente.";
  - si deja de aplicarse, agrega "Dejará de aplicarse.".
- **D-265. El permiso** `descuentos.modificar_descuento_expiracion`, para el gerente y el empleado.
- **D-266.** Un descuento inexistente, dado de baja o por plazo responde "El descuento no existe".
- **D-267. El anuncio** "Modificación de descuento por expiración".
- **D-268. Los nombres.** Las URL se toman del código anterior; los campos son los del modelo.

En "Cambios a realizar en la documentación del TF" se agrega una fila: la postcondición de CO-107 tiene la de CO-106 por un corrimiento de la tabla, y debería ser "ninguna", como su DSD.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 12 CP nuevos con su documentación y una fila de cambios al TF. Aprobados por el autor. | [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md), sección 19 |
| Fase roja | En una copia, con las cuatro vistas anteriores vaciadas: **37 de 38 casos fallan por su regla**. El que pasa es el botón con el permiso, que la pestaña ya tenía. | [Pruebas_FRoja_Descuentos_19.md](../pruebas/Pruebas_FRoja_Descuentos_19.md) |
| Implementación | Verificada en una copia y aprobada. | — |
| Fase verde | **1190 pasan, 0 fallan, 7 omitidas**. | [Pruebas_FVerde_Descuentos_18.md](../pruebas/Pruebas_FVerde_Descuentos_18.md) |
| Mutación | 18 mutaciones, 18 detectadas, cada una por un caso de su regla. | [Pruebas_Mutacion_Descuentos_18.md](../pruebas/Pruebas_Mutacion_Descuentos_18.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/views/expiracion.py` | Ver el detalle debajo de la tabla. |
| `apps/descuentos/forms.py` | Se reutiliza `DescPorExpiracionForm`, el del alta automática, que tiene los mismos tres datos y validaciones; solo se ajustan sus comentarios. Se quitan `DescuentoExpiracionEditarForm` y una importación sin uso. |
| `_modal_editar_expiracion.html` | Reescrita como la de plazo: los tres campos, el producto como información y el aviso. |
| `_tabla_expiracion.html` | El botón de modificar aparece solo con el permiso; para eso se agrega `{% load permisos %}`. |
| `apps/usuarios/servicios.py` | Permiso `descuentos.modificar_descuento_expiracion` (gerente y empleado). |
| Pruebas | Nuevo: `apps/descuentos/tests/test_vistas_modificar_expiracion.py`. |

En `apps/descuentos/views/expiracion.py`:

- **Ayuda nueva, aprobada por el autor:** `expiracion_a_modificar`, que controla el permiso y que el descuento exista, sea por expiración y no esté dado de baja.
- **Vistas nuevas:** `editar_expiracion`, `confirmar_editar_expiracion`, `volver_editar_expiracion` y `aplicar_editar_expiracion`, que reemplazan a las anteriores.
- **El aviso de cambio de estado:** `aplicar_editar_expiracion` compara el estado anterior con el nuevo para agregarlo al mensaje.

`_obtener_expiracion` y `_volver_al_listado` quedan porque las usa la baja anterior, que se rehace en el paso 14.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1190 pasan, 0 fallan, 7 omitidas** (fase verde 18). |
| Verificación manual | A cargo del autor. Modificar un descuento por expiración desde la pestaña: el formulario, la confirmación, "Cancelar", el mensaje y el aviso cuando la nueva anticipación hace que empiece o deje de aplicarse. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-495 a CP-506 quedan aprobados a partir de la fase verde 18.

## 7. Próximo paso

Paso 14: dar de baja el descuento por expiración (CU-93). Antes hay que resolver la contradicción entre CU-93/RNF-05 y D-163, que define cuándo se permite la baja manual (solo si el descuento no se usó en ventas).
