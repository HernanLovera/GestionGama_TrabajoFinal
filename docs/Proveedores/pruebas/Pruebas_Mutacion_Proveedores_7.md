# Pruebas — Mutación 7 — Proveedores

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | Los botones que no cambian la dirección: el de &quot;Agregar proveedor&quot; (D-858) y los dos de alta de descuentos (D-859) |
| **Pruebas** | `apps/proveedores/tests/test_vistas_proveedores.py` y `apps/descuentos/tests/test_vistas_descuentos.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_8.md](Pruebas_FVerde_Proveedores_8.md) |
| **Método** | 4 mutantes de las plantillas, en una copia del proyecto. Cada uno se aplica, se corren las pruebas y se restaura. |

---

## 1. Resultado

**4 de 4 detectados.**

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| H01 | &quot;Agregar proveedor&quot; sin `hx-push-url="false"` | `proveedores.html` | CP-1535 |
| H02 | &quot;Agregar proveedor&quot; con `hx-push-url="true"` | `proveedores.html` | CP-1535 |
| H03 | &quot;Agregar descuento por plazo&quot; sin `hx-push-url="false"` | `descuentos.html` | CP-1536 |
| H04 | &quot;Agregar descuento por expiración&quot; sin `hx-push-url="false"` | `descuentos.html` | CP-1536 |

## 2. Observaciones

- Sin mutantes, fallan solo las esperadas: CP-1443 y CP-1444.
- H03 y H04 muestran que CP-1536, que pasó desde el principio, sí cuida el arreglo de descuentos.
