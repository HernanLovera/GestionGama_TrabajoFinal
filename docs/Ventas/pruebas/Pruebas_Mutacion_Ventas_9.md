# Pruebas: verificación por mutación, Ventas, ejecución 9

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: punto de contacto con inventario (paso 5) |
| **Pruebas** | `apps/ventas/tests/test_servicios.py` y `apps/inventario/tests/test_models.py` |
| **Fase verde** | [Pruebas_FVerde_Ventas_9.md](Pruebas_FVerde_Ventas_9.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto, idéntica al proyecto en el código y las pruebas, se aplicó cada mutación por separado sobre `producto_en_reserva_pendiente`. Después de cada una se corrieron las pruebas indicadas, deteniéndose en la primera falla (`-x`). Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | Primer CP que la detecta | Resultado |
|---|---|---|---|
| P01 | siempre responde que sí | CP-655 | Detectada |
| P02 | siempre responde que no | CP-655 | Detectada |
| P03 | cuenta las reservas confirmadas y no las pendientes | CP-655 | Detectada |
| P04 | cuenta cualquier reserva, sin mirar el estado | CP-655 | Detectada |
| P05 | cuenta todas menos las anuladas | CP-655 | Detectada |
| P06 | el paquete cuenta las reservas de su fraccionado | CP-656 | Detectada |
| P07 | cuenta las reservas pendientes de cualquier producto | CP-655 | Detectada |

**7 de 7 detectadas.**
