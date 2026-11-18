# Pruebas — Recorrido completo 1 — Usuarios

| | |
|---|---|
| **Fecha** | 16/11/2026 |
| **Módulo** | Usuarios: el recorrido completo CP-1628 (D-905) |
| **Pruebas** | `apps/usuarios/tests/test_google.py`, sección 18 (CP-1628) |
| **Documento de pruebas** | [PRUEBAS_usuarios_pantallas.md](PRUEBAS_usuarios_pantallas.md) |
| **Motivo** | Pedido del autor (16/11/2026): cada función con un caso de su flujo completo, no solo de las etapas por separado. Se escribe como un caso más del módulo, como si se hubiera escrito en su fase roja, basado solo en el comportamiento que debe tener el sistema. |
| **Cambios en el proyecto** | Solo la prueba. El código del sistema no cambia (no hay IMPL). |

---

## 1. Ejecución

En el proyecto, solo las pruebas de los tres recorridos completos (CP-1628 a CP-1630), no la suite completa (pedido del autor):

```
pytest apps/usuarios/tests/test_google.py::TestRecorridoCompletoDelRegistroConGoogle \
       apps/ventas/tests/test_vistas_confirmar_reserva.py::TestRecorridoCompletoDeUnaReserva \
       apps/proveedores/tests/test_vistas_grafico.py::TestRecorridoCompletoDeUnCatalogo
```

Resultado: **3 pasan, 0 fallan.** Los hooks de pre-commit (black, ruff, bandit) pasan sobre los tres archivos.

## 2. Resultado por caso de prueba

| CP | Título | Prueba | Resultado |
|---|---|---|---|
| CP-1628 | Del registro con Google al inicio de sesión | `TestRecorridoCompletoDelRegistroConGoogle::test_del_registro_con_google_al_inicio_de_sesion` | PASÓ |

## 3. Observaciones

- El caso verifica solo el funcionamiento, no los textos, que ya prueban los casos de cada etapa (decisión del autor, respuesta 198).
- Al planear este recorrido se encontró que el correo de la aprobación (D-647) dice &quot;con tu correo y tu contraseña&quot; también a las cuentas registradas con Google, que no tienen contraseña. El autor lo dejó pendiente para otro momento; este caso no lo verifica.
