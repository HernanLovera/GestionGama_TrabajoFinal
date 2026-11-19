# IMPL-165: el código del producto del proveedor en el catálogo

| | |
|---|---|
| **Fecha** | 18/11/2026 |
| **Módulo** | Gestión de proveedores |
| **Tipo de cambio** | Cambio pedido por el autor: decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (17 y 18/11/2026): las reglas (respuestas 373 a 399 y 401, 402), los casos (400), las pruebas y los casos existentes adaptados (403), la implementación (404), la migración con respaldo (405) y quitar el código repetido que encontró la mutación (406) |
| **Decisiones** | D-952 ([PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)), D-953 ([PRUEBAS_proveedores_pantallas.md](../pruebas/PRUEBAS_proveedores_pantallas.md)); deja sin efecto D-790 |
| **Pruebas** | CP-1710 a CP-1721, nuevos; los casos existentes adaptados al funcionamiento nuevo (lectura, carga, casilla, alta y modificación, ventana del catálogo y gráfico) |
| **Documentación** | CU-27, CU-28, CU-29, CU-36, RF-08, modelo relacional (`ItemCatalogoPrecios`) |

---

## 1. Qué se resolvió

- **Cada proveedor usa sus propios códigos.** El item del catálogo guarda el código del producto del proveedor (`cod_prod_prov`, hasta 50 caracteres, tal como viene) además del código del sistema (`cod_producto`), que puede quedar vacío.
- **La carga** compara el archivo con el catálogo guardado por el código del proveedor: actualiza el nombre y el precio de las filas que ya estaban, agrega las nuevas y conserva las que no vienen. Las filas idénticas se cargan una vez; las que repiten el código con otros datos, ninguna.
- **El código del sistema** se toma del producto activo del inventario con el mismo nombre, sin distinguir mayúsculas, tildes ni espacios de más. Queda vacío si no hay ninguno, si hay más de uno, si otra fila del catálogo tiene ese nombre o si ese producto ya está vinculado a otra fila. Una fila vinculada conserva su código. El inventario nunca cambia.
- **El aviso al gerente**, en cada carga mientras siga el problema: una notificación solo para él ("Catálogo con observaciones") y un correo ("Observaciones del catálogo de …"), con cada fila no cargada o sin código del sistema y su motivo.
- **Vale igual** para los catálogos que llegan por correo y para los que se suben en el alta o la modificación.
- **"Ver catálogo"** muestra el código del proveedor y el del sistema, ordenado por nombre.
- **La base**: único por (catálogo, código del proveedor) y por (catálogo, código del sistema) cuando no está vacío.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/proveedores/catalogo.py` | La lectura: el código del proveedor tal como viene, hasta 50; los repetidos ya no rechazan el archivo. |
| `apps/proveedores/models.py` | `ItemCatalogoPrecios` (`cod_prod_prov`, `cod_producto` opcional, restricciones); `resumen_catalogo` y `cargar_catalogo` con las reglas nuevas; el anuncio sin productos quitados. |
| `apps/proveedores/tasks.py` | `avisar_observaciones_del_catalogo` y la tarea `enviar_correo_de_observaciones`. |
| `apps/proveedores/views/proveedores.py` | La ventana ordenada por nombre; la confirmación sin productos quitados. |
| `apps/proveedores/templates/proveedores/partials/_modal_catalogo.html` | Las columnas de los dos códigos. |
| `apps/proveedores/migrations/0006_codigo_del_proveedor.py` | Nueva: vacía las tablas del módulo y cambia el item del catálogo. |
| `apps/proveedores/tests/` | CP-1710 a CP-1721 y los casos existentes adaptados (`conftest.py`, `test_tablas.py`, `test_catalogo.py`, `test_buzon.py`, `test_vistas_catalogo.py`, `test_vistas_ver_catalogo.py`, `test_vistas_grafico.py`). |
| Documentos de pruebas de proveedores | D-952, D-953, las secciones 17 (modelo) y 28 (pantallas) y los casos adaptados. |

## 3. Registros

- [Pruebas_FRoja_Proveedores_21.md](../pruebas/Pruebas_FRoja_Proveedores_21.md): 60 fallan y 447 pasan.
- [Pruebas_FVerde_Proveedores_15.md](../pruebas/Pruebas_FVerde_Proveedores_15.md): la suite completa, 3359 pasan, ninguna falla.
- [Pruebas_Mutacion_Proveedores_14.md](../pruebas/Pruebas_Mutacion_Proveedores_14.md): 22 de 23 detectados; L01 era equivalente y su código se quitó.

## 4. En el servidor

La migración `proveedores/0006` se aplica con el `migrate` de siempre y vacía los datos de proveedores. Los archivos de los catálogos que quedan en `/srv/gestiongama/media/catalogos` se borran a mano.

## 5. Pendiente

- En otro paso: al subir un catálogo a mano, si falta una columna, el sistema ofrecerá indicarla eligiéndola de los encabezados del archivo (respuesta 378), y se definirá cómo se muestran las observaciones en la ventana de la carga manual (398).
