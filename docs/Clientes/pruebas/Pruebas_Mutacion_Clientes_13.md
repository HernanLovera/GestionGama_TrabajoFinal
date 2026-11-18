# Pruebas — Mutación 13 — Clientes (y usuarios y roles)

| | |
|---|---|
| **Fecha** | 13/11/2026 |
| **Módulo** | La reactivación de clientes y de usuarios (D-744 a D-752) |
| **Pruebas** | Las del modelo, el admin y la pantalla de clientes, el modelo de usuarios, la reactivación de usuarios y el modelo de roles |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_14.md](Pruebas_FVerde_Clientes_14.md) |
| **Método** | 24 mutantes, en tres copias en paralelo; cada uno se aplica, se corren las pruebas y se restaura |

---

## 1. Resultado

**24 de 24 detectados.** No hubo huecos que cerrar. El estilo dorado del botón (`.btn-reactivar`) no se mutó: es solo cómo se ve, y lo revisa el autor en la pantalla (como C01 de la mutación 30 de inventario).

| Mutante | Qué cambia | Lo detecta |
|---|---|---|
| R01 | Un cliente activo se reactiva | CP-1338 |
| R02 | La reactivación del cliente no relee | CP-1339 |
| R03 | La reactivación del cliente no guarda | CP-1337 |
| R04 | El admin sin la acción | CP-1340 |
| R05 | El admin informa otra cosa | CP-1340 |
| R06 | La reactivación con el permiso de la baja | CP-1345 |
| R07 | La vista no controla que el cliente esté dado de baja | CP-1344 |
| R08 | La confirmación sin el aviso | CP-1342 |
| R09 | El correo con otro asunto | CP-1343 |
| R10 | El anuncio con otro nombre | CP-1343 |
| R11 | El mensaje sin el nombre del cliente | CP-1343 |
| R12 | El botón sin el permiso | CP-1341 |
| R13 | El botón sin su estilo | CP-1341 |
| U01 | Un usuario activo o pendiente se reactiva | CP-1349 |
| U02 | La reactivación deja la baja en verdadero | CP-1348 |
| U03 | La reactivación del usuario no relee | CP-1351 |
| U04 | Sin controlar que sea el gerente | CP-1360 |
| U05 | La vista no controla que el usuario esté dado de baja | CP-1359 |
| U06 | Sin controlar la contraseña | CP-1354 |
| U07 | El correo con otro asunto | CP-1355 |
| U08 | El anuncio con otro nombre | CP-1355 |
| U09 | Sin el botón en los inactivos | CP-1352 |
| M01 | La migración le da el permiso solo al gerente | CP-1341 (el empleado no ve el botón) |
| M02 | Deshacer la migración no borra el permiso | CP-1332 (deshace todas las migraciones de roles y, al rehacerlas, el permiso ya existe) |
