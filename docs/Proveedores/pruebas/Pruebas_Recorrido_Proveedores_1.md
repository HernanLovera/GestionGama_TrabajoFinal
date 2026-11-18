# Pruebas — Recorrido completo 1 — Proveedores

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Proveedores: el recorrido completo CP-1630 (D-907) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_grafico.py`, sección 27 (CP-1630) |
| **Documento de pruebas** | [PRUEBAS_proveedores_pantallas.md](PRUEBAS_proveedores_pantallas.md) |
| **Motivo** | Pedido del autor (16/11/2026): cada función con un caso de su flujo completo, no solo de las etapas por separado. Se escribe como un caso más del módulo, como si se hubiera escrito en su fase roja, basado solo en el comportamiento que debe tener el sistema. |
| **Cambios en el proyecto** | Solo la prueba. El código del sistema no cambia (no hay IMPL). |

---

## 1. Ejecución

En el proyecto, solo las pruebas de los tres recorridos completos (CP-1628 a CP-1630), no la suite completa (pedido del autor):

```
pytest apps/usuarios/tests/test_google.py::TestRecorridoCompletoDelRegistroConGoogle \
       apps/ventas/tests/test_vistas_confirmar_reserva.py::TestRecorridoCompletoDeUnaReserva \
       apps/proveedores/tests/test_vistas_grafico.py::TestRecorridoCompletoDeUnCatalogo
```

Resultado: **3 pasan, 0 fallan.** Los hooks de pre-commit (black, ruff, bandit) pasan sobre los tres archivos.

## 2. Resultado por caso de prueba

| CP | Título | Prueba | Resultado |
|---|---|---|---|
| CP-1630 | Del catálogo por correo al precio de compra aplicado | `TestRecorridoCompletoDeUnCatalogo::test_del_catalogo_por_correo_al_precio_aplicado` | PASÓ |

## 3. Observaciones

- El caso verifica solo el funcionamiento, no los textos, que ya prueban los casos de cada etapa (decisión del autor, respuesta 198).
