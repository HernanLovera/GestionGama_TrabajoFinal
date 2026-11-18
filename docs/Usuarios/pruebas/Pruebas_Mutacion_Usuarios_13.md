# Pruebas — Mutación 13 — Usuarios

| | |
|---|---|
| **Fecha** | 11/11/2026 |
| **Módulo** | Gestión de usuarios: Mi cuenta (paso 9) |
| **Pruebas** | `apps/usuarios/tests/test_mi_cuenta.py` y `test_menu.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_10.md](Pruebas_FVerde_Usuarios_10.md) |
| **Método** | 30 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**27 de 30 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| La consulta: el DNI con puntos, los roles y la contraseña | M01 a M03 | 3 |
| El formulario: los datos actuales, el DNI, las ayudas, los mensajes de obligatorio y de largo, el largo del teléfono y Cancelar | E01 a E07 | 6 |
| Confirmar y volver: el control, la lista, Cancelar, los datos ocultos y volver | C01 a C04, V01, V02 | 5 |
| Aceptar: el control, el anuncio y su nombre, el orden de los datos, los mensajes, la recarga y el rechazo del modelo | A01 a A08 | 7 |
| El acceso sin sesión | U01, U02 | 2 |
| El botón del menú y los mensajes en las pantallas sin pantallas y sin acceso | T01 a T04 | 4 |

## 2. Los que sobrevivieron

| Mutante | Cambio | Por qué sobrevivió | Qué se hizo |
|---|---|---|---|
| E06 | El formulario deja el control del largo del teléfono con el mensaje de Django | Ninguna prueba usaba un teléfono de más de 20 caracteres. | Paso 3 agregado a CP-1268 (aprobado por el autor). Ese paso encontró que el sistema ya informaba dos mensajes por el modelo: se corrigió con D-675 y CP-1276 (ver la fase roja 8 y la mutación 14). |
| C04 | Los datos ocultos de la confirmación se toman de lo enviado y no de lo validado | Aceptar vuelve a controlar y limpiar los datos, así que lo guardado era igual. | CP-1269 verifica que los datos ocultos son los validados (sin los espacios de los extremos), aprobado por el autor. |
| A08 | Si `modificar` rechaza la operación, se informa como una falla inesperada en lugar del aviso del modelo | Solo pasa si la cuenta deja de estar activa en el instante en que se acepta (D-673). | **No cubierto por decisión del autor**, como B09 y los anteriores: no se hacen por ahora las pruebas de dos conexiones al mismo tiempo. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m9_*.txt`; runner `mutacion_usuarios9.py`).
