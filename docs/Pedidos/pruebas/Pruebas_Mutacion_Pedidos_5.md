# Pruebas — Mutación 5 — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | Confirmar la llegada (D-1018 a D-1021): las vistas `confirmar_llegada` y `aplicar_llegada`, la ventana y el botón de la tabla |
| **Pruebas** | Para cada mutante: `apps/pedidos/tests/test_vistas_llegada.py` y CP-112 de `apps/inventario/tests/test_models.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_4.md](Pruebas_Mutacion_Pedidos_4.md) |
| **Implementación** | [IMPL-177](../implementaciones/IMPL-177_confirmar_llegada.md) |
| **Método** | 20 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**19 de 20 detectados.** Sobrevive uno, aceptado por el autor (respuesta 625).

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| V01 | la ventana sin controlar el permiso | `llegada.py` | Detectado (CP-1908) |
| V02 | confirmar sin controlar el permiso | `llegada.py` | Detectado (CP-1908) |
| V03 | la ventana de un pedido que ya no está pendiente | `llegada.py` | Detectado (CP-1908) |
| V04 | las cargas de lotes por nombre y no en el orden del pedido | `llegada.py` | Detectado (CP-1905, CP-1910) |
| V05 | la ventana muestra los productos por nombre | `llegada.py` | Detectado (CP-1902) |
| V06 | las cargas de lotes no se encadenan | `llegada.py` | Detectado (CP-1905, CP-1910) |
| V07 | sin el aviso de lo que queda por cargar | `llegada.py` | Detectado (CP-1906) |
| V08 | la cadena empieza por el último producto | `llegada.py` | Detectado (CP-1905, CP-1910) |
| V09 | el anuncio sin el proveedor ni los productos | `llegada.py` | Detectado (CP-1904) |
| V10 | otro mensaje de la falla | `llegada.py` | Detectado (CP-1909) |
| V11 | el mensaje de éxito sin el código | `llegada.py` | Detectado (CP-1904, CP-1905, CP-1906, CP-1910) |
| V12 | el producto sin releer después de recibir | `llegada.py` | Detectado (CP-112, CP-1905, CP-1906, CP-1910) |
| V13 | sin llevar a la carga de lotes | `llegada.py` | Detectado (CP-112, CP-1905, CP-1910) |
| V14 | los avisos de lo que queda por cargar en orden inverso | `llegada.py` | Sobrevive; aceptado por el autor (625 b): el orden de los avisos de lo que queda por cargar no importa. CP-1906 verifica que estén los dos, no su orden. |
| V15 | la falla inesperada no recarga la pantalla | `llegada.py` | Detectado (CP-1909) |
| T01 | otra cantidad en la ventana | `_modal_confirmar_llegada.html` | Detectado (CP-1902) |
| T02 | Cancelar no cierra la ventana | `_modal_confirmar_llegada.html` | Detectado (CP-1907) |
| T03 | Confirmar llegada abre la ventana del pedido | `_tabla_pedidos.html` | Detectado (CP-1903, CP-1910) |
| T04 | la pregunta sin el proveedor | `_modal_confirmar_llegada.html` | Detectado (CP-1902) |
| T05 | Confirmar vuelve a pedir la ventana | `_modal_confirmar_llegada.html` | Detectado (CP-1902, CP-1910) |
