# IMPL-089: registrar una venta en efectivo

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas (modelo, vistas y plantillas) |
| **Tipo de cambio** | Paso 7 del plan del módulo: pruebas nuevas, fases rojas, implementación (fases verdes), migración de la base real y verificación por mutación |
| **Aprobado por** | Autor del proyecto (28/10/2026): decisiones, pruebas, implementación, los elementos nuevos de las vistas, la migración de la base real y los casos agregados después de la mutación |
| **Decisiones** | D-359 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-360 a D-365 (en [PRUEBAS_ventas_pantallas.md](../pruebas/PRUEBAS_ventas_pantallas.md)) |
| **Pruebas** | CP-685 a CP-688 (modelo, sección 14); CP-689 a CP-712 (pantallas, sección 7); CP-660 ajustado |
| **Documentación** | CU-76; RF-12; RF-14 |

---

## 1. Qué se resolvió

El botón "Registrar venta" abre la ventana del registro de una venta en efectivo:

- **Carga.** Cantidad (1 por defecto) y código, con "Agregar" o Enter, que es lo que hace el escáner. El mismo producto suma en su renglón. Quitar saca el producto completo. Mercado Pago aparece deshabilitado hasta el paso 8.
- **El servidor arma la venta en cada paso.** Lo cargado viaja oculto (solo códigos y cantidades) y los precios nunca vienen del navegador.
- **"Confirmar venta"** controla lo cargado, el método de pago y el comentario. Después muestra el resumen recalculado con la casilla "El cobro fue efectuado".
- **Confirmar el cobro** registra con `Venta.registrar`, lo anuncia y muestra "Venta VTA-… registrada con éxito." en la lista.
- **El comprobante va firmado por el servidor** y vence a la hora.
- **Clave de cobro.** La venta guarda una `clave_cobro`, que es la clave de idempotencia: si el mismo cobro llega dos veces (un doble clic), se registra una sola venta.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-359 | `Venta.clave_cobro`: UUID obligatorio y único. `registrar(…, clave_cobro=None)` devuelve la venta existente si la clave ya se usó. Cambia el modelo relacional. |
| D-360 | Permiso `ventas.registrar_venta`. Sin él no aparece el botón y todo informa que no tiene acceso. |
| D-361 | La ventana de dos columnas, como el HTML anterior. La venta en curso vive en la ventana. El escáner equivale a cargar el código con la cantidad del campo, también para fraccionados (cambia RF-14). |
| D-362 | Agregar suma; los errores dejan lo cargado igual; quitar saca el producto completo; lo cargado roto se descarta con aviso. |
| D-363 | "Confirmar venta" y la confirmación del cobro con la casilla, que también exige el servidor. El comprobante va firmado (`django.core.signing`) y vence a la hora. |
| D-364 | Registrar y anunciar. Qué pasa si la venta cambió, si falta stock o si llega el mismo cobro dos veces. |
| D-365 | Cancelar: con productos pregunta, sin productos cierra. Cargar, quitar y confirmar no modifican nada ni se anuncian. |

