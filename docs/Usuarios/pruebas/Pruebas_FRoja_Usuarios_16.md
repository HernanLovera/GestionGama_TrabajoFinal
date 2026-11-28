# Pruebas — Fase roja 16 (TDD) — Usuarios

| | |
|---|---|
| **Fecha** | 27/11/2026 |
| **Módulo** | Usuarios: Mi cuenta sin la pestaña &quot;Configuración&quot; (D-1300) |
| **Pruebas** | CP-1303 (`apps/usuarios/tests/test_mi_cuenta.py::TestLaConsulta::test_la_pestana`) |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_21.md](Pruebas_FVerde_Usuarios_21.md) |
| **Cambios en el proyecto** | D-1300 y CP-1303 en [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md), aprobados por el autor (respuestas 1256 a 1259, 27/11/2026). La prueba cambiada, `test_las_pestanas` renombrada a `test_la_pestana`, aprobada por el autor. Sin cambios en el código del sistema. |

---

## 1. Ejecución

En el proyecto: `pytest apps/usuarios/tests/test_mi_cuenta.py`, creando la base de prueba (las pruebas de Mi cuenta, las que cubren el cambio). Los hooks pasan.

## 2. Resumen

- **1 falla y 12 pasan.** Falla CP-1303: la ventana todavía tiene la pestaña &quot;Configuración&quot; además de &quot;Mi cuenta&quot;.

## 3. Detalle

| Prueba | Resultado | Por qué |
|---|---|---|
| CP-1303 | falla | Las pestañas son `[('Mi cuenta', True), ('Configuración', False)]` y se espera solo `[('Mi cuenta', True)]`. |
| Las demás de Mi cuenta | pasan | Sin cambios. |
