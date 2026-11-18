# Pruebas — Limpieza 1 — Usuarios

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de usuarios: limpieza de los casos de prueba (D-922, D-923) |
| **Documentos de pruebas** | [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md), [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) |
| **Motivo** | Pedido del autor (respuestas 270 y 271, 17/11/2026), con los criterios de los módulos anteriores: se quitan los casos que otro ya cubre, los repetidos o muy similares (si al sacar uno y agregar un paso al que queda no se pierde nada) y los insignificantes. |
| **Cambios en el proyecto** | Solo pruebas y documentos; el código del sistema no cambia (no hay IMPL). Antes de aplicarlo, el autor aprobó el diff de la copia. |

---

## 1. Casos que se quitan, con su prueba

| Caso | Por qué | Lo cubren ahora |
|---|---|---|
| CP-1191 | Los botones de cada usuario: ya cubierto | CP-1242 (Modificar roles) y CP-1254 (Dar de baja usuario) |

Con él salen las constantes `MODIFICAR` y `DAR_DE_BAJA` de `test_usuarios.py`, que solo usaba ese caso.

## 2. Casos que pasan a ser pasos de otro

| Caso que sale | Pasa a | Qué agrega al que queda |
|---|---|---|
| CP-1101 | CP-1099 | Rechazar un registro que no está pendiente (ya compartían la prueba) |
| CP-1135 | CP-1102 | El rechazo primero y otra operación al mismo tiempo |
| CP-1083 | CP-1283 | El tema claro, la contraseña cifrada y la cuenta devuelta |
| CP-1145 | CP-1144 | La cuenta dada de baja al iniciar sesión |
| CP-1159 | CP-1158 | La tarea programada cada 5 minutos |
| CP-1183 | CP-1182 | El total en singular y el mensaje sin resultados |
| CP-1266 | CP-1265 | La consulta de un usuario sin roles |

Las pruebas de los casos que pasan a ser pasos se quedan donde estaban; su docstring nombra ahora el caso y los pasos que cubren. CP-1099, CP-1144 y CP-1283 cambian de título para nombrar lo que prueban ahora. Los números de los casos que salen no se vuelven a usar.

Quedan separados, por decisión del autor: CP-1106 y CP-1107; CP-1133 y CP-1178; CP-1179 y CP-1303; la misma situación en operaciones distintas (solo el gerente, el correo que no sale, la falla inesperada); los pares de datos válidos e inválidos, y la misma regla en el modelo y en la pantalla.

## 3. Ejecución

En el proyecto, los cuatro archivos de pruebas que cambian (`test_models.py`, `test_sesion.py`, `test_mi_cuenta.py` y `test_usuarios.py`, en `apps/usuarios/tests/`):

**178 pasan, 0 fallan, 2 omitidas** (las dos del módulo de pedidos, que todavía no existe; ya estaban omitidas). Los hooks de pre-commit pasan sobre los cuatro archivos.

## 4. Agregado: CP-1189 (respuesta 284)

En la limpieza de roles, el autor quitó CP-1081 (las consultas no se anuncian), como CP-861 de clientes. CP-1189 es el mismo caso en usuarios y no se había propuesto: se quita también, con su prueba (respuesta 284, 17/11/2026), y se anota en D-923. Con él sale la fixture `anuncios` de `test_usuarios.py`, que solo usaba ese caso. La ejecución está en [Pruebas_Limpieza_Roles_1.md](../../Roles/pruebas/Pruebas_Limpieza_Roles_1.md).
