# Pruebas — Mutación 13 — Proveedores

| | |
|---|---|
| **Fecha** | 15/11/2026 |
| **Alcance** | El botón &quot;Procesar correos&quot; (D-901, D-902) |
| **Pruebas** | De `test_buzon.py`, `TestElBotonProcesarCorreos`; `test_vistas_proveedores.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Proveedores_14.md](Pruebas_FVerde_Proveedores_14.md) |
| **Método** | 9 mutantes, en una copia del proyecto. Cada uno se aplica, se corren esas pruebas y se restaura. |

---

## 1. Resultado

**9 de 9 detectados.**

| Mutante | Qué cambia | Dónde | Lo detecta |
|---|---|---|---|
| P01 | Procesa sin controlar el permiso | `proveedores.py` (vistas) | CP-1627 |
| P02 | Acepta pedidos GET | `proveedores.py` (vistas) | CP-1627 |
| P03 | No revisa la casilla | `proveedores.py` (vistas) | CP-1624, CP-1625, CP-1626 |
| P04 | Siempre en plural | `proveedores.py` (vistas) | CP-1624 |
| P05 | Si no se revisó, lo informa en verde | `proveedores.py` (vistas) | CP-1626 |
| P06 | Otro mensaje si no se revisó | `proveedores.py` (vistas) | CP-1626 |
| P07 | No recarga la pantalla | `proveedores.py` (vistas) | CP-1624, CP-1626 |
| P08 | El botón sin controlar el permiso | `proveedores.html` | CP-1623 |
| P09 | El botón cambia la dirección | `proveedores.html` | CP-1535, CP-1623 |

## 2. Observaciones

- El estilo de la ventana del proveedor (D-903) es solo CSS y estructura: no se muta; lo verifica el autor en el navegador.
- No hubo que cambiar ninguna prueba.
