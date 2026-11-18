# Pruebas — Mutación 11 — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Alcance** | El código del catálogo con solo letras y números (D-882), las recomendaciones como lista desplegable (D-883) y el recuadro del gráfico (D-884) |
| **Pruebas** | De `test_catalogo.py`, `TestLecturaDelCatalogo`; de `test_tablas.py`, `TestCatalogoDePrecios`; `test_vistas_grafico.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_12.md](Pruebas_FVerde_Proveedores_12.md) |
| **Método** | 11 mutantes, en una copia del proyecto. Cada uno se aplica, se corren esas pruebas y se restaura. |

---

## 1. Resultado

**11 de 11 detectados.**

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| J01 | La lectura acepta cualquier símbolo en el código | `catalogo.py` | CP-1579 |
| J02 | La lectura acepta guiones en el código | `catalogo.py` | CP-1579 |
| J03 | El modelo acepta cualquier código | `models.py` | CP-1432 |
| J04 | Las sugerencias con otro separador | `_sugerencias.html` | CP-1556, CP-1557, CP-1558, CP-1560 |
| J05 | Las sugerencias sin el texto buscado (el mensaje no distingue vacío de sin coincidencias) | `grafico.py` | CP-1559 |
| J06 | Otro mensaje con el buscador vacío | `_sugerencias.html` | CP-1559 |
| J07 | Otro mensaje sin coincidencias | `_sugerencias.html` | CP-1559 |
| J08 | Sin el texto inicial del recuadro | `_grafico.html` | CP-1554 |
| J09 | El gráfico sin recuadro | `grafico.html` | CP-1554 |
| J10 | Las sugerencias sin la lista desplegable | `grafico.html` | CP-1554 |
| J11 | Las sugerencias sin su clase | `_sugerencias.html` | CP-1556, CP-1557, CP-1558, CP-1560 |

## 2. Observaciones

- La migración `proveedores.0004` solo registra la regla del código (no cambia la base): quitarle el control a la migración no cambia nada que una prueba pueda ver, así que no se mutó; el control lo prueba J03 en el modelo.
- El cierre de la lista al hacer clic fuera es JavaScript: lo verifica el autor en el navegador.
- No hubo que cambiar ninguna prueba.
