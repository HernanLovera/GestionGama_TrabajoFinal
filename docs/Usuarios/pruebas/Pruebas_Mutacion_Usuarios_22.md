# Pruebas — Mutación 22 — Usuarios

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Gestión de usuarios: el diseño de Mi cuenta (D-698) |
| **Pruebas** | `apps/usuarios/tests/test_mi_cuenta.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_19.md](Pruebas_FVerde_Usuarios_19.md) |
| **Método** | 12 mutantes de la plantilla de la ventana, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura. Los estilos no se mutan: las pruebas controlan qué se muestra y dónde, no cómo se ve. |

---

## 1. Resultado

**12 de 12 detectados.**

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| D01 | Sin la X | CP-1265 |
| D02 | Con un botón "Cerrar" | CP-1265 |
| D03 | Solo el nombre en la cabecera | CP-1265 |
| D04 | El botón de Google con una acción | CP-1265 |
| D05 | El DNI sin puntos | CP-1265 |
| D06 | La dirección muestra el teléfono | CP-1265 |
| D07 | Los roles en una sola fila | CP-1265 |
| D08 | Sin el texto de cuando no hay roles | CP-1266 |
| D09 | El panel de Configuración a la vista | CP-1303 |
| D10 | Configuración abierta al empezar | CP-1303 |
| D11 | Sin la función de las pestañas | CP-1303 |
| D12 | "Modificar datos" sin el formulario | CP-1265 |
