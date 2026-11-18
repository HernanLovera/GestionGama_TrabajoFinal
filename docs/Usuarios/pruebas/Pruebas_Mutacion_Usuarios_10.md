# Pruebas — Mutación 10 — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: modificar los roles de un usuario (paso 7) |
| **Pruebas** | `apps/usuarios/tests/test_modificar_roles.py` y `apps/usuarios/tests/test_usuarios.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_8.md](Pruebas_FVerde_Usuarios_8.md) |
| **Método** | 36 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**34 de 36 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| Los controles del usuario: el gerente, el que no existe, el usuario gerente y el que no está activo | A01 a A04 | 4 |
| El formulario: el rol de gerente, uno dado de baja y el mensaje del que no existe | F01 a F03 | 3 |
| La ventana y la búsqueda: la selección inicial, el filtro, las mayúsculas, el rol de gerente y los dados de baja, las casillas, los ocultos, el orden de la caja y lo que devuelve la búsqueda | V01 a V09 | 8 |
| La confirmación: el error, la lista, el aviso sin roles, volver, la copia y la selección al volver | C01 a C06 | 6 |
| Aceptar: el error, el anuncio, los mensajes, la recarga y el rechazo del modelo | B01 a B06 | 5 |
| Las plantillas: el botón, el gerente, la búsqueda y las casillas que piden al servidor, los mensajes y el título | T01 a T08 | 8 |

## 2. Los que sobrevivieron

| Mutante | Cambio | Por qué sobrevivió | Qué se hizo |
|---|---|---|---|
| V09 | La búsqueda (y el marcar o desmarcar) devuelve la ventana entera en lugar de solo la tabla y la caja | La ventana entera también trae la tabla y la caja: las pruebas no miraban qué más venía. En el navegador, la ventana se metería dentro de sí misma. | Hueco: se agregó a CP-1244 que la respuesta no trae el título, la barra de búsqueda ni los botones (mutación 11). |
| B06 | Si el modelo rechaza la modificación, se informa como una falla inesperada en lugar de repetir los controles del principio | Ese rechazo solo llega si otro pedido cambia algo en el instante entre los controles y la operación, y ese momento no se prueba. | **No cubierto por decisión del autor**, como C05 y R04 del paso 6: no se hacen por ahora las pruebas de dos conexiones al mismo tiempo. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_u7_*.txt`; runner `mutacion_usuarios7.py`).
