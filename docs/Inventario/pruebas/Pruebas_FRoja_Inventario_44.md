# Pruebas — Fase roja 44 (TDD) — Inventario

| | |
|---|---|
| **Fecha** | 09/11/2026 |
| **Módulo** | Gestión de inventario: las modificaciones del producto bloquean el producto |
| **Pruebas** | `test_models.py` (sección 23: CP-1020 a CP-1026), `test_admin.py` (nuevo: CP-1027 y CP-1028), `test_vistas_modificar_producto.py` (sección 24: CP-1029) y `test_vistas_umbral.py` (sección 24: CP-1030) |
| **Documentos de pruebas** | [PRUEBAS_inventario_modelos.md](PRUEBAS_inventario_modelos.md) (D-530 a D-534) y [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (D-535) |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_44.md](Pruebas_FVerde_Inventario_44.md) |
| **Cambios en el proyecto** | Solo los casos y las pruebas, aprobados por el autor (09/11/2026). El código del sistema no cambia. |

---

## 1. Resultado

**18 pruebas: 17 fallan y 1 pasa.** Se ejecutaron en una copia del proyecto.

| Caso | Prueba | Resultado | Por qué falla |
|---|---|---|---|
| CP-1020 | La modificación usa el stock de la base | Falla | El stock vuelve a 10: se guarda el leído antes de la venta. |
| CP-1021 | No descuenta lotes si el stock subió | Falla | El stock queda en 8: se guarda el leído antes de que la orden vencida devolviera las 2 bolsas. |
| CP-1022 | La modificación espera a la venta | Falla | La modificación espera, pero después guarda el stock 10. |
| CP-1022 | La venta espera a la modificación | **Pasa** | Ver la sección 2. |
| CP-1023 | Empaquetado dado de baja mientras tanto | Falla | No se rechaza: la modificación lo reactiva. |
| CP-1024 | El umbral usa el stock de la base | Falla | El stock vuelve a 10. |
| CP-1024 | El umbral de un producto dado de baja | Falla | No se rechaza. |
| CP-1025 | El fraccionado usa el stock de la base | Falla | El fraccionado vuelve a 50 kg. |
| CP-1025 | El fraccionado dado de baja | Falla | No se rechaza. |
| CP-1026 | La fórmula espera a la venta | Falla | La fórmula espera, pero después guarda el stock 10. |
| CP-1026 | La fórmula espera a la baja | Falla | La fórmula reactiva la bolsa dada de baja. |
| CP-1027 | Admin: el empaquetado usa el stock de la base | Falla | El stock vuelve a 10. |
| CP-1027 | Admin: el fraccionado usa el stock de la base | Falla | El fraccionado vuelve a 50 kg. |
| CP-1028 | Admin: la modificación no reactiva un producto dado de baja | Falla | El admin guarda y reactiva el producto. |
| CP-1028 | Admin: un producto dado de baja solo se consulta | Falla | Su formulario tiene datos para modificar. |
| CP-1029 | Pantalla: el empaquetado se dio de baja | Falla | La modificación se hace y la pantalla se recarga. |
| CP-1029 | Pantalla: el fraccionado se dio de baja | Falla | La modificación se hace y la pantalla se recarga. |
| CP-1030 | Pantalla: el umbral de un producto dado de baja | Falla | El umbral se guarda y la pantalla sigue con la pregunta o la recarga, sin el formulario. |

## 2. La prueba que pasa

"La venta espera a la modificación" (CP-1022, paso 2) ya se cumplía. El guardado actual también deja el producto bloqueado hasta que termina la transacción de la modificación, así que una venta simultánea espera. Lo que fallaba era el otro sentido (paso 1): la modificación esperaba a la venta, pero después guardaba el stock viejo. La prueba queda, porque verifica que la corrección no rompa este sentido.

## 3. Ajustes durante la fase roja

- **El nombre del descuento:** la prueba lo buscaba por `nombre`, pero el campo es `nombre_desc`. Era un error de la prueba; se corrigió.
- **CP-1022:** la modificación cambiaba el nombre del producto, y entonces la venta del paso 2 se rechazaba con La venta cambió desde que se mostró: revísela y confírmela de nuevo. Eso es correcto, porque la venta compara el nombre con el que se le mostró al cajero (D-334). El caso estaba mal planteado: ahora cambia la cantidad de reposición, un dato que la venta no muestra. Se ajustaron el caso y la prueba.
- **CP-1029:** el empaquetado de prueba ya se llama "Caja de clavos 2 pulgadas", así que la modificación ahora lo cambia a "Caja de clavos 3 pulgadas".

Black y los demás hooks aceptan las pruebas.
