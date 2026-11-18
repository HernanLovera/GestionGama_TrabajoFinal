# Pruebas — Mutación 4 — General

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Alcance** | Los comandos de datos de ejemplo (D-757 a D-759) |
| **Pruebas** | Las de los comandos (`apps/descuentos/tests/test_comandos.py`, `apps/roles/tests/test_comandos.py`) y las que los usan (CP-549 y CP-1321) |
| **Ejecución anterior** | [Pruebas_FVerde_General_4.md](Pruebas_FVerde_General_4.md) |
| **Método** | 16 mutantes, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura |

---

## 1. Resultado

**Primera ejecución válida: 14 de 16 detectados.** Después de cerrar los huecos (aprobado por el autor, 13/11/2026): **16 de 16**.

Una primera ejecución se cortó al cerrarse la sesión de trabajo y dejó un mutante aplicado en cada copia (P04, D01 y R02); al relanzarla, sus resultados no valían. Se restauraron los tres comandos de las copias desde el proyecto (que no estaba afectado) y se corrió todo de nuevo.

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| P01 | El código conserva el guion | CP-532 |
| P02 | El fraccionado sin la F | CP-532 |
| P03 | El precio sin quitar los miles | CP-532 |
| P04 | Todos los expirables con unidades por cargar | CP-1321 |
| P05 | Ninguno con unidades por cargar | CP-1321 |
| P06 | Sin la opción de la cantidad (siempre los 1000) | **Sobrevivió**; CP-532, paso 3 (nuevo) |
| P07 | Repetir duplica los productos | CP-532 |
| P08 | La clasificación distingue mayúsculas | **Sobrevivió**; CP-532, paso 4 (nuevo) |
| P09 | El expirable sin lotes | CP-534 |
| D01 | Un descuento por plazo menos | CP-533 |
| D02 | Un descuento por expiración menos | CP-534 |
| D03 | Ninguno desactivado | CP-533 |
| R01 | El cajero sin los permisos de clientes | CP-1376 |
| R02 | El repositor con la fórmula | CP-1376 |
| R03 | El encargado sin ver el inventario | CP-1376 |
| R04 | Repetir duplica los roles | CP-1376 |

## 2. Los huecos y cómo se cerraron

- **P06:** D-757 dice que `--cantidad N` carga los primeros N artículos, pero ninguna prueba lo controlaba (con el mutante, las pruebas cargaban los 1000 y pasaban igual). CP-532 suma el paso 3: con `--cantidad 150`, hay 150 empaquetados, los primeros del archivo, en su orden.
- **P08:** el archivo no tiene nombres repetidos con otras mayúsculas, así que nada probaba que el comando use una categoría, una marca, un modelo o un tamaño que ya existe con otras mayúsculas (la base no admite dos así). D-757 lo dice ahora, y CP-532 suma el paso 4: con la marca &quot;bosch&quot; ya cargada, los productos Bosch la usan y no se crea otra.
