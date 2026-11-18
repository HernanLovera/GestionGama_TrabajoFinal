# IMPL-035: estilos de la cascada y del campo "Categoría padre", mensaje de éxito verde y nombre entre comillas

| | |
|---|---|
| **Fecha** | 17/10/2026 |
| **Módulo** | Gestión de inventario (pantallas); estilos compartidos |
| **Tipo de cambio** | Estilos (sin pruebas automáticas), ajuste de pruebas, fase roja e implementación (fase verde) |
| **Aprobado por** | Autor del proyecto (17/10/2026), a partir de capturas de la pantalla |
| **Pruebas** | CP-139 y CP-147 (ajustados): 8 casos |

---

## 1. Qué se resolvió

Correcciones que el autor pidió al revisar la pantalla:

| Pedido | Solución |
|---|---|
| El campo "Categoría padre" del modal de categorías no tenía el diseño del resto. Sus estilos no deben cruzarse con los de los demás campos. | Renglón propio debajo del nombre, etiqueta en mayúsculas chicas y desplegable con el estilo del campo del nombre. Todas las reglas cuelgan de `.clasificacion-alta .clasificacion-padre`, y el campo del nombre usa `.clasificacion-alta input`, así que no se cruzan. La opción vacía pasó de "---------" a "Ninguna (categoría raíz)". |
| El desplegable de categoría del filtro era muy largo, y los de subcategoría, al activarse, debían tener el mismo tamaño. | Los tres desplegables tienen el mismo ancho fijo (180 px). Los de subcategoría siguen encogidos (70 px) mientras no tienen opciones. |
| El mensaje de éxito se veía en letras blancas, sin formato. Debe verse en verde en todas las pantallas que muestren una confirmación. | La clase `modal-exito` existía en la plantilla, pero no tenía estilo. Ahora se define en `modales.css`, compartido por todas las pantallas: verde, con una franja a la izquierda y una tilde antes del texto, que la agrega el CSS. |
| El nombre de lo dado de alta debe ir entre comillas, en las cuatro clasificaciones. | Los mensajes de éxito del alta y de la baja nombran la clasificación entre comillas: Tamaño "Tamaño 1" registrado con éxito. |

El error por un nombre repetido ya se mostraba bien, según el autor, y no se cambió.

## 2. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Estilos | Aplicados con la aprobación del autor. Las pruebas automáticas no los verifican: se revisan en la pantalla. Las pruebas de clasificaciones siguieron pasando (79). | — |
| Pruebas | CP-139 y CP-147 verifican además el nombre entre comillas. Aprobado por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md) |
| Fase roja | En el proyecto: **los 8 casos fallan**, en la verificación de las comillas. | [Pruebas_FRoja_Inventario_22.md](../pruebas/Pruebas_FRoja_Inventario_22.md) |
| Fase verde | **444 pasan, 0 fallan, 12 omitidas.** | [Pruebas_FVerde_Inventario_23.md](../pruebas/Pruebas_FVerde_Inventario_23.md) |

No se hizo una verificación por mutación aparte: la implementación anterior era exactamente la regla rota (el mensaje sin comillas), y la fase roja ya mostró que los 8 casos la detectan.

## 3. Qué se cambió

| Archivo | Cambio |
|---|---|
| `static/css/temas.css` | Colores de los mensajes de éxito para los dos temas: `--exito-texto`, `--exito-bg` y `--exito-border`, junto a los de error. |
| `static/css/modales.css` | Estilo de `.modal-exito` (sección "Confirmaciones"). El formulario de alta de clasificaciones admite un segundo renglón, y se agregaron los estilos del campo "Categoría padre". |
| `static/css/inventario.css` | Ancho fijo de los desplegables de la cascada de categorías. |
| `apps/inventario/forms.py` | `CategoriaForm`: la opción vacía del padre dice "Ninguna (categoría raíz)". |
| `apps/inventario/views/clasificaciones.py` | El nombre va entre comillas en los dos mensajes de éxito. |
| `apps/inventario/tests/test_vistas_clasificaciones.py` | CP-139 y CP-147 verifican las comillas. |

## 4. Resultado obtenido y estado de los casos de prueba

Las columnas "Resultado obtenido" y "Estado de la prueba" de los dos documentos de pruebas se actualizaron a partir de la fase verde 23: 167 aprobados y 9 pendientes (integraciones con módulos todavía no implementados).

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `pytest --create-db` | **444 pasan, 0 fallan, 12 omitidas** (fase verde 23). |
| `ruff check` (archivos modificados) | Sin observaciones. |

## 6. Próximo paso

El error de los filtros que no muestran una clasificación nueva sin recargar la página (ya propuesto al autor), con el acuerdo del autor.
