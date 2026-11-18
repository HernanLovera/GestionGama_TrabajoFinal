# IMPL-082: armar y registrar la venta

| | |
|---|---|
| **Fecha** | 27/10/2026 al 28/10/2026 |
| **Módulo** | Gestión de ventas (modelo), con el reparto entre los descuentos del módulo de descuentos |
| **Tipo de cambio** | Paso 2 del plan del módulo: pruebas nuevas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (27/10/2026 y 28/10/2026): decisiones, pruebas, implementación y los cambios posteriores a la mutación |
| **Decisiones** | D-330 a D-332 y D-334 a D-339 (en [PRUEBAS_ventas_modelos.md](../pruebas/PRUEBAS_ventas_modelos.md)); D-333 (en [PRUEBAS_descuentos_modelos.md](../../Descuentos/pruebas/PRUEBAS_descuentos_modelos.md)) |
| **Pruebas** | CP-593 a CP-604 (descuentos, sección 24) y CP-605 a CP-628 (ventas, secciones 8 a 10) |
| **Documentación** | CU-76; CO-84 a CO-86 y el DSS de CU-76; RF-12; RNF-04; RNF-05 |

---

## 1. Qué se resolvió

Las dos operaciones del modelo que necesita la pantalla del registro de venta (paso 7), y la función de descuentos que reparte las unidades de un producto entre sus descuentos:

- **Armar la venta** con lo cargado, sin guardar nada, para mostrar el comprobante cada vez que cambia lo cargado.
- **Registrar la venta** una vez confirmado el cobro: en una sola transacción, con los productos bloqueados, se vuelve a armar con lo que hay en la base en ese momento y se compara con lo mostrado; si coincide, se guarda, se descuenta el stock (y los lotes) y se calcula la ganancia o la pérdida.

Además se borró el código anterior que no funcionaba con el modelo actual.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-330 | Se borran `mejor_descuento`, `descontar_de_lotes` y `limpiar_descuentos_de`, y el código anterior de ventas (`views.py`, `urls.py`, plantillas). Nada se implementa a partir del código anterior. |
| D-331 | `Venta.armar(cargas, fecha)`: suma los códigos repetidos, controla cada producto, informa todos los errores juntos y no guarda nada. Devuelve la venta y sus items. |
| D-332 | `Venta.registrar(usuario, items, metodo_de_pago, comentario, fecha_hora)`: una transacción con `select_for_update`. |
| D-333 | Reparto entre los descuentos: con el mismo porcentaje predomina la expiración; entre plazos empatados, el creado primero. |
| D-334 | Al confirmar se compara toda la venta, incluida la copia de los datos del producto; si cambió, error con el código `venta_cambiada`. |
| D-335 | Un producto con precio de venta 0 se rechaza. |
| D-336 | Armar y registrar eliminan primero los lotes vencidos (la tarea diaria puede no haber corrido). |
| D-337 | El costo se redondea una sola vez, al final. |
| D-338 | Dos pruebas de registros simultáneos. |
| D-339 | `registrar` no repite los controles que ya hace la validación del modelo; se agrega CP-628 (redondeo en el medio). |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja en el proyecto | Ventas: las 50 fallan (`armar` no existe). Descuentos: el archivo no llega a ejecutarse (`repartir_en_descuentos` no existe). | [Pruebas_FRoja_Ventas_5.md](../pruebas/Pruebas_FRoja_Ventas_5.md), [Pruebas_FRoja_Descuentos_23.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_23.md) |
| Fase roja en una copia con un esqueleto | Las 69 nuevas fallan (`NotImplementedError`); las 28 anteriores del archivo de servicios pasan. | [Pruebas_FRoja_Ventas_6.md](../pruebas/Pruebas_FRoja_Ventas_6.md), [Pruebas_FRoja_Descuentos_23.md](../../Descuentos/pruebas/Pruebas_FRoja_Descuentos_23.md) |
| Implementación | Verificada en una copia (1627 pasan) y aprobada. | — |
| Fase verde | **1627 pasan, 0 fallan, 7 omitidas.** | [Pruebas_FVerde_Ventas_3.md](../pruebas/Pruebas_FVerde_Ventas_3.md), [Pruebas_FVerde_Descuentos_22.md](../../Descuentos/pruebas/Pruebas_FVerde_Descuentos_22.md) |
| Mutación | Descuentos: 12 de 12 detectadas. Ventas: 29 de 33; sobreviven V13 y V14 (redondeo del item, sin caso que lo ejercite) y G01 y G02 (controles repetidos, equivalentes). | [Pruebas_Mutacion_Descuentos_22.md](../../Descuentos/pruebas/Pruebas_Mutacion_Descuentos_22.md), [Pruebas_Mutacion_Ventas_3.md](../pruebas/Pruebas_Mutacion_Ventas_3.md) |
| Fase roja de CP-628 | Pasa con el código correcto y falla con V13 y con V14. | [Pruebas_FRoja_Ventas_7.md](../pruebas/Pruebas_FRoja_Ventas_7.md) |
| Fase verde, con CP-628 y sin los controles repetidos | **1628 pasan, 0 fallan, 7 omitidas.** | [Pruebas_FVerde_Ventas_4.md](../pruebas/Pruebas_FVerde_Ventas_4.md) |
| Mutación | **43 de 43 detectadas.** | [Pruebas_Mutacion_Ventas_4.md](../pruebas/Pruebas_Mutacion_Ventas_4.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/descuentos/servicios.py` | Se borraron `mejor_descuento`, `descontar_de_lotes` y `limpiar_descuentos_de`, y el comentario que las señalaba como código anterior. Nueva sección "Puntos de contacto con ventas" con `repartir_en_descuentos(producto, cantidad, fecha)`: el mejor descuento por plazo que se aplica en la fecha (el creado primero entre los empatados) y el descuento por expiración evaluado con los lotes que vencen dentro de la anticipación; devuelve como mucho dos partes, la de mayor porcentaje primero. |
| `apps/ventas/models.py` | `Venta.armar` y `Venta.registrar`. Importa `repartir_en_descuentos` y `DescPorExpiracion` (para eliminar los lotes vencidos con la misma operación que la tarea diaria). Los datos que se comparan al confirmar están escritos dentro de `registrar`, sin elementos nuevos en el módulo. |
| `apps/ventas/views.py`, `apps/ventas/urls.py`, `apps/ventas/templates/` | Borrados. No los usaba nada: la URL y el enlace del menú ya estaban comentados. |
| Pruebas | `apps/ventas/tests/test_registro.py` (nuevo: secciones 8 a 10) y `apps/descuentos/tests/test_servicios.py` (clase nueva `TestRepartirEnDescuentos`). |

Sin cambios en la base de datos: no hay migraciones.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest --create-db` | **1628 pasan, 0 fallan, 7 omitidas.** Cobertura de `apps/descuentos/servicios.py`: 100 %; de `apps/ventas/models.py`: 98 % (solo los `__str__`). |
| Base real | No aplica: no hay migraciones. |
| Verificación manual | No aplica: no cambia ninguna pantalla (la del registro de venta es el paso 7). |

## 6. Pendiente acordado

- Corrección aparte en descuentos: la carga de lotes (`asociar_lotes`) compara los lotes con el stock del producto sin bloquearlo; si se cargan lotes mientras se registra una venta del producto, los lotes podrían quedar sumando más que el stock. El autor decidió corregirlo al terminar este paso.
