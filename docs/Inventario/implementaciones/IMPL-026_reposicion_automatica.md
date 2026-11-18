# IMPL-026: reposición automática

| | |
|---|---|
| **Fecha** | 14/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Pruebas reescritas y nuevas, e implementación del disparo de la reposición automática |
| **Aprobado por** | Autor del proyecto (14/10/2026) |
| **Decisiones** | D-41, D-47, D-48, D-53, D-70 |
| **Pruebas** | CP-96 a CP-99 (reescritos), CP-125 (nuevo) |
| **Documentación** | RF-03 (versión corregida), CU-25, CU-26, CU-35, DEP-05 |

---

## 1. Problema y acuerdos

Inventario no iniciaba nunca la reposición automática: no importaba la función de contacto con proveedores (DEP-05), y CP-96 a CP-99 fallaban por eso. Esas pruebas además estaban desactualizadas respecto de D-70: suponían que la reposición dependía de `descontar_stock()` y que, si fallaba, se deshacía el fraccionamiento.

| Tema | Decisión |
|---|---|
| Cuándo se inicia | Cuando el stock de un empaquetado **activo disminuye** y queda **por debajo del umbral**, sea cual sea la operación (RF-03: "si la disminución ocurrió por fraccionamiento o por venta"). |
| Excepciones | Alta (no hay stock anterior), modificación del umbral y cambio de fórmula (el stock no disminuye), y modificación manual del stock (`modificar()` la excluye explícitamente, D-47). |
| Momento del aviso | Recién cuando la operación queda confirmada (`transaction.on_commit`). Si la operación falla y se deshace, no se avisa. |
| Falla del aviso | No deshace la operación ni le llega a quien la hizo (`robust=True`: Django la registra en el log). Las notificaciones las maneja proveedores (D-70). |
| Condiciones propias | No repetirla, no iniciarla si hay un pedido pendiente: las revisa proveedores (D-53). |
| Redacción | `ProductoEmpaquetado` escrito explícitamente al leer el stock anterior (en lugar de `type(self)`), a pedido del autor; se mantiene `.first()`. |

---

## 2. Pruebas

| CP | Cambio |
|---|---|
| CP-96 | Fraccionar dejando el paquete bajo el umbral inicia la reposición **una vez y recién al confirmar** (antes de confirmar, no se llamó). |
| CP-97 | Igual que antes (queda igual al umbral, o por encima: no inicia), ahora con `fraccionar()`. |
| CP-98 | Ampliado de 2 a 4 casos: alta, modificar umbral, modificar stock a mano y cambiar la fórmula con el producto ya bajo el umbral. Ninguno la inicia. |
| CP-99 | **Reescrito:** si la reposición falla, el fraccionamiento se mantiene (stock 5 y 3500) y el error no llega a quien fracciona. |
| CP-125 | **Nuevo:** si la operación falla y se deshace (falla de descuentos al fraccionar), no se inicia la reposición. |

Las pruebas usan el fixture `django_capture_on_commit_callbacks(execute=True)` de pytest-django para ejecutar los avisos "al confirmar". En el documento de pruebas se reescribieron los casos y se actualizaron D-41 y D-47 para que remitan a D-70.

---

## 3. Implementación (`apps/inventario/models.py`)

| Cambio | Detalle |
|---|---|
| Import | `iniciar_reposicion_automatica` (DEP-05). |
| `ProductoEmpaquetado.save(*args, iniciar_reposicion=True, **kwargs)` | Lee de la base el stock anterior (si el producto ya existe). Después de guardar y propagar, si `iniciar_reposicion`, el producto está activo, hay stock anterior, el stock disminuyó y quedó bajo el umbral, registra el aviso a proveedores con `transaction.on_commit(..., robust=True)`. |
| `ProductoEmpaquetado.modificar()` | Guarda con `iniciar_reposicion=False` (D-47). |

---

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja ([Pruebas_FRoja_Inventario_16](../pruebas/Pruebas_FRoja_Inventario_16.md)), con la función importada pero sin la lógica | CP-96 y CP-99 fallaron por su regla ("se llamó 0 veces"). CP-97, CP-98 y CP-125 pasaron, porque verifican que **no** se inicie. |
| Fase verde 15 ([Pruebas_FVerde_Inventario_15](../pruebas/Pruebas_FVerde_Inventario_15.md)), con la implementación | **278 pasan**, 5 fallan (carga de lotes por aumentos manuales), 11 omitidas. Solo cambiaron CP-96 y CP-99. |
| Mutaciones en la copia del proyecto (para verificar las pruebas que pasaban sin la lógica) | Las seis se detectaron, cada una por la prueba que corresponde (tabla de abajo). |
| `ruff check apps/inventario/models.py` | Sin observaciones. |

| Mutación | Detectada por |
|---|---|
| Sin comparar con el stock anterior | CP-98 (modificar umbral, cambiar fórmula) |
| `modificar()` no excluye la reposición | CP-98 (modificar stock, cambiar fórmula) |
| Aviso inmediato, sin esperar la confirmación | CP-96, CP-99, CP-125 |
| Aviso no robusto (la falla interrumpe) | CP-99 |
| Stock igual al umbral cuenta como bajo | CP-97 (caso 30) |
| El alta cuenta como disminución | CP-98 (alta) |

---

## 5. Problemas encontrados

Ninguno en la implementación. Al escribir CP-125, un salto de línea con `\` se perdió y se reescribió con un `with` entre paréntesis.

---

## 6. Próximo paso

Replantear la carga de lotes por aumentos manuales de stock (CP-103 a CP-105), con decisión del autor. Es lo único que falta del modelo de inventario.
