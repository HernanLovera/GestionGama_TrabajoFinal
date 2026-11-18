# Pruebas — Mutación 12 — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: dar de baja un usuario (paso 8) |
| **Pruebas** | `apps/usuarios/tests/test_baja_usuario.py`, `test_usuarios.py`, `test_confirmar_registro.py` y `apps/inventario/tests/test_vistas_formula.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_9.md](Pruebas_FVerde_Usuarios_9.md) |
| **Método** | 24 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**23 de 24 detectados; B09 no cubierto por decisión del autor.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| Los controles: el gerente, el que no existe, a sí mismo y el que no está activo | A01 a A04 | 4 |
| La contraseña: cualquiera sirve, la de otro usuario, la vacía, sin controlarla y sin el error | P01 a P05 | 5 |
| La confirmación: el aviso, el campo de la contraseña y el DNI | C01 a C03 | 3 |
| Aceptar: el cierre de las sesiones (no cerrarlas, no borrarlas, cerrar las de todos), el anuncio, los mensajes, el correo y la recarga | B01 a B10 | 9 |
| Las plantillas: el botón y la etiqueta de la contraseña | T01, T02 | 2 |

## 2. El que sobrevivió

| Mutante | Cambio | Por qué sobrevivió | Qué se hizo |
|---|---|---|---|
| B09 | Si `dar_baja` rechaza la baja, se informa como una falla inesperada en lugar del aviso del modelo | Un usuario dado de baja antes lo encuentra el control del principio (CP-1262, paso 4). El rechazo del modelo solo llega si otro pedido lo da de baja en el instante entre ese control y la operación, y ese momento no se prueba. | **No cubierto por decisión del autor**, como B06 y los anteriores: no se hacen por ahora las pruebas de dos conexiones al mismo tiempo. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_u8_*.txt`; runner `mutacion_usuarios8.py`).
