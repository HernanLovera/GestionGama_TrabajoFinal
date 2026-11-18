# Pruebas — Mutación 5 — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: el registro (paso 4) |
| **Pruebas** | `apps/usuarios/tests/test_registro.py` y `apps/usuarios/tests/test_models.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_5.md](Pruebas_FVerde_Usuarios_5.md) |
| **Método** | 30 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**28 de 30 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| El formulario (confirmación, controles del usuario, dónde se muestran los errores) | R01 a R05 | 4 |
| El modelo (`validar_registro`) | M01 | 1 |
| Las vistas (sesión iniciada, notificación, correo aparte, mensaje, volver a controlar) | V01 a V10 | 10 |
| La tarea del correo | K01 a K04 | 3 |
| Las plantillas (ventana, copia oculta, Cancelar, enlace, mensaje, errores, datos conservados) | T01 a T10 | 10 |

## 2. Los que sobrevivieron

| Mutante | Cambio | Por qué sobrevivió | Qué se hizo |
|---|---|---|---|
| R05 | La confirmación se compara sin distinguir mayúsculas | Ningún caso usaba una confirmación que difiriera solo en una mayúscula. | Hueco de las pruebas: se agregó el paso 4 de CP-1167 (mutación 6). |
| K03 | Si el correo falla, la tarea no atrapa el error | El correo sale cuando la cuenta ya quedó guardada, y esa salida se ejecuta en forma robusta: el error nunca le llega al solicitante. Con Celery real, el error queda en el worker. El solicitante ve lo mismo y la cuenta queda registrada (D-600); solo cambia que la versión actual deja una explicación clara en el log. | **Equivalente** (aprobado por el autor, 10/11/2026). |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_u4_*.txt`; runner `mutacion_usuarios4.py`).
