# Pruebas — Mutación 6 — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | Confirmar el rechazo (D-1022 a D-1026): el formulario, las vistas `confirmar_rechazo` y `aplicar_rechazo`, la ventana y el botón de la tabla |
| **Pruebas** | Para cada mutante: `apps/pedidos/tests/test_vistas_rechazo.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_5.md](Pruebas_Mutacion_Pedidos_5.md) |
| **Implementación** | [IMPL-178](../implementaciones/IMPL-178_confirmar_rechazo.md) |
| **Método** | 26 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**26 de 26 detectados.** La primera corrida dejó F03 sobreviviente (el formulario sin quitar los espacios de la aclaración: el modelo también los quita); con la respuesta 635 del autor se agregó CP-1913 paso 4 y se volvió a correr: detectado.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| V01 | la ventana sin controlar el permiso | `rechazo.py` | Detectado (CP-1919) |
| V02 | rechazar sin controlar el permiso | `rechazo.py` | Detectado (CP-1919) |
| V03 | la ventana de un pedido que ya no está pendiente | `rechazo.py` | Detectado (CP-1919) |
| V04 | con un error, la ventana sin lo escrito | `rechazo.py` | Detectado (CP-1913, CP-1921) |
| V05 | el anuncio sin la razón | `rechazo.py` | Detectado (CP-1914) |
| V06 | sin la aclaración | `rechazo.py` | Detectado (CP-1914, CP-1921) |
| V07 | otro mensaje de la falla | `rechazo.py` | Detectado (CP-1920) |
| V08 | el mensaje de éxito sin el código | `rechazo.py` | Detectado (CP-1914, CP-1916, CP-1921) |
| V09 | bajo el umbral, con un margen de más | `rechazo.py` | Detectado (CP-1914, CP-1915, CP-1916, CP-1921) |
| V10 | siempre en singular | `rechazo.py` | Detectado (CP-1915) |
| V11 | el aviso para todos y no solo para el gerente | `rechazo.py` | Detectado (CP-1915) |
| V12 | el correo a cualquier usuario activo | `rechazo.py` | Detectado (CP-1915, CP-1916, CP-1917) |
| V13 | otro asunto del correo | `rechazo.py` | Detectado (CP-1915) |
| V14 | el correo sin la firma | `rechazo.py` | Detectado (CP-1915) |
| V15 | sin el aviso en pantalla si el correo falla | `rechazo.py` | Detectado (CP-1916) |
| V16 | la falla inesperada no recarga la pantalla | `rechazo.py` | Detectado (CP-1920) |
| V17 | el detalle del aviso sin el código del pedido | `rechazo.py` | Detectado (CP-1915, CP-1921) |
| F01 | la razón no es obligatoria | `forms.py` | Detectado (CP-1913) |
| F02 | la aclaración sin límite | `forms.py` | Detectado (CP-1913) |
| F03 | la aclaración con los espacios | `forms.py` | Detectado (CP-1913), con CP-1913 paso 4, agregado después de la primera corrida (respuesta 635) |
| T01 | el desplegable sin la opción vacía | `_modal_rechazar_pedido.html` | Detectado (CP-1911) |
| T02 | la razón elegida no queda marcada | `_modal_rechazar_pedido.html` | Detectado (CP-1913) |
| T03 | la aclaración escrita no se conserva | `_modal_rechazar_pedido.html` | Detectado (CP-1913) |
| T04 | Cancelar no cierra la ventana | `_modal_rechazar_pedido.html` | Detectado (CP-1918) |
| T05 | Rechazar pedido abre otra ventana | `_tabla_pedidos.html` | Detectado (CP-1912, CP-1921) |
| T06 | sin el contador | `_modal_rechazar_pedido.html` | Detectado (CP-1911) |
