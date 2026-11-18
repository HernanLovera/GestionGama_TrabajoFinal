# Pruebas — Mutación 15 — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: los avisos del inicio de sesión, con un formulario (D-676) |
| **Pruebas** | `apps/usuarios/tests/test_sesion.py`, `apps/comun/tests/test_sesion.py` y `apps/usuarios/tests/test_registro.py` (sin CP-1148 y CP-1149, que fallan a propósito) |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_12.md](Pruebas_FVerde_Usuarios_12.md) |
| **Método** | 12 mutantes de `AvisosLoginForm` y de la vista, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura. |

---

## 1. Resultado

**11 de 12 detectados.**

| Mutante | Qué cambia | Resultado |
|---|---|---|
| S01 | La sesión vencida con cualquier valor no vacío | Detectado |
| S02 | La sesión vencida siempre | Detectado |
| S03 | La sesión vencida también con el valor vacío | Detectado |
| S04 | El registro con cualquier valor no vacío | Detectado |
| S05 | El registro nunca | Detectado |
| S06 | El registro obligatorio | Detectado |
| S07 | La sesión vencida sin quitar los espacios de los extremos | **Sobrevive** |
| V01 | La vista usa los datos sin controlar el formulario | Detectado |
| V02 | Los avisos cambiados | Detectado |
| V03 | La vista vuelve a leer la dirección directo | Detectado |
| V04 | Sin el mensaje del registro | Detectado |
| V05 | Los avisos también al enviar el formulario | Detectado |

## 2. El que sobrevivió

| Mutante | Por qué | Qué se hizo |
|---|---|---|
| S07 | Los campos de texto quitan solos los espacios de los extremos: `?sesion_vencida=%201` o `?registro=%20pendiente%20` mostraban el aviso, aunque D-676 pide el valor exacto. Ninguna prueba lo controlaba, así que quitar o dejar el recorte daba lo mismo. | **Aprobado por el autor:** el paso 5 de CP-1277 suma los dos valores con espacios (sin aviso), y los dos campos no quitan los espacios (`strip=False`). Ver la fase verde 13 y la mutación 16. |
