# Pruebas — Mutación general 6

| | |
|---|---|
| **Fecha** | 19/11/2026 |
| **Alcance** | El filtro de estado con botones en la pestaña de las consultas (D-1006) y en la pantalla de usuarios (D-1007) |
| **Pruebas** | Para cada mutante: `apps/proveedores/tests/test_vistas_consultas.py` y `apps/usuarios/tests/test_usuarios.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_General_5.md](Pruebas_Mutacion_General_5.md) |
| **Implementación** | [IMPL-174](../implementaciones/IMPL-174_filtro_de_estado_con_botones.md) |
| **Método** | 9 mutantes, en una copia del proyecto igual a él (con su propia base de pruebas): cada uno cambia una regla, se corren esas pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**9 de 9 detectados.** Ninguno sobrevive.

| Mutante | Qué cambia | Dónde | Resultado |
|---|---|---|---|
| C01 | consultas sin el botón Respondidas | `proveedores/views/consultas.py` | Detectado (CP-1869) |
| C02 | consultas con el rótulo en singular | `proveedores/views/consultas.py` | Detectado (CP-1869) |
| C03 | consultas sin Todas | `proveedores/views/consultas.py` | Detectado (CP-1869) |
| C04 | consultas: ningún botón queda marcado | `consultas.html` | Detectado (CP-1869) |
| C05 | consultas sin Limpiar filtros | `consultas.html` | Detectado (CP-1869) |
| U01 | usuarios sin el botón Activos | `usuarios/views/usuarios.py` | Detectado (CP-1870) |
| U02 | usuarios con el orden cambiado | `usuarios/views/usuarios.py` | Detectado (CP-1870) |
| U03 | usuarios: ningún botón queda marcado | `usuarios.html` | Detectado (CP-1870) |
| U04 | usuarios sin Limpiar filtros | `usuarios.html` | Detectado (CP-1870) |
