# Pruebas — Fase verde 52 (TDD) — El botón del precio en masa no cambia la dirección

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | Inventario: el botón &quot;Modificar precio en masa&quot; (D-1295). |
| **Pruebas** | CP-2262 (`apps/inventario/tests/test_vistas_precio_en_masa.py`) |
| **Ejecución anterior** | [Pruebas_FRoja_Inventario_50.md](Pruebas_FRoja_Inventario_50.md) |
| **Cambios en el proyecto** | El código aprobado por el autor (respuesta 1224, 24/11/2026). En `inventario.html`, el botón &quot;Modificar precio en masa&quot; tiene `hx-push-url="false"`, con un comentario que explica por qué. |

---

## 1. Ejecución

En el proyecto, creando la base de prueba, solo las pruebas de inventario: `pytest apps/inventario --create-db`. Los hooks pasan.

## 2. Resumen

- **970 pasan y ninguna falla.**
- Pasa CP-2262, que fallaba en la fase roja.
