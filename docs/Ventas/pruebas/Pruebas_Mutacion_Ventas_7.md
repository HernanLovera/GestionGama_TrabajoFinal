# Pruebas: verificación por mutación, Ventas, ejecución 7

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: anular la venta (paso 4) |
| **Pruebas** | `apps/ventas/tests` |
| **Fase verde** | [Pruebas_FVerde_Ventas_7.md](Pruebas_FVerde_Ventas_7.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto, idéntica al proyecto en el código y las pruebas, se aplicó cada mutación por separado sobre `Venta.anular`. Después de cada una se corrieron las pruebas de ventas, deteniéndose en la primera falla (`-x`). Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | Primer CP que la detecta | Resultado |
|---|---|---|---|
| A01 | no se bloquea la venta | CP-652 | Detectada |
| A02 | no se vuelve a leer la venta de la base | CP-653 | Detectada |
| A03 | no se controla que ya esté anulada | CP-649 | Detectada |
| A04 | el plazo es de 29 días hábiles | CP-648 | Detectada |
| A05 | el plazo es de 31 días hábiles | CP-648 | Detectada |
| A06 | los domingos cuentan como hábiles | CP-648 | Detectada |
| A07 | los sábados no cuentan como hábiles | CP-648 | Detectada |
| A08 | el día hábil 30 ya está vencido | CP-648 | Detectada |
| A09 | la fecha de la venta se toma en hora universal | CP-648 | Detectada |
| A10 | la devolución deja el costo como pérdida | CP-645 | Detectada |
| A11 | la pérdida no suma la anterior | CP-647 | Detectada |
| A12 | la pérdida es el total | CP-646 | Detectada |
| A13 | la ganancia no queda en 0 | CP-645 | Detectada |
| A14 | las notas vacías no quedan nulas | CP-650 | Detectada |
| A15 | la venta en memoria no vuelve a sus datos si la anulación falla | — | Sobrevive |
| A16 | sin transacción propia | CP-652 | Detectada |

**15 de 16 detectadas.**

## 3. Mutación que sobrevive

**A15, hueco de pruebas.** Cuando la anulación se rechaza (por ejemplo, por la razón), la base no cambia, y eso lo verifican CP-648 y CP-650. Pero el objeto de la venta que se usó para anular ya tenía cargados el estado "Anulada", la razón y la pérdida nueva: sin volver a leerlo, quien lo siga usando (la pantalla) vería una venta anulada que en la base no lo está. Ninguna prueba mira el objeto, solo la base. Se consulta al autor.
