# Pruebas — Mutación 3 — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: inicio y cierre de sesión (paso 3) |
| **Pruebas** | `apps/usuarios/tests/test_sesion.py` y `apps/comun/tests/test_sesion.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_3.md](Pruebas_FVerde_Usuarios_3.md) |
| **Método** | 46 mutantes, en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. En las copias, CP-1148 y CP-1149 no miran el botón Pedidos, para que puedan detectar los demás cambios. |

---

## 1. Resultado

**42 de 46 detectados.**

| Grupo | Mutantes | Detectados |
|---|---|---|
| El formulario (credenciales, estados, bloqueo, aviso del bloqueo) | F01 a F18 | 15 |
| Las vistas (destino, avisos, dispositivo, pantalla sin pantallas, cierre) | V01 a V14 | 13 |
| La primera pantalla | S01 a S03 | 3 |
| La tarea de las sesiones vencidas y su programación | K01 a K07 | 7 |
| Sin guardar en el navegador | N01 | 1 |
| Las plantillas (mensajes, menú, ventana) | T01 a T03 | 3 |

## 2. Los que sobrevivieron

| Mutante | Cambio | Por qué sobrevivió |
|---|---|---|
| F08 | Los campos vacíos cuentan como intento fallido | CP-1154 enviaba solo 2 veces sin el correo, y CP-1142 no comprobaba que no se informaran credenciales inválidas. |
| F14 | Los fallos de todos los dispositivos se cuentan juntos | Ningún caso hacía fallar a dos dispositivos. |
| F18 | La cuenta de los fallos vence a los 5 minutos | Ningún caso dejaba pasar tiempo entre los fallos. |
| V14 | La ventana de la confirmación del cierre sin sesión | Ningún caso la pedía sin sesión. |

Los cuatro son huecos de las pruebas, no errores del código. Se cierran en la mutación 4.

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_u3_*.txt`; runner `mutacion_usuarios3.py`).
