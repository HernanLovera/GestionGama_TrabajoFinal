# Pruebas — Mutación 14 — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: Mi cuenta (paso 9) y el DNI y el teléfono demasiado largos (D-675) |
| **Pruebas** | `apps/usuarios/tests/test_mi_cuenta.py`, `test_menu.py` y `test_models.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_11.md](Pruebas_FVerde_Usuarios_11.md) |
| **Método** | Los 30 mutantes de la mutación 13 otra vez, más 3 del modelo (K01 a K03), en tres copias en paralelo. |

---

## 1. Resultado

**32 de 33 detectados; A08 no cubierto por decisión del autor.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| Los de la mutación 13 | M01 a T04 (30) | 29: ahora se detectan E06 y C04 |
| El modelo: no descartar el tope, descartarlo solo en el teléfono o solo en el DNI | K01 a K03 | 3 |

## 2. El que sobrevivió

| Mutante | Por qué | Qué se hizo |
|---|---|---|
| A08 | El rechazo del modelo solo llega si la cuenta deja de estar activa en el instante en que se acepta. | **No cubierto por decisión del autor** (ver la mutación 13). |
