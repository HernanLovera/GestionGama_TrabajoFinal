# Pruebas — Mutación 34 — Inventario

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Alcance** | El botón &quot;Modificar precio en masa&quot; no cambia la dirección del navegador (D-1295) |
| **Pruebas** | `apps/inventario/tests/test_vistas_precio_en_masa.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Inventario_52.md](Pruebas_FVerde_Inventario_52.md) |
| **Método** | 1 mutante, en una copia del proyecto. Se aplica, se corren esas pruebas y se restaura. |

---

## 1. Resultado

**1 de 1 detectado.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| P01 | El botón sin `hx-push-url="false"`: hereda el del formulario de los filtros y cambia la dirección | CP-2262 |
