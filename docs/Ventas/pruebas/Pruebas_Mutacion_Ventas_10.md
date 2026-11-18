# Pruebas: verificación por mutación, Ventas, ejecución 10

| | |
|---|---|
| **Fecha** | 28/10/2026 |
| **Módulo** | Gestión de ventas: pantalla de ventas (paso 6) |
| **Pruebas** | `apps/ventas/tests/test_vistas_ventas.py`, `test_vistas_detalle.py`, `test_vistas_historial.py` y `apps/comun/tests/test_estilos.py` |
| **Fase verde** | [Pruebas_FVerde_Ventas_10.md](Pruebas_FVerde_Ventas_10.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto, idéntica al proyecto en el código y las pruebas, se aplicó cada mutación por separado sobre las vistas, las plantillas y el botón del menú. Después de cada una se corrieron las pruebas de las pantallas y de los estilos, deteniéndose en la primera falla (`-x`). Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Cambio | Primer CP que la detecta | Resultado |
|---|---|---|---|
| S01 | la pantalla no controla el permiso | CP-658 | Detectada |
| S02 | una pestaña desconocida no muestra la de ventas | CP-660 | Detectada |
| S03 | la pestaña "Reservas" arma igual la lista | — | Sobrevive |
| S04 | sin filtro por estado | CP-666 | Detectada |
| S05 | sin filtro por método de pago | CP-669 | Detectada |
| S06 | sin filtro por cajero | CP-667 | Detectada |
| S07 | un cajero no numérico se ignora | CP-672 | Detectada |
| S08 | una fecha inválida se ignora | CP-672 | Detectada |
| S09 | la fecha filtrada es otra | CP-668 | Detectada |
| S10 | la búsqueda no quita los espacios | CP-670 | Detectada |
| S11 | la búsqueda distingue mayúsculas | CP-670 | Detectada |
| S12 | de la más antigua a la más reciente | CP-660 | Detectada |
| S13 | 14 ventas por página | CP-664 | Detectada |
| S14 | los cajeros del filtro son todos los usuarios | CP-667 | Detectada |
| S15 | los cajeros en orden inverso | CP-667 | Detectada |
| S16 | al filtrar se devuelve la pantalla completa | CP-671 | Detectada |
| S17 | "Ver productos" no controla el permiso | CP-677 | Detectada |
| S18 | "Ver productos" de una venta inexistente falla | CP-677 | Detectada |
| S19 | la cantidad de los productos sin formatear | CP-674 | Detectada |
| S20 | el historial no controla el permiso | CP-681 | Detectada |
| S21 | el historial de la más antigua a la más reciente | CP-678 | Detectada |
| S22 | el historial de a 9 | CP-679 | Detectada |
| S23 | la cantidad del historial sin formatear | — | Sobrevive |
| T01 | "Registrar venta" pide algo al servidor | CP-660 | Detectada |
| T02 | el cajero se muestra con su correo | CP-662 | Detectada |
| T03 | la fila no muestra la razón de la anulación | CP-663 | Detectada |
| T04 | la fila no muestra el cliente | CP-663 | Detectada |
| T05 | la línea de descuentos aparece siempre | CP-674 | Detectada |
| T06 | el descuento sin el signo de porcentaje | CP-674 | Detectada |
| T07 | el contador de la pantalla completa siempre en plural | — | Sobrevive |
| T08 | el historial sin el aviso de vacío | CP-680 | Detectada |
| T09 | el botón del menú sin controlar el permiso | CP-659 | Detectada |
| T10 | la pantalla carga `inventario.css` | CP-684 | Detectada |

**30 de 33 detectadas.**

## 3. Mutaciones que sobreviven

- **S03, equivalente.** Sin la salida temprana, la pestaña "Reservas" arma la lista igual, pero la plantilla no la muestra: la pantalla es la misma. Solo se hacen consultas de más. Se mantiene la salida temprana.
- **S23, hueco de pruebas.** CP-678 verifica que el texto contenga "… tornillo 6 mm 1", y "1,00" también lo contiene: la prueba no distingue la cantidad formateada (1) de la sin formatear (1,00). Se consulta al autor.
- **T07, hueco de pruebas.** CP-664 verifica el total en singular ("1 venta") solo en la respuesta al filtrar, que tiene su propio contador. El contador de la pantalla completa no se prueba en singular. Se consulta al autor.
