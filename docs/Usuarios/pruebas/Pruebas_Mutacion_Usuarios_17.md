# Pruebas — Mutación 17 — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: la contraseña no vuelve en la confirmación del registro (D-677) |
| **Pruebas** | `apps/usuarios/tests/test_registro.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_14.md](Pruebas_FVerde_Usuarios_14.md) |
| **Método** | 8 mutantes de la vista `confirmar_registro` y de la ventana de confirmación, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura. |

---

## 1. Resultado

**8 de 8 detectados.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| R01 | La copia vuelve a llevar las dos contraseñas | CP-1278 |
| R02 | La copia lleva la confirmación de la contraseña | CP-1278 |
| R03 | La copia lleva la contraseña | CP-1278 |
| R04 | La copia tampoco lleva el correo | CP-1164 |
| T01 | Aceptar no incluye las contraseñas de la pantalla | CP-1278 |
| T02 | Aceptar incluye solo la contraseña | CP-1278 |
| T03 | Aceptar incluye campos que no existen en la pantalla | CP-1278 |
| T04 | La ventana sin la copia oculta | CP-1169 |
