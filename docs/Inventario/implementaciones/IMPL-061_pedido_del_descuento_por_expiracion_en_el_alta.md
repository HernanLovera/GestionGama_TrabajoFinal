# IMPL-061: pedido del descuento por expiración en el alta (DEP-07a)

| | |
|---|---|
| **Fecha** | 21/10/2026 |
| **Módulo** | Gestión de inventario (alta de producto: modelo y pantalla); descuentos (contrato de DEP-07a) |
| **Tipo de cambio** | Corrección de un punto de contacto: pruebas reescritas, fase roja (en una copia), implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (21/10/2026): enfoque, decisiones, pruebas e implementación |
| **Decisiones** | D-216 a D-218 (en [PRUEBAS_inventario_modelos.md](../pruebas/PRUEBAS_inventario_modelos.md) y [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md)); corrige D-48 |
| **Pruebas** | CP-100 a CP-102 (6 casos) y CP-111 (omitida), ahora en el documento de pantallas, sección 11.1 |
| **Documentación** | CU-01, CU-04, CU-90, CU-119; DEP-07a en [Dependencias_externas_inventario.md](../pruebas/Dependencias_externas_inventario.md); D-48, D-76 |

---

## 1. Qué se resolvió

Antes del paso 9 de descuentos (alta automática del descuento por expiración, CU-90), se corrigió cómo inventario pide ese descuento.

El contrato anterior de DEP-07a lo llamaba el modelo dentro de la transacción del alta y esperaba "el descuento creado, o `None` si el usuario canceló". En una aplicación web eso no puede ocurrir: los datos del descuento los escribe el usuario en otra ventana, que llega en otro pedido. Además, la función de descuentos todavía lanza `NotImplementedError` y, por D-48, una falla deshacía el alta, así que **en el sistema real no se podía dar de alta un producto expirable**.

## 2. Decisiones del autor

- **Ventanas encadenadas (opción A, D-216).** El alta del modelo registra el producto sin avisar a descuentos. Después de registrar un expirable, la pantalla del alta llama a `solicitar_descuento_expiracion(usuario, paquete)`:
  - si recibe una dirección, la respuesta lleva a la ventana del alta del descuento;
  - si recibe `None` (el usuario no tiene el permiso de crearlo, que decide descuentos), recarga como siempre.

  Inventario solo pasa el paquete. El descuento del fraccionado lo pide descuentos cuando termina la ventana del paquete; eso se hace en el paso 9.
- **Una falla de descuentos no deshace el alta (D-217, corrige D-48).** Se admite un producto expirable sin descuento: es lo que queda si el usuario cancela (CU-90) y lo que resuelve el alta manual (CU-119). Si DEP-07a falla, el producto queda registrado y la pantalla se recarga con el mensaje de éxito y un aviso: No se pudo solicitar el descuento por expiración de "X". Puede crearlo desde la pantalla de descuentos.
- **Pruebas movidas (D-218).** CP-100 a CP-102 y CP-111 pasan del documento del modelo al de pantallas, con el mismo número.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Pruebas | CP-100 a CP-102 reescritos para la pantalla del alta; CP-111 reescrito (omitido). Se quitó la simulación de DEP-07a en el modelo de inventario y en las fixtures de descuentos. Aprobadas por el autor. | [PRUEBAS_inventario_pantallas.md](../pruebas/PRUEBAS_inventario_pantallas.md), sección 11.1 |
| Fase roja | En una copia, sin cambiar el código, solo con el nombre de DEP-07a importado en la vista: **4 de los 7 casos nuevos fallan por su regla**. Además, 160 pruebas existentes fallan porque el modelo todavía avisa a descuentos. | [Pruebas_FRoja_Inventario_36.md](../pruebas/Pruebas_FRoja_Inventario_36.md) |
| Implementación | Verificada en una copia (996 pasan) y aprobada. | — |
| Fase verde | **996 pasan, 0 fallan, 9 omitidas.** | [Pruebas_FVerde_Inventario_37.md](../pruebas/Pruebas_FVerde_Inventario_37.md) |
| Mutación | 11 mutaciones, 11 detectadas (incluye las reglas de "no ocurre" de CP-101). | [Pruebas_Mutacion_Inventario_19.md](../pruebas/Pruebas_Mutacion_Inventario_19.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `ProductoEmpaquetado.crear()` ya no llama a `solicitar_descuento_expiracion`: registra el paquete y, si es fraccionable, su fraccionado. Se quitaron la importación y la variable `fraccionado`, que quedó sin uso. |
| `apps/inventario/views/productos.py` | `aplicar_agregar` guarda el paquete registrado. Si es expirable, después del mensaje de éxito pide la ventana a descuentos y responde con una redirección a ella (HTMX la sigue); sin ventana, recarga; si descuentos falla, agrega el aviso y recarga. |
| `apps/descuentos/servicios.py` | `solicitar_descuento_expiracion(usuario, producto)`: nuevo contrato en el docstring. Sigue lanzando `NotImplementedError` hasta el paso 9. |
| Pruebas | `apps/inventario/tests/test_vistas_alta_producto.py` (sección 11.1, nueva); `apps/inventario/tests/test_models.py` (sin la sección 17 y sin el simulador de DEP-07a); `apps/descuentos/tests/conftest.py` (sin el simulador de DEP-07a). |
| Documentación | D-48 corregida y D-216 a D-218 en los dos documentos de pruebas; fila de CU-01 en el §8 (cambios al TF) y CU-01 quitado de la fila "si un módulo falla, no se completa"; contrato de DEP-07a, D-48 y tabla de pruebas en `Dependencias_externas_inventario.md`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `makemigrations --check` | Sin migraciones. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **996 pasan, 0 fallan, 9 omitidas** (fase verde 37). |

## 6. Resultado obtenido y estado de los casos de prueba

CP-100 a CP-102, aprobados a partir de la fase verde 37. CP-111 queda pendiente: es la integración con el alta automática real.

## 7. Efecto en el sistema real y próximo paso

Desde ahora, el alta de un producto expirable funciona en el sistema real. Mientras descuentos no implemente DEP-07a, termina con el aviso de D-217.

El próximo paso es el paso 9 del plan de descuentos (CU-90). Del lado de descuentos incluye:

- DEP-07a real, con el permiso `descuentos.alta_descuento_expiracion`;
- la ventana del alta;
- cancelar;
- la cadena del paquete al fraccionado;
- los mensajes finales;
- la activación de CP-111.
