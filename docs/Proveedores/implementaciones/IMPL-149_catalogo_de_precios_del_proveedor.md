# IMPL-149: El catálogo de precios del proveedor (paso 4)

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores (lectura y procesamiento del catálogo; ventanas del alta y la modificación; tareas) |
| **Tipo de cambio** | Pruebas nuevas, fases rojas (en el proyecto y en una copia), implementación (fase verde), ajuste de lo esperado en otras pruebas, verificación por mutación y pruebas agregadas por la mutación |
| **Aprobado por** | Autor del proyecto (14/11/2026): las decisiones D-825 a D-845, las pruebas, la implementación (con la carpeta de temporales y la referencia firmada de 5 horas, el aviso del rechazo solo en la modificación, el nombre `responsable` y las funciones auxiliares de D-844), las pruebas agregadas por la mutación y dejar sin prueba C15, T13 y T15 |
| **Decisiones** | D-825 a D-845 (en [PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)) |
| **Pruebas** | CP-1485 a CP-1503 y CP-1518 (en [PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)); CP-1504 a CP-1517 (en [PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)); los ajustes de CP-1460 y CP-1469 |
| **Documentación** | CU-27, CU-28, CU-29; CO-32, CO-34; RF-08, RF-09; RNF-12 |
| **Registros** | [Fase roja 7](../pruebas/Pruebas_FRoja_Proveedores_7.md), [fase roja 8](../pruebas/Pruebas_FRoja_Proveedores_8.md), [fase verde 5](../pruebas/Pruebas_FVerde_Proveedores_5.md), [mutación 4](../pruebas/Pruebas_Mutacion_Proveedores_4.md) |

---

## 1. Qué se resolvió

