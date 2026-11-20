# Pruebas — Mutación 9 — Pedidos

| | |
|---|---|
| **Fecha** | 20/11/2026 |
| **Alcance** | Paso 10b, el pedido automático (D-1040, D-1041): el pedido sin usuario, la tarea `realizar_pedido_automatico` y el cierre de la consulta automática |
| **Pruebas** | Para cada mutante: `TestElPedidoAutomatico` y `TestRealizarDesdeUnaConsulta` (`apps/pedidos/tests/test_models.py`), `apps/pedidos/tests/test_vistas_pedido_automatico.py` y `TestElCierreDeLaConsultaAutomatica` (`apps/proveedores/tests/test_models.py`) |
| **Ejecución anterior** | [Pruebas_Mutacion_Pedidos_8.md](Pruebas_Mutacion_Pedidos_8.md) |
| **Implementación** | [IMPL-182](../implementaciones/IMPL-182_pedido_automatico.md) |
| **Método** | 12 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**11 de 12 detectados.** C04 (el aviso de que la reposición no se concretó, también al cerrarse una consulta manual sin ofertas) sobrevive: ninguna prueba cierra una consulta manual sin ofertas; el autor decidió no agregar el caso (respuesta 679).

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| A01 | el pedido sin usuario no queda automático | `models.py` | Detectado (CP-1948, CP-1949, CP-1950, CP-1951, CP-1954) |
| A02 | la tarea le pide a la peor oferta | `tasks.py` | Detectado (CP-1949, CP-1950, CP-1951, CP-1954) |
| A03 | la tarea con un usuario cualquiera | `tasks.py` | Detectado (CP-1951, CP-1954) |
| A04 | la falla del correo se anuncia como éxito | `tasks.py` | Detectado (CP-1950) |
| A05 | la falla sin anunciar | `tasks.py` | Detectado (CP-1950) |
| A06 | el anuncio del pedido sin la consulta | `tasks.py` | Detectado (CP-1949, CP-1951, CP-1954) |
| A07 | el anuncio del pedido sin los productos | `tasks.py` | Detectado (CP-1949, CP-1951, CP-1954) |
| C01 | el cierre no pide el pedido automático | `models.py` | Detectado (CP-1951, CP-1954) |
| C02 | también una consulta manual pide sola | `models.py` | Detectado (CP-1953) |
| C03 | sin ofertas, sin aviso | `models.py` | Detectado (CP-1952) |
| C04 | el aviso sin ofertas también en una manual | `models.py` | Sobrevivió: sin caso, por decisión del autor (respuesta 679) |
| C05 | el aviso sin ofertas como éxito | `models.py` | Detectado (CP-1952) |
