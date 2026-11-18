# Pruebas — Mutación 1 — Usuarios

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de usuarios: el modelo del usuario y los permisos desde la base (pasos 1 y 2 del plan, juntos, D-559) |
| **Pruebas** | `apps/usuarios/tests/`, `apps/roles/tests/`, `apps/inventario/tests/test_vistas_historial.py` y `apps/ventas/tests/test_admin.py` |
| **Ejecución anterior** | [Pruebas_FVerde_Usuarios_1.md](Pruebas_FVerde_Usuarios_1.md) |
| **Método** | 57 mutantes, cada uno un cambio pequeño en el código (el modelo, el gerente inicial, la migración de las reglas, los permisos, el rol Empleado, el historial y el menú), en tres copias en paralelo, cada una con su propia base de prueba. Para cada mutante se corren las pruebas hasta la primera falla. |

---

## 1. Resultado

**53 de 57 detectados.**

| Mutante | Cambio | Resultado | Prueba que lo detecta |
|---|---|---|---|
| D01 | Nombre sin quitar espacios | Detectado | CP-1084 |
| D02 | Nombre sin regla de letras | Detectado | CP-1087 |
| D03 | DNI que empieza con 0 | Detectado | CP-1089 |
| D04 | Teléfono de 9 dígitos | Detectado | CP-1090 |
| D05 | Correo con IP | Detectado | CP-1091 |
| D06 | Correo con localhost | Detectado | CP-1091 |
| D07 | Registro sin validar los datos | Detectado | CP-1085 |
| D08 | Registro sin volver a validar ante la base | Detectado | CP-1096 |
| D09 | Registro activo | Detectado | CP-1083 |
| D10 | Registro sin el rol Empleado | Detectado | CP-1083 |
| D11 | Registro con el Empleado por nombre | Detectado | CP-1097 |
| D12 | Tema por defecto oscuro | Detectado | CP-1083 |
| D13 | Se muestra como Apellido, Nombre | Detectado | CP-1014 (ventas) |
| C01 | Sin el largo mínimo | Detectado | CP-1092 |
| C02 | Sin la mayúscula | Detectado | CP-1092 |
| C03 | Sin el número | Detectado | CP-1092 |
| C04 | El espacio cuenta como especial | Detectado | CP-1092 |
| C05 | Sin la similitud | Detectado | CP-1093 |
| C06 | Similitud sin el DNI | Detectado | CP-1093 |
| C07 | Sin las comunes | Detectado | CP-1093 |
| C08 | Sin solo números | Detectado | CP-1093 |
| C09 | Contraseña sin cifrar | Detectado | CP-1083 |
| C10 | Contraseña sin espacios | Detectado | CP-1084 |
| E01 | Activo aunque esté de baja | **Sobrevive** | — |
| E02 | Activo aunque esté pendiente | Detectado | CP-1105 |
| O01 | Confirmar sin bloquear | **Sobrevive** | — |
| O02 | Confirmar uno no pendiente | Detectado | CP-1099 / CP-1101 |
| O03 | Rechazar uno no pendiente | Detectado | CP-1099 / CP-1101 |
| O04 | Rechazar sin borrar | Detectado | CP-1100 |
| O05 | Modificar sin bloquear | Detectado | CP-1115 |
| O06 | Modificar uno no activo | Detectado | CP-1105 |
| O07 | Modificar sin validar | Detectado | CP-1104 |
| O08 | Modificar sin quitar espacios | **Sobrevive** | — |
| R01 | Roles sin bloquear | Detectado | CP-1115 |
| R02 | Roles de uno no activo | Detectado | CP-1110 |
| R03 | Roles del usuario gerente | Detectado | CP-1109 |
| R04 | Asignar el rol de gerente | Detectado | CP-1108 |
| R05 | Asignar un rol dado de baja | Detectado | CP-1108 |
| B01 | Baja sin bloquear | Detectado | CP-1115 |
| B02 | Baja del usuario gerente | Detectado | CP-1113 |
| B03 | Baja de uno no activo | Detectado | CP-1114 |
| B04 | Baja sin pasar a Inactivo | Detectado | CP-1112 |
| K01 | La base sin la coherencia del estado | Detectado | CP-1119 |
| G01 | Un segundo gerente | Detectado | CP-1117 |
| G02 | Gerente sin el rol | Detectado | CP-1116 |
| G03 | Gerente pendiente | Detectado | CP-1116 |
| G04 | Gerente sin acceso al admin | Detectado | CP-1116 |
| P01 | Permisos de un usuario no activo | Detectado | CP-1128 |
| P02 | Permisos de un rol dado de baja | Detectado | CP-1129 |
| P03 | Gerente no activo | **Sobrevive** | — |
| P04 | Gerente con cualquier rol | Detectado | CP-1133 |
| P05 | Revocar sin hacer nada | Detectado | CP-1111 |
| X01 | El Empleado es otro id | Detectado | CP-1083 |
| X02 | El Empleado se da de baja | Detectado | CP-1125 |
| X03 | El Empleado se elimina | Detectado | CP-1123 |
| H01 | Historial sin permiso | Detectado | CP-1134 |
| T01 | Administración para todos | Detectado | CP-1133 |

Dos mutantes (R01 y B01) se corrigieron y se volvieron a correr: el texto que buscaban también aparecía, con más sangría, dentro de la modificación; así R01 rompía la sintaxis y B01 mutaba la operación de los roles. Corregidos, los dos se detectan.

## 2. Los que sobreviven

| Mutante | Por qué sobrevive | Qué se propone |
|---|---|---|
| E01 | **Equivalente.** La base impide un usuario dado de baja que no esté Inactivo (CP-1119): si el estado es Activo, no está dado de baja. | Nada. |
| O01 | La confirmación sin bloquear igual espera al rechazo en CP-1102, porque guardar el estado bloquea la fila. Pero el orden inverso no está probado: **si el rechazo va primero y borra la cuenta, la confirmación que llega después termina en un error del sistema (`DoesNotExist`) en lugar de un mensaje**; lo mismo con dos rechazos simultáneos. | Decidir el mensaje y un caso nuevo. |
| O08 | CP-1103 prueba los espacios de los extremos solo en el nombre. | Agregar a CP-1103 espacios en el apellido, el teléfono y la dirección. |
| P03 | Ningún caso tiene un usuario con el rol de gerente que no esté activo (por las operaciones no puede pasar: se controla igual, D-575). | Un paso más en CP-1132, con ese usuario guardado directamente en la base. |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/mut_usr1_*.txt`).
