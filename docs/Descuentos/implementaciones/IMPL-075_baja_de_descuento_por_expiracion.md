# IMPL-075: baja de descuento por expiración y lotes de un descuento dado de baja (paso 14)

| | |
|---|---|
| **Fecha** | 23/10/2026 |
| **Módulo** | Gestión de descuentos (modelo, vistas, URL y pestaña por expiración); usuarios (permiso) |
| **Tipo de cambio** | Pruebas nuevas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/10/2026): decisiones, pruebas, implementación y borrado de `views/comunes.py` |
| **Decisiones** | D-269 (en [PRUEBAS_descuentos_modelos.md](../pruebas/PRUEBAS_descuentos_modelos.md)) y D-270 a D-274 (en [PRUEBAS_descuentos_pantallas.md](../pruebas/PRUEBAS_descuentos_pantallas.md)) |
| **Pruebas** | CP-507 a CP-510 (modelo) y CP-511 a CP-519 (pantalla) |
| **Documentación** | CU-93, RNF-05, RNF-10, RF-20, RF-21; D-150, D-162, D-163, D-167, D-169, D-175, D-206 a D-210, D-228 |

---

## 1. Qué se resolvió

**La baja manual del descuento por expiración** (CU-93, secuencia alternativa 1). La baja automática, al dar de baja el producto, ya estaba resuelta desde el paso 2 (DEP-04). La vista anterior a la metodología con pruebas "eliminaba" el descuento con sus lotes y ya no funcionaba. Se rehízo siguiendo la baja por plazo.

**La contradicción anotada antes de este paso ya no existía.** La versión actual del TF no exige que el descuento no haya participado en ventas, igual que D-163. La fila de D-163 en "Cambios a realizar en la documentación del TF" queda como está, a pedido del autor, para revisarla cuando aplique los cambios.

**El autor pidió que los lotes de un descuento dado de baja no puedan afectar al sistema de ninguna forma.** La revisión encontró dos puntos débiles en el modelo:

- `quitar_lotes_vencidos` borraba un lote vencido y descontaba sus unidades del stock;
- `descontar_lotes` descontaba de los lotes.

Ninguno de los dos se llamaba todavía para un descuento dado de baja, pero la regla tiene que estar en el modelo.

## 2. Decisiones del autor

- **D-269.** Los lotes de un descuento dado de baja se conservan solo como registro. No aplican el descuento, no cambian el precio, no se cargan, no se descuentan, y al vencerse no se eliminan ni descuentan stock. Un descuento nuevo del mismo producto empieza sin lotes. La tarea diaria del paso 15 solo procesa los descuentos que no están dados de baja.
- **D-270. El flujo de la baja manual,** como la baja por plazo:
  - La ventana pregunta "¿Está seguro…?" y avisa "Dejará de aplicarse a "producto"". No dice "eliminar", no menciona el historial ni los lotes.
  - "Confirmar" da de baja y recarga con el mensaje.
  - Después, el producto vuelve a ofrecerse en el alta manual.
- **D-271. El permiso** `descuentos.baja_descuento_expiracion`, para el gerente y el empleado.
- **D-272. El anuncio** "Baja de descuento por expiración".
- **D-273.** Un descuento inexistente, ya dado de baja o por plazo responde "El descuento no existe".
- **D-274. Los nombres:** `baja_expiracion` y `aplicar_baja_expiracion`, en lugar de "eliminar".

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | 13 CP nuevos con su documentación. Aprobados por el autor. | Sección 19 del documento de los modelos y sección 20 del de pantallas |
| Fase roja | En una copia, con las URL nuevas vacías y el modelo sin cambios: **17 casos fallan por su regla**. CP-507 y CP-508 muestran los dos puntos débiles. Pasan CP-509 y CP-510, que prueban lo que ya funcionaba, y el botón sin el permiso. | [Pruebas_FRoja_Descuentos_20.md](../pruebas/Pruebas_FRoja_Descuentos_20.md) |
| Implementación | Verificada en una copia y aprobada. | — |
| Fase verde | **1214 pasan, 0 fallan, 7 omitidas**. | [Pruebas_FVerde_Descuentos_19.md](../pruebas/Pruebas_FVerde_Descuentos_19.md) |
| Mutación | 13 mutaciones, 13 detectadas, cada una por un caso de su regla. | [Pruebas_Mutacion_Descuentos_19.md](../pruebas/Pruebas_Mutacion_Descuentos_19.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/models.py` | Con el descuento dado de baja, `quitar_lotes_vencidos` no hace nada y `descontar_lotes` devuelve una lista vacía. |
| `apps/descuentos/views/expiracion.py` | Ayuda `expiracion_a_dar_de_baja` (aprobada por el autor) y las vistas `baja_expiracion` y `aplicar_baja_expiracion`. Se quitaron las vistas anteriores `eliminar_expiracion` y `aplicar_eliminar_expiracion`, la ayuda `_obtener_expiracion` y una importación sin uso. |
| `apps/descuentos/views/comunes.py` | **Borrado.** Sus dos funciones del código anterior (`_volver_al_listado` y `_redirigir_al_listado`) ya no se usaban. También se quitó su línea en `views/__init__.py`. |
| `apps/descuentos/urls.py` | `expiracion/<pk>/baja/` y `.../baja/aplicar/`, en lugar de las de "eliminar". |
| `_tabla_expiracion.html` | El tacho aparece solo con el permiso, lleva a la baja nueva y su descripción dice "Dar de baja". |
| `apps/usuarios/servicios.py` | Permiso `descuentos.baja_descuento_expiracion` (gerente y empleado). |
| Pruebas | `test_models.py` (CP-507 a CP-510) y, nuevo, `test_vistas_baja_expiracion.py` (CP-511 a CP-519). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1214 pasan, 0 fallan, 7 omitidas** (fase verde 19). |
| Verificación manual | A cargo del autor. Dar de baja un descuento por expiración con lotes: la confirmación, el mensaje y que ya no aparezca en la lista. Después, el producto debe aparecer en "Agregar desc." y el descuento nuevo debe pedir cargar todas las unidades. |

## 6. Resultado obtenido y estado de los casos de prueba

CP-507 a CP-519 quedan aprobados a partir de la fase verde 19.

## 7. Próximo paso

Paso 15, el último del plan. Incluye las herramientas (el admin, los datos de ejemplo, volver a marcar los expirables en `poblar_inventario`) y la tarea diaria, que quita los lotes vencidos y actualiza los estados, solo de los descuentos que no están dados de baja (D-269).
