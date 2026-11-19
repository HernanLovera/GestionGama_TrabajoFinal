# IMPL-169: el cierre y la comparación de las respuestas (paso 9)

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Módulo** | Gestión de proveedores |
| **Tipo de cambio** | Paso 9 del plan del módulo: decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (19/11/2026): las reglas (respuestas 475 a 495), los documentos, las pruebas, la implementación, la migración con respaldo, y el mensaje de una falla al finalizar sin el caso del límite de la mutación (respuesta 496) |
| **Decisiones** | D-975 a D-980 ([PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)); D-981 a D-984 ([PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)); cambian D-774, D-783, D-885, D-886 y D-898 |
| **Pruebas** | CP-1794 a CP-1804 (`test_models.py`, sección 21), CP-1805 a CP-1813 (`test_vistas_consultas.py`, secciones 47 a 50); adaptados CP-1418, CP-1581 y la hora de las pruebas de la pestaña |
| **Documentación** | CU-34, RF-07 |

---

## 1. Qué se resolvió

- **El estado "Respondida"** (migración `proveedores/0008`): una consulta cerrada con al menos una oferta, que espera que el usuario la finalice. Cuenta como pendiente para la baja de sus proveedores y de sus productos.
- **El cierre**: cuando responde el último proveedor al que le llegó el correo, o a las 48 horas (una tarea cada hora en punto, `cerrar-consultas-vencidas`, y la pestaña y el análisis al abrirse). Con ofertas queda Respondida; sin ninguna, Finalizada. Se anuncia "Respuestas de consulta listas" y se le manda un correo a quien hizo la consulta (a una automática, al gerente), con la mejor oferta y, si hubo, los proveedores a los que no se les pudo enviar el correo. Con la consulta bloqueada: se cierra una sola vez.
- **El análisis** ("Ver" en la pestaña): las ofertas ordenadas por la cantidad de productos disponibles, el precio total y el nombre, la mejor marcada, con el detalle de cada producto; los sin oferta, los que no respondieron y aquellos a los que no se les pudo enviar el correo.
- **Finalizar** (con el permiso de realizar consultas): una confirmación, la consulta pasa a Finalizada, se anuncia y se recarga con el mensaje; una falla inesperada no cambia nada, se informa ("No se pudo finalizar la consulta.") y se anuncia como falla.
- **"Realizar pedido" (CU-101) y la consulta automática (CU-102)** quedan para el módulo de pedidos; el paso 10 se pospuso hasta entonces.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/proveedores/models.py` | El estado Respondida; `analisis`, `cerrar`, `cerrar_vencidas` y `finalizar`; `consultas_pendientes` con las respondidas; `responder` cierra la consulta. |
| `apps/proveedores/migrations/0008_consulta_respondida.py` | Nueva: el estado Respondida en la regla de la base. |
| `apps/proveedores/servicios.py` | `producto_en_consulta_pendiente` con las respondidas. |
| `apps/proveedores/tasks.py` | `cerrar_consultas_vencidas` y `enviar_correo_de_respuestas`. |
| `apps/proveedores/views/consultas.py` | La pestaña cierra las vencidas; `respuestas_consulta`, `finalizar_consulta` y `aplicar_finalizar_consulta`. |
| `apps/proveedores/urls.py` | Las tres direcciones. |
| `apps/proveedores/templates/proveedores/partials/_modal_respuestas_consulta.html` | Nueva: el análisis. |
| `apps/proveedores/templates/proveedores/partials/_tabla_consultas.html` | La etiqueta Respondida y el botón "Ver". |
| `static/css/proveedores.css` | Las etiquetas, el detalle desplegable y las líneas del análisis. |
| `config/settings/base.py` | La tarea `cerrar-consultas-vencidas`, cada hora en punto (la agregó el autor). |
| `apps/proveedores/tests/` | `test_models.py`, `test_tablas.py` y `test_vistas_consultas.py`. |
| Documentos | D-975 a D-984, las secciones 21 (modelo) y 47 a 50 (pantallas), los cambios al TF (también en `Extras/Cambios_pendientes_documentacion3.md`, 1.7) y CP-1812 en `Extras/Casos_recorrido_por_CU.md`. |

## 3. Registros

- [Pruebas_FRoja_Proveedores_25.md](../pruebas/Pruebas_FRoja_Proveedores_25.md): 27 fallan o dan error y 632 pasan.
- [Pruebas_FVerde_Proveedores_19.md](../pruebas/Pruebas_FVerde_Proveedores_19.md): la suite completa, 3511 pasan, ninguna falla, 7 omitidas.
- [Pruebas_Mutacion_Proveedores_18.md](../pruebas/Pruebas_Mutacion_Proveedores_18.md): 24 de 25 detectados; C03 (cerrar a la hora justa) sobrevive por decisión del autor.
- Después de la fase verde se agregó, con su caso (CP-1813, que falló antes del cambio y pasa después), el manejo de una falla inesperada al finalizar (respuesta 496): las 40 pruebas de la pestaña y los hooks pasan.

## 4. Problemas y cambios durante el trabajo

- **La copia del proyecto** tenía el `base.py` anterior (sin la tarea nueva): la prueba de la tarea programada fallaba solo en la copia; se sincronizó.
- **Al revisar el sistema antes de los casos** se vieron tres pruebas que cambiaban (CP-1418 usaba "Respondida" como estado inválido, la pestaña cerraría solas las consultas de sus pruebas, el filtro) y se adaptaron en los documentos y las pruebas aprobados.

## 5. En el servidor

`migrate` aplica la `0008` (después de la `0006` y la `0007`); `base.py` tiene que tener la tarea `cerrar-consultas-vencidas`, y hay que reiniciar `gama-beat` y `gama-celery` para que la tome.

## 6. Pendiente

- Revisar en el navegador el análisis (el detalle desplegable de cada oferta) y probar el correo real de las respuestas listas.
- El paso 11 (ver una consulta y los pendientes del proveedor) y el 13 (admin y `poblar_proveedores`); el 10 espera al módulo de pedidos.
