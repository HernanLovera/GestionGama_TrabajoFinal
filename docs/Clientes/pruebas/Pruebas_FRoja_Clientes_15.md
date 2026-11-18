# Pruebas — Fase roja 15 (TDD) — Clientes

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de clientes: el DNI y el teléfono demasiado largos (corrección D-678) |
| **Pruebas** | CP-1279 (`apps/clientes/tests/test_models.py`, sección 13) y CP-1280 (`apps/clientes/tests/test_vistas_abm.py`, sección 17), clase `TestDniYTelefonoDemasiadoLargos` en los dos |
| **Documento de pruebas** | [PRUEBAS_clientes_modelos.md](PRUEBAS_clientes_modelos.md) y [PRUEBAS_clientes_pantallas.md](PRUEBAS_clientes_pantallas.md) (D-678) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor (12/11/2026). |
| **Comando** | `pytest` de esas dos clases, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan | 6 (3 de CP-1279 y 3 de CP-1280) |
| Pasan | 0 |

## 2. Por qué fallan

En todas, el DNI de 16 dígitos o el teléfono de 21 informan dos mensajes: el del formato y el genérico de Django del tope de la columna ("Asegúrese de que este valor tenga como máximo 15 caracteres (tiene 16)." y "… como máximo 20 caracteres (tiene 21)."). Pasa en el alta y en la modificación del modelo, y en el formulario del alta, que usa el control del modelo. Falta que el modelo descarte el mensaje del tope cuando el formato ya falló.
