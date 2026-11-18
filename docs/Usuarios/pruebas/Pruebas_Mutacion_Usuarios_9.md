# Pruebas — Mutación 9 — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: confirmar o rechazar un registro (paso 6) |
| **Pruebas** | `apps/usuarios/tests/test_confirmar_registro.py` y `apps/usuarios/tests/test_usuarios.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_7.md](Pruebas_FVerde_Usuarios_7.md) |
| **Método** | 29 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**27 de 29 detectados; C05 y R04 no cubiertos por decisión del autor.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| Los controles: el gerente, el usuario que no existe y el que no está pendiente | A01 a A03 | 3 |
| Las ventanas: los datos, la pregunta, el DNI y el Aceptar | V01 a V06 | 6 |
| Confirmar: el anuncio, el mensaje, el correo, su enlace y su asunto, la falla y la recarga | C01 a C08 | 7 |
| Rechazar: el anuncio, el mensaje, el correo y su asunto, la falla y la recarga | R01 a R07 | 6 |
| El aviso del correo que no sale | E01 | 1 |
| Las plantillas: los botones, solo para los pendientes, y los mensajes de la pantalla | T01 a T04 | 4 |

## 2. Los que sobrevivieron

| Mutante | Cambio | Por qué sobrevivió | Qué se hizo |
|---|---|---|---|
| C05 y R04 | Si el modelo rechaza la confirmación o el rechazo, se informa como una falla inesperada ("No se pudo dar de alta al usuario." / "No se pudo rechazar el registro.") en lugar del aviso del modelo | Al presionar Aceptar, la vista vuelve a leer el usuario de la base: un registro que dejó de estar pendiente antes lo encuentra ese control (CP-1240, paso 4). El rechazo del modelo solo llega si otro pedido lo cambia en el instante entre ese control y la operación, y ese momento no se prueba. | **No cubiertos por decisión del autor**, como B02 de roles: no se hacen por ahora las pruebas de dos conexiones al mismo tiempo. No son equivalentes: en ese instante cambiaría el mensaje. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_u6_*.txt`; runner `mutacion_usuarios6.py`).
