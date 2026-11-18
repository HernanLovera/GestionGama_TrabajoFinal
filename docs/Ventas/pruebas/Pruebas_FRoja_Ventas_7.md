# Pruebas — Fase roja 7 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: paso 2, armar y registrar la venta |
| **Pruebas** | `apps/ventas/tests/test_registro.py` (CP-628) |
| **Documento de pruebas** | [PRUEBAS_ventas_modelos.md](PRUEBAS_ventas_modelos.md) (D-339) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_3.md](Pruebas_Mutacion_Ventas_3.md) |
| **Cambios en el proyecto** | Solo la prueba y su documentación, aprobadas por el autor. |

---

## 1. Motivo

En la verificación por mutación 3 sobrevivieron V13 y V14: redondear hacia abajo el monto del descuento o el subtotal del item no hacía fallar ningún caso, porque en todos las cuentas daban justas en centavos. El autor aprobó CP-628, con un item cuyo subtotal (0,5 × 74,67 = 37,335) y cuyo monto (37,34 × 25 % = 9,335) terminan en medio centavo.

## 2. Método

La implementación ya existe y redondea bien, así que la prueba nueva pasa en el proyecto. Para verificar que detecta el error que debe detectar, se ejecutó también en una copia con cada una de las dos mutaciones, como en el paso 1.

**Ejecución:** `pytest apps/ventas/tests/test_registro.py::TestArmarLaVenta::test_los_importes_se_redondean_hacia_arriba_en_el_medio`.

## 3. Resultado

| Código | Resultado | Obtenido (precio unitario, subtotal, monto, total) |
|---|---|---|
| Sin mutar | PASÓ | 74,67; 37,34; 9,34; 28,00 |
| V13 (monto hacia abajo) | FALLÓ | 74,67; 37,34; **9,33**; **28,01** |
| V14 (subtotal hacia abajo) | FALLÓ | 74,67; **37,33**; **9,33**; 28,00 |

La prueba falla con cada mutación, en el importe que la mutación altera, y pasa con el código correcto.
