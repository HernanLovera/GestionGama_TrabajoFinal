# Pruebas — Limpieza 1 — Roles

| | |
|---|---|
| **Fecha** | 17/11/2026 |
| **Módulo** | Gestión de roles: limpieza de los casos de prueba (D-925, D-926) |
| **Documentos de pruebas** | [PRUEBAS_roles_modelos.md](PRUEBAS_roles_modelos.md), [PRUEBAS_roles_pantallas.md](PRUEBAS_roles_pantallas.md) |
| **Motivo** | Pedido del autor (respuesta 283, 17/11/2026), con los criterios de los módulos anteriores: se quitan los casos que otro ya cubre, los repetidos o muy similares (si al sacar uno y agregar un paso al que queda no se pierde nada) y los insignificantes. |
| **Cambios en el proyecto** | Solo pruebas y documentos; el código del sistema no cambia (no hay IMPL). Antes de aplicarlo, el autor aprobó el diff de la copia. |

---

## 1. Casos que se quitan, con su prueba

| Caso | Por qué | Lo cubre ahora |
|---|---|---|
| CP-1034 | El rol de gerente tiene todos los permisos: ya cubierto | CP-1126 (documento del modelo de usuarios) |
| CP-1057 | La baja sin el módulo de usuarios, que ya existe: ya cubierto | CP-1220 |
| CP-1058 | La integración de la baja con la revocación: ya cubierto | CP-1220 |
| CP-1071 | La pestaña Usuarios: ya cubierto | CP-1073 |
| CP-1081 | Las consultas no se anuncian: no es suficientemente significativo | — |

Con CP-1081 sale la fixture `anuncios` de `test_vistas_roles.py`, que solo usaba ese caso.

## 2. Casos que pasan a ser pasos de otro

| Caso que sale | Pasa a | Qué agrega al que queda |
|---|---|---|
| CP-1121 | CP-1036 | Reconocer el rol de empleado |
| CP-1122 | CP-1053 | No se da de baja el rol de empleado |
| CP-1123 | CP-1055 | El rol de empleado no se elimina |
| CP-1125 | CP-1064 | El admin no da de baja el rol de empleado |
| CP-1077 | CP-1076 | El total en singular |
| CP-1078 | CP-1076 | El mensaje sin resultados |
| CP-1219 | CP-1218 | La confirmación de un rol sin usuarios |
| CP-1229 | CP-1228 | Los usuarios pendientes |
| CP-1230 | CP-1228 | La ventana de un rol sin usuarios |
| CP-1227 | CP-1226 | Los permisos del rol de gerente |

Las pruebas de los casos que pasan a ser pasos se quedan donde estaban; su docstring nombra ahora el caso y los pasos que cubren. CP-1036, CP-1053 y CP-1055 cambian de título para nombrar lo que prueban ahora. En el paso 3 de CP-1226, el resultado esperado dice &quot;todos los permisos del sistema&quot;, como controla la prueba (CP-1227 decía &quot;los 36 permisos&quot;, y hoy son 37). Los números de los casos que salen no se vuelven a usar.

Quedan separados, por decisión del autor: CP-1072 y CP-1178 (de usuarios); CP-1206 y CP-1217; CP-1073 y CP-1313; CP-1192; la misma situación en operaciones distintas (solo el gerente, la falla inesperada) y la misma regla en el modelo y en la pantalla.

## 3. Ejecución

En el proyecto, los archivos de pruebas que cambian (`test_models.py`, `test_admin.py`, `test_vistas_roles.py`, `test_baja_rol.py` y `test_consultas_rol.py`, en `apps/roles/tests/`, y `apps/usuarios/tests/test_usuarios.py`, por la respuesta 284):

**122 pasan, 0 fallan.** Los hooks de pre-commit pasan sobre todos.
