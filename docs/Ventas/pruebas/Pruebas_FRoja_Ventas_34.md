# Pruebas — Fase roja 34 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: corrección de las pautas, después de la mutación 24 |
| **Pruebas** | `apps/ventas/tests/test_vistas_registro.py`: CP-705, paso 3 (el comprobante vencido conserva el comentario) |
| **Documento de pruebas** | [PRUEBAS_ventas_pantallas.md](PRUEBAS_ventas_pantallas.md) (CP-705; D-488 ampliada) |
| **Ejecución anterior** | [Pruebas_Mutacion_Ventas_24.md](Pruebas_Mutacion_Ventas_24.md) |
| **Cambios en el proyecto** | El paso y su prueba, aprobados por el autor (08/11/2026). |

---

## 1. Por qué se agrega

La mutación 24 mostró que, al volver de un comprobante vencido, la carga recupera también el comentario que tenía (antes se perdía), sin una decisión ni una prueba. El autor aprobó conservarlo y probarlo (D-488 ampliada).

## 2. Ejecución

La implementación ya estaba aplicada, así que la fase roja se hizo en una copia, con un mutante:

| Mutante | Resultado del paso 3 de CP-705 |
|---|---|
| Ninguno (la implementación) | Pasa. |
| El comprobante vencido pierde el comentario | Falla: la carga vuelve sin el comentario. |