- **La lectura del catálogo** (CU-27 paso 2): solo .xlsx o .csv, hasta 5 MB. Las columnas se reconocen por su título en la fila 1 (Codigo o Codigo del producto, Nombre o Nombre del producto, Precio o Precio unitario), sin distinguir mayúsculas ni tildes; el .csv puede separarse con punto y coma o coma, en UTF-8 o Windows-1252. Cada fila se controla (código obligatorio de hasta 20, nombre de hasta 50, precio de 0 a 99.999.999,99 con dos decimales, códigos sin repetir). Si el archivo no sirve, se rechaza con el total de problemas y los primeros diez.
- **El procesamiento** (CU-27 pasos 3 a 5, RF-08): el catálogo del proveedor queda como el archivo (agrega, actualiza y quita productos); el archivo se guarda con su nombre, su huella y la fecha como el más reciente; se anuncia &quot;Actualización de catálogo&quot;. Un catálogo con el mismo contenido no cambia nada ni se anuncia. No toca el inventario.
- **El alta y la modificación con el catálogo** (CU-28, CU-29): el recuadro para arrastrar o elegir el archivo (opcional, uno solo); el primer Aceptar lo lee y la confirmación muestra el resumen (&quot;Catálogo X: 4 productos (2 nuevos, 1 con el precio cambiado, 1 que ya no está).&quot;); el archivo espera en una carpeta de temporales, con una referencia firmada que vence a las 5 horas, y se borra al aceptar o cancelar. La modificación muestra el catálogo actual.
- **El rechazo**: en el alta se informa solo en la ventana; en la modificación, además, se avisa al gerente por el sistema y por correo, con el nombre actual del proveedor.
- **La limpieza**: una tarea diaria, a las 00:00, borra los temporales de más de un día.

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/catalogo.py` (nuevo) | `leer_catalogo` y sus funciones de apoyo. |
| `apps/proveedores/models.py` | `Proveedor.resumen_catalogo` y `cargar_catalogo`; `crear` y `modificar` reciben el archivo y el `responsable` y cargan el catálogo en la misma operación; `detalle_de_la_actualizacion`. Sin migración. |
| `apps/proveedores/tasks.py` (nuevo) | `enviar_correo_de_rechazo` y `limpiar_temporales` (tareas de Celery) y `avisar_rechazo_del_catalogo`. |
| `apps/proveedores/forms.py` | Los campos `archivo_excel` y `catalogo_temporal`, con su control; `ruta_del_temporal`, `SAL_DEL_TEMPORAL` y `NO_DISPONIBLE`. |
| `apps/proveedores/views/proveedores.py` | El alta y la modificación con el archivo; `guardar_temporal`, `borrar_temporal`, `avisar_rechazo`, `resumen_del_catalogo`, `confirmacion` y `limpiar_formulario`. |
| `apps/proveedores/templates/proveedores/partials/_modal_proveedor.html`, `proveedores.html` | El recuadro del catálogo y el catálogo actual; el formulario envía archivos. |
| `static/js/catalogo.js` (nuevo), `static/css/proveedores.css` | Los cuatro estados del recuadro (vacío, arrastrando, cargado con la X, con error). |
| `requirements.txt`, `config/settings/base.py` (los editó el autor) | `openpyxl==3.1.5`; `MEDIA_ROOT` (configurable en el `.env`) y la tarea `limpiar-catalogos-temporales` a las 00:00. |
| Pruebas | `test_catalogo.py` y `test_vistas_catalogo.py` (nuevos), con `catalogos.py`, que arma los archivos; ajustes en `test_vistas_abm.py` (CP-1460, CP-1469). |
| Documentos | `PRUEBAS_proveedores_modelos.md`, `PRUEBAS_proveedores_pantallas.md`, los registros del paso, este IMPL y, fuera del proyecto, `Cambios_pendiente_documentacion2.md` (sección 1.7) y `Guia_de_despliegue.md`. |

## 3. Problemas y errores

- **`ejecutar_operacion` ya tiene un dato `usuario`**: pasarle `usuario=` a `crear` daba &quot;multiple values for argument&quot;. El autor eligió llamarlo `responsable`.
- **El mismo catálogo con otra huella**: Excel (y openpyxl) guardan la fecha dentro del archivo, así que el mismo catálogo guardado de nuevo tiene otra huella. &quot;Sin cambios&quot; se decide por el contenido (corrección de D-831 aprobada por el autor); la huella se sigue guardando.
- **El archivo entre la ventana y la confirmación**: el autor eligió la carpeta de temporales con una referencia firmada (5 horas), y aceptó que, al cancelar o con otro dato inválido, haya que volver a elegir el archivo.
- **El aviso del rechazo en el alta**: el proveedor todavía no existe y su nombre puede no ser válido; el autor decidió avisar al gerente solo en la modificación (D-842).
- **La sesión vence a las 2 horas** en las pruebas que mueven el reloj 5 horas: se vuelve a iniciar en cada momento.
- **La mutación** dejó 25 sobrevivientes; el autor aprobó las pruebas de D-845, que detectan 22 (con T06, que necesitó verificar el log).

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 7 (en el proyecto) | `test_catalogo.py` no carga (falta `catalogo.py`); de las 16 de las ventanas, 14 fallan por lo que falta. |
| Fase roja 8 (en una copia, con las piezas vacías) | 49 de 52 fallan por su regla; las 3 que pasan son de &quot;no ocurre&quot;. |
| Fase verde 5: proveedores (en el proyecto) | 284 pasan, 2 fallan (CP-1443 y CP-1444, esperado). |
| Fase verde 5: suite completa (en el proyecto) | **3094 pasan, 4 fallan (CP-1443, CP-1444, CP-1148 y CP-1149, esperado), 6 omitidas.** |
| Mutación 4 | 116 de 119 detectados; C15 equivalente, T13 y T15 sin prueba por decisión del autor. Los 34 casos con un mutante propio. |
| Con las pruebas de D-845: proveedores (en el proyecto) | 295 pasan, 2 fallan (CP-1443 y CP-1444, esperado). |
| RNF-12 | Un catálogo de 1000 productos se procesa en menos de 2 segundos (CP-1501). |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Pautas de seguridad | Las vistas usan solo `cleaned_data`; el permiso se controla en el servidor; el archivo se valida en el servidor aunque el navegador ya lo controle; el temporal tiene un nombre al azar, la referencia va firmada y vence, y el nombre se controla para no salir de la carpeta (CP-1512); la carpeta de los archivos no se publica. |

## 5. Pendiente

- Verificación manual del autor en el navegador: los estados del recuadro (arrastrar, elegir, quitar, error), el resumen de la confirmación y el catálogo actual en la modificación.
- Al desplegar: crear la carpeta `/srv/gestiongama/media`, agregar `MEDIA_ROOT` al `.env`, instalar las dependencias y aplicar las migraciones (en la guía de despliegue).
- Paso 5: los catálogos que llegan por correo, que usan `leer_catalogo`, `cargar_catalogo` y `avisar_rechazo_del_catalogo`.
