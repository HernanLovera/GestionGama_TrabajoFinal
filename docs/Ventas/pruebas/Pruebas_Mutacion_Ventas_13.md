# Pruebas: verificación por mutación, Ventas, ejecución 13

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: registrar una venta en efectivo (paso 7) |
| **Pruebas** | `apps/ventas/tests/test_registro.py::TestClaveDeCobro`, `test_vistas_registro.py` y `test_vistas_ventas.py` |
| **Fase verde** | [Pruebas_FVerde_Ventas_13.md](Pruebas_FVerde_Ventas_13.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

Las mismas 23 mutaciones de la ejecución 12 ([Pruebas_Mutacion_Ventas_12.md](Pruebas_Mutacion_Ventas_12.md)), con la prueba de CP-699 ajustada y CP-709 a CP-712 agregados.

## 2. Resultado

| Mutación | Cambio | Resultado |
|---|---|---|
| K01 a K04 | la clave de cobro en `Venta.registrar` | Detectadas, por los mismos CP |
| R01 a R14 | las vistas del registro | Detectadas, por los mismos CP |
| T01, T02, T04, T05 | las plantillas | Detectadas, por los mismos CP |
| T03 | el botón del cobro empieza habilitado | **Detectada por CP-699** |

**23 de 23 detectadas.**

Los caminos que cubren CP-709 a CP-712 se verificaron rompiéndolos uno por uno en la fase roja 16 ([Pruebas_FRoja_Ventas_16.md](Pruebas_FRoja_Ventas_16.md)): cada prueba falla con su camino roto.
