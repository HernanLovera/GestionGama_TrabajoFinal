# Pruebas — Mutación 29 — Descuentos

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Alcance** | La corrección de D-915: la baja, la modificación (por plazo y por expiración), activar y desactivar vuelven a leer el descuento bloqueado; el alta por plazo vuelve a leer los productos; los formularios de modificación ponen los errores generales arriba |
| **Pruebas** | Los casos de caja blanca: CP-1636 a CP-1649 |
| **Ejecución anterior** | [Pruebas_FVerde_Descuentos_30.md](Pruebas_FVerde_Descuentos_30.md) |
| **Método** | 10 mutantes, en una copia del proyecto. Cada uno se aplica, se corren esas pruebas y se restaura. Los mutantes de los casos que ya pasaban en la fase roja están en [Pruebas_FRoja_Descuentos_31.md](Pruebas_FRoja_Descuentos_31.md). |

---

## 1. Resultado

**9 de 10 detectados; el que sobrevive no se puede detectar con pruebas de un solo hilo.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| M01 | La baja no vuelve a leer el descuento | CP-1638 (plazo y expiración) |
| M02 | Modificar un plazo no vuelve a leerlo | CP-1636, CP-1641 |
| M03 | Activar no vuelve a leerlo | CP-1636, CP-1643 |
| M04 | Desactivar no vuelve a leerlo | CP-1636, CP-1643 |
| M05 | Modificar un descuento por expiración no vuelve a leerlo | CP-1637, CP-1642 |
| M06 | El alta usa los productos leídos antes | CP-1640 |
| M07 | El alta vuelve a leer los productos pero no controla la baja | CP-1640 |
| M08 | Modificar un plazo: el formulario vuelve a poner solo los errores de un campo | CP-1641 |
| M09 | Modificar un descuento por expiración: lo mismo | CP-1642 |
| M10 | Modificar un plazo vuelve a leerlo sin bloquearlo | Sobrevive |

## 2. Observaciones

- **M10 sobrevive.** Sin el bloqueo, el descuento se vuelve a leer igual, y en las pruebas la baja del otro usuario ocurre antes de esa lectura: el resultado es el mismo. El bloqueo solo cambia algo cuando las dos operaciones corren a la vez, en dos conexiones, y eso no se reproduce en una prueba de un solo hilo (igual que el bloqueo de D-531 y D-911 en inventario). Se deja el bloqueo: es lo que impide que la otra operación se meta entre la lectura y el guardado.
- No hubo que cambiar ninguna prueba.
