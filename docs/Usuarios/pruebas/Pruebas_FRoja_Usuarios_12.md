# Pruebas — Fase roja 12 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: el ingreso con Google (paso 10, CU-48 y CU-49 secuencia alternativa 2) |
| **Pruebas** | CP-1291 a CP-1293 (`apps/usuarios/tests/test_models.py`, sección 11) y CP-1294 a CP-1302 (`apps/usuarios/tests/test_google.py`, nuevo) |
| **Documento de pruebas** | [PRUEBAS_usuarios_modelos.md](PRUEBAS_usuarios_modelos.md) (D-690 a D-692) y [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) (D-693 a D-697) |
| **Cambios en el proyecto** | Solo las pruebas y su documentación, aprobadas por el autor. |
| **Comando** | `pytest apps/usuarios/tests`, en una copia del proyecto igual a él |

---

## 1. Ejecución

| Resultado | Ejecuciones |
|---|---|
| Fallan (las 18 nuevas: 8 del modelo y 10 de pantallas) | 18 |
| Pasan (el resto de usuarios) | 249 |
| Fallan a propósito (CP-1148 y CP-1149, el botón Pedidos) | 2 |

## 2. Por qué fallan

| Pruebas | Por qué |
|---|---|
| CP-1291 y CP-1292 | `Usuario` no tiene `registrar_con_google`. |
| CP-1293 | `Usuario` no tiene `id_google_usuario`. |
| CP-1294 | No existe la dirección `usuarios:iniciar_sesion_con_google`. |
| CP-1295 a CP-1302 | No existe el módulo `apps.usuarios.views.google`, donde las pruebas reemplazan la conexión con Google. |

Falta implementar todo el paso.

## 3. Un esperado corregido durante la implementación

En la copia, con la implementación, CP-1294 falló: esperaba el texto "…registrate con Google." pegado al punto, pero el ayudante de la prueba cambia cada etiqueta por un espacio, y el enlace deja "…registrate con Google .". La pantalla mostraba el texto correcto: se corrigió la prueba para no contar ese espacio.