**En la revisión, el autor:**
- prefirió guardar la clave de idempotencia en la venta antes que en la sesión o en Redis, porque cierra también el caso de dos pedidos simultáneos;
- eligió usar plantillas nuevas en vez de restaurar las anteriores, que se borraron en el paso 2 (D-330);
- aprobó probar con un simulador la venta que cambió y ya no se puede armar (CP-712).

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Las 36 ejecuciones fallan: no existen la clave de cobro ni las direcciones del registro. CP-660 se ajustó para que el botón "Registrar venta" pida la ventana. | [Pruebas_FRoja_Ventas_15.md](../pruebas/Pruebas_FRoja_Ventas_15.md) |
| Implementación | Verificada en una copia (1759 pasan) y aprobada. Al verificarla se corrigió la prueba de CP-699 (la casilla). | — |
| Base real | Respaldo `respaldos/gamagestion_antes_clave_cobro_20261028.dump`. Se comprobó que no había ventas y se aplicó `ventas.0002_clave_cobro`: columna uuid obligatoria con índice único. | — |
| Fase verde | **1759 pasan, 0 fallan, 6 omitidas.** Cobertura de las vistas del registro: 93 %. | [Pruebas_FVerde_Ventas_12.md](../pruebas/Pruebas_FVerde_Ventas_12.md) |
| Mutación | 22 de 23; sobrevive T03 (la prueba del botón del cobro buscaba una palabra que también está en `hx-disabled-elt`). | [Pruebas_Mutacion_Ventas_12.md](../pruebas/Pruebas_Mutacion_Ventas_12.md) |
| Fase roja de los casos agregados | CP-699 ajustado y CP-709 a CP-712 para los caminos sin cubrir: cada prueba falla con su camino roto. | [Pruebas_FRoja_Ventas_16.md](../pruebas/Pruebas_FRoja_Ventas_16.md) |
| Fase verde | **1769 pasan, 0 fallan, 6 omitidas.** Cobertura de las vistas del registro: 100 %. | [Pruebas_FVerde_Ventas_13.md](../pruebas/Pruebas_FVerde_Ventas_13.md) |
| Mutación | **23 de 23 detectadas.** | [Pruebas_Mutacion_Ventas_13.md](../pruebas/Pruebas_Mutacion_Ventas_13.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/ventas/models.py` | `Venta.clave_cobro` (UUID único, generado si no se indica). `Venta.registrar` recibe `clave_cobro` y, después de bloquear los productos, devuelve la venta que ya tenga esa clave. |
| `apps/ventas/migrations/0002_clave_cobro.py` | Agrega la columna. Usa un valor por defecto, lo que sirve porque la tabla estaba vacía. Con ventas existentes, todas recibirían el mismo valor y la unicidad fallaría. |
| `apps/ventas/views/registro.py` (nuevo) | Las vistas `registrar_venta`, `agregar_producto`, `quitar_producto`, `confirmar_venta`, `volver_venta`, `cancelar_venta` y `cobrar_venta`. Los elementos aprobados por el autor: `leer_cargas`, `ventana_de_carga`, `ventana_de_confirmacion`, `sin_acceso`, `ROTO`, `FIRMA` y `CAMPOS`. |
| `apps/ventas/views/__init__.py`, `apps/ventas/urls.py` | Las vistas y las siete direcciones del registro (`/ventas/registrar/…`). |
| `apps/ventas/templates/ventas/partials/` | `_modal_registrar_venta.html`, `_modal_confirmar_venta.html` y `_modal_cancelar_venta.html` (nuevas, con los estilos que ya estaban en `modales.css`). |
| `apps/ventas/templates/ventas/ventas.html` | El botón "Registrar venta" abre la ventana (solo con el permiso). Se agregaron los mensajes arriba de la lista. |
| `apps/usuarios/servicios.py` | El permiso `ventas.registrar_venta`. |
| Pruebas | `apps/ventas/tests/test_registro.py` (clase `TestClaveDeCobro`) y `apps/ventas/tests/test_vistas_registro.py` (nuevo); CP-660 en `test_vistas_ventas.py`. |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1769 pasan, 0 fallan, 6 omitidas.** Cobertura de `registro.py`: 100 %. |
| Base real | Migrada (`ventas.0002_clave_cobro`), con respaldo previo. |
| Verificación manual | A cargo del autor: registrar una venta en efectivo desde la pantalla (cargar con Enter, sumar, quitar, cancelar, la casilla del cobro, el mensaje de éxito y la venta en la lista con "Ver productos"). Es la primera forma de cargar ventas reales en la base. |

## 6. Para tener en cuenta

- **Anuncio duplicado.** Si dos pedidos con la misma clave llegan exactamente al mismo tiempo, la venta se registra una sola vez, pero el anuncio "Registro de venta" podría aparecer dos veces. En el uso normal, el botón se deshabilita al primer clic.
- **Cambios a la documentación del TF:** RF-14 (al escanear un fraccionado no se pide la cantidad aparte), CU-76 pasos 9 y 10 (la casilla del cobro y el QR) y el atributo `clave_cobro` en Venta del modelo relacional.
