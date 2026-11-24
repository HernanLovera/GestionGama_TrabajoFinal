# Pruebas — Modelo del módulo de Roles

| | |
|---|---|
| **Módulo** | Gestión de roles (modelo) |
| **Alcance de esta versión** | Paso 1 del plan del módulo (D-536); el rol Empleado protegido (D-573), agregado en el paso 1 de usuarios; la modificación de los permisos (D-622), agregada en el paso 4: los modelos `Rol` y `Permiso`, los permisos y los roles iniciales, las reglas de los datos del rol, el nombre único, el alta, la modificación, la baja lógica con la revocación a los usuarios, la protección del rol de gerente y el admin (CU-70 a CU-72, CO-74 a CO-80, RF-20, RF-21). |
| **Código de pruebas** | `apps/roles/tests/test_models.py`, `apps/roles/tests/test_admin.py`, con `apps/roles/tests/conftest.py` |
| **Documentos relacionados** | [PRUEBAS_inventario_modelos.md](../../Inventario/pruebas/PRUEBAS_inventario_modelos.md) (D-04, D-06, D-07, D-16, D-39, D-530); [PRUEBAS_clientes_modelos.md](../../Clientes/pruebas/PRUEBAS_clientes_modelos.md) (D-428, D-528) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global (CP-1032 y D-536 en adelante). El estado se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **Qué se prueba.** Los datos que carga la migración: los permisos (D-538) y los roles iniciales (D-539), con la forma de reconocer el rol de gerente (D-540). Lo propio del modelo: las reglas de los datos (D-541), el nombre único (D-542), el alta, la modificación y la baja (D-543), el estado del rol y las operaciones simultáneas (D-544), el rol de gerente (D-545), la revocación a los usuarios (D-546), los mensajes (D-547) y el admin (D-548).
- **Cómo.** Como dice D-549. Las operaciones se usan como las usará la pantalla; &quot;guardar sin validar&quot; escribe directamente en la base, para verificar que la base rechace un nombre repetido aunque la validación no se ejecute.
- **Valores.** Cada regla se prueba con valores válidos e inválidos, incluidos los límites (50 caracteres del nombre, 500 de la descripción), los datos con solo espacios, las mayúsculas y las tildes.

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-536 | **Plan del módulo** (pedido del autor, 09/11/2026). Paso 1: el modelo de roles y permisos, con sus reglas, sus operaciones y los datos iniciales. Paso 2: la pantalla principal, con la lista de roles y la búsqueda por nombre (CU-75). Pasos 3, 4 y 5: el alta (CU-70), la modificación (CU-71) y la baja (CU-72), cada uno por separado. Paso 6: la consulta de los permisos de un rol (CU-73). Después sigue el módulo de usuarios, y recién entonces la consulta de los usuarios con un rol (CU-74). Hasta el módulo de usuarios, `tiene_permiso` y el campo `rol` del usuario no cambian: pasar a los roles reales necesita la relación entre usuarios y roles y la asignación de roles (CU-46). |
| D-537 | **La app y las tablas** (modelo relacional; respuestas del autor, 09/11/2026). App nueva `apps/roles`, creada con `startapp`. `Permiso`: `nombre` (hasta 50 caracteres, obligatorio y único, porque el sistema identifica cada permiso por su nombre al controlarlo, D-80; la base lo impide también, para que una migración futura no pueda agregar un permiso repetido) y `descripcion` (hasta 500, obligatoria). `Rol`: `nombre_rol` (hasta 50), `descripcion` (hasta 500), los dos obligatorios, y `baja` (baja lógica, D-07). La relación `Rol_Permiso` es el campo `permisos` del rol, con la tabla intermedia de Django (D-04); las claves son las de Django (D-06). La descripción del rol y la del permiso pasan de 200 a 500 caracteres (cambio del autor del modelo relacional y de CU-70). |
| D-538 | **Los permisos son fijos** (respuestas del autor, 09/11/2026). Los define el sistema, uno por operación, y ningún caso de uso los crea, los modifica ni los borra; por eso no tienen pantallas propias. Los carga la migración de datos de la app, con los 32 permisos que ya usan los módulos implementados, con los nombres de hoy y las descripciones del autor (tabla de la sección 2.1). Cada módulo que se implemente más adelante agrega sus permisos con su propia migración, y se los asigna también al rol de gerente (D-539). |
| D-539 | **Los roles iniciales** (RF-20, RF-21; respuestas del autor, 09/11/2026). La migración de datos crea dos roles activos. **Gerente**, con el id 1, descripción &quot;Acceso total al sistema.&quot; y **todos** los permisos: siempre debe tenerlos todos. **Empleado**, con el id 2, descripción &quot;Gestión de productos, descuentos, ventas, reservas y clientes.&quot; y todos los permisos menos `inventario.modificar_formula`, porque el Empleado es actor de los casos de uso de todos los demás y no de CU-24 (respuesta del autor). Después, la migración avanza el contador de los id de la tabla, para que los roles nuevos empiecen en el 3. |
| D-540 | **Cómo se reconoce el rol de gerente** (respuestas del autor, 09/11/2026). Por su id, que es el 1 y no cambia nunca, porque el rol no se modifica, no se da de baja ni se elimina (D-545). La propiedad `rol.es_gerente` dice si el rol es el de gerente; el 1 está escrito solo dentro de ella. Si más adelante una consulta a la base necesita el número, se decide en ese momento. |
| D-541 | **Los datos del rol** (CU-70 pasos 3 y 4; modelo relacional; respuestas del autor, 09/11/2026). El nombre y la descripción son obligatorios, se guardan sin los espacios de los extremos (un dato con solo espacios queda vacío) y admiten cualquier carácter. Largos: el nombre, 50 caracteres; la descripción, 500. |
| D-542 | **El nombre es único** (CU-70 excepción; modelo relacional; respuestas del autor, 09/11/2026). Entre los roles activos y sin distinguir mayúsculas, como las clasificaciones de inventario (D-16): las tildes sí se distinguen. El nombre de un rol dado de baja se puede volver a usar. Como el rol de gerente nunca se da de baja, nadie puede crear otro rol llamado &quot;Gerente&quot;. La base lo impide también ante dos altas simultáneas: la segunda informa el mismo error del nombre repetido, y no un error de la base (como D-428). |
| D-543 | **Operaciones** (DSD de CO-74 a CO-80; respuestas del autor, 09/11/2026). `Rol.crear(nombre_rol, descripcion, permisos)` registra el rol activo con los permisos recibidos (al menos uno, CU-70 paso 4 y RF-21) y lo devuelve. `rol.modificar(nombre_rol, descripcion)` cambia **solo** el nombre y la descripción, nunca los permisos (CU-71, CO-78; respuesta del autor), y devuelve el rol. `rol.dar_baja()` lo da de baja de forma lógica, conservando sus datos y sus permisos, y le revoca el rol a todos los usuarios que lo tenían (CU-72 paso 4, CO-80; D-546). Los datos inválidos se informan todos juntos, cada uno en su dato (el de los permisos, en `permisos`), y no se guarda nada. |
| D-544 | **Estado del rol y operaciones simultáneas** (CU-71, CU-72; respuesta del autor, 09/11/2026). No se modifica ni se da de baja un rol dado de baja. La modificación y la baja se hacen en una transacción, con el rol bloqueado y releído de la base, como en inventario (D-530): dos operaciones simultáneas sobre el mismo rol se hacen de a una, y la segunda ve el estado que dejó la primera. |
| D-545 | **El rol de gerente es intocable** (CU-71 excepción 2, CU-72 excepción 2a, RF-21; respuestas del autor, 09/11/2026). No se puede modificar, dar de baja ni eliminar, ni desde las pantallas ni desde el admin: lo rechazan las operaciones del modelo (`modificar`, `dar_baja` y el borrado del rol), con su mensaje. Que no se pueda asignar a nadie es del módulo de usuarios. El borrado en bloque de Django (`Rol.objects.filter(...).delete()`) no pasa por el borrado del rol; no lo usa ninguna pantalla ni el admin, así que solo quedaría al alcance de quien maneja el servidor, como en los demás módulos. Un rol que no es el de gerente solo se borra por código: nunca desde el admin ni desde las pantallas (respuesta del autor, 09/11/2026). |
| D-546 | **Revocar el rol a los usuarios** (CU-72 paso 4, CO-80; RF-21; respuestas del autor, 09/11/2026). La relación entre usuarios y roles es del módulo de usuarios, que todavía no existe. La baja llama a un punto de contacto, `revocar_rol(rol)`, en `apps/usuarios/servicios.py`, dentro de su transacción: si falla, la baja se deshace. **Por ahora no hace nada** (no lanza `NotImplementedError` como D-39, porque así la baja de rol no funcionaría en el sistema), ya que ningún usuario puede tener todavía un rol de esta tabla. Las pruebas del modelo lo reemplazan por un simulador, y la prueba de integración queda omitida hasta el módulo de usuarios. La lista de los usuarios que lo tienen, en la confirmación, es del paso 5. |
| D-547 | **Mensajes** (respuestas del autor, 09/11/2026). El nombre es obligatorio.; La descripción es obligatoria.; El nombre no puede superar los 50 caracteres.; La descripción no puede superar los 500 caracteres.; Ya existe un rol con ese nombre.; El rol debe tener al menos un permiso.; El rol de gerente no se puede modificar.; El rol de gerente no se puede dar de baja.; El rol de gerente no se puede eliminar.; No se puede modificar: el rol está dado de baja.; El rol ya está dado de baja. |
| D-548 | **El admin de roles** (respuestas del autor, 09/11/2026; como el de clientes, D-528). Herramienta de respaldo durante el desarrollo. De un rol se modifican el nombre y la descripción, con `Rol.modificar` (los mismos controles y mensajes que la pantalla); los permisos y la baja son de solo lectura. El rol de gerente y los roles dados de baja solo se consultan. No se agregan roles (el alta tiene su pantalla) y no se borra **ningún** rol. La acción &quot;Dar de baja los seleccionados&quot; usa `dar_baja` e informa, por rol, &quot;Cajero: dado de baja.&quot; o el rechazo del modelo (&quot;Gerente: El rol de gerente no se puede dar de baja.&quot;). Los roles se buscan por nombre y se filtran por la baja. Los permisos solo se consultan. |
| D-573 | **El rol Empleado tampoco se da de baja ni se elimina** (cambio de la documentación del autor, 09/11/2026; lo pide el registro de usuarios, D-565). Como el de gerente, el rol Empleado existe siempre: no se puede dar de baja (El rol de empleado no se puede dar de baja.) ni eliminar, tampoco por código (El rol de empleado no se puede eliminar.). Así su id, el 2, no cambia nunca, y el sistema lo reconoce por él: la propiedad `rol.es_empleado` dice si el rol es el Empleado, con el 2 escrito solo dentro de ella. A diferencia del Gerente, el Empleado sí se modifica (su nombre y su descripción). La acción del admin para dar de baja usa la operación, así que también lo rechaza. Modifica D-545. La decisión se toma en el paso 1 de usuarios y se implementa junto con él. |
| D-622 | **La modificación también cambia los permisos** (RF-21; respuesta del autor, 11/11/2026; modifica D-543). `rol.modificar(nombre_rol, descripcion, permisos)` cambia el nombre, la descripción y los permisos: el rol queda exactamente con los permisos recibidos, al menos uno (&quot;El rol debe tener al menos un permiso.&quot;, en `permisos`, junto con los demás errores). Lo demás de D-543 y D-544 no cambia: se hace con el rol bloqueado y releído, el rol de gerente y uno dado de baja no se modifican, y con datos inválidos no cambia nada (tampoco los permisos). Como los permisos se leen de la base en cada pedido (D-574), un cambio se aplica en el momento a todos los usuarios que tienen el rol. En el admin, los permisos siguen siendo de solo lectura (D-548): la modificación desde el admin conserva los que el rol ya tiene. Las pruebas que ya llamaban a `modificar` (CP-1046 a CP-1050, CP-1056, CP-1066, CP-1124 y, en usuarios, CP-1097) le pasan ahora los permisos que el rol ya tenía: lo que esperan no cambia. |
| D-549 | **Cómo se prueba.** Pruebas unitarias del modelo sobre la base de prueba, que tiene los datos de la migración (los permisos y los roles iniciales). El punto de contacto de usuarios se reemplaza por un simulador que registra si lo llamaron y con qué rol; la prueba de integración queda omitida (D-546). Las operaciones simultáneas se ejecutan con dos conexiones: la segunda corre en otro hilo y se verifica que espere a que termine la primera, como en ventas y clientes. Esas pruebas vacían la base al terminar, así que no dependen de los datos de la migración: crean el rol y el permiso que usan. El admin se prueba con una sesión de un superusuario, como en clientes. |
| D-706 | **Valores por defecto del rol** (respuesta del autor, 12/11/2026; como D-704 y D-705). `baja` es falso por defecto: un rol nuevo nunca está dado de baja, así que no cambia lo que hace el sistema; el modelo relacional lo agrega. |
| D-752 | **El permiso de reactivar clientes** (CU-127; RF-20; respuesta del autor, 13/11/2026). Nuevo permiso `clientes.reactivar_cliente`, &quot;Permite reactivar un cliente dado de baja.&quot;, en los permisos del sistema: pasan a ser 32, y el Empleado tiene 31 (cambia lo esperado de CP-1032, CP-1033, CP-1121 y CP-1122; de CP-1193 y CP-1227 en el documento de pantallas de roles, y de CP-1126 en el del modelo de usuarios; en las precondiciones, los 32 permisos pasan a ser 32). Lo agrega la migración `roles/0004_permiso_de_reactivar_clientes`, que se lo asigna a todos los roles que tienen `clientes.baja_cliente` (Gerente, Empleado y los creados con ese permiso), con dos funciones, como las otras migraciones de datos: `agregar_permiso` y `quitar_permiso` (al deshacerla, el permiso se borra). Hay que agregarlo a RF-20. |
| D-806 | **El permiso de ver los proveedores** (paso 2 del módulo de proveedores; la decisión completa está en [PRUEBAS_proveedores_pantallas.md](../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md)). Nuevo permiso `proveedores.ver_proveedores`, en los permisos del sistema (son 33) y en los roles Gerente y Empleado (el Empleado tiene 32), con una migración de datos (`0005_permiso_de_ver_proveedores`). Los módulos de la ventana de un rol pasan a ser cinco: Clientes, Descuentos, Inventario, Proveedores y Ventas. Lo esperado de CP-1032, CP-1033, CP-1061, CP-1067, CP-1123 y CP-1124 se actualizó; CP-1456 prueba la migración. |
| D-817 | **Los permisos de las operaciones de proveedores** (paso 3 del módulo de proveedores; la decisión completa está en [PRUEBAS_proveedores_pantallas.md](../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md)). Nuevos permisos `proveedores.alta_proveedor`, `proveedores.modificar_proveedor` y `proveedores.baja_proveedor`, solo para el rol Gerente, con una migración de datos (`0006_permisos_de_proveedores`). Los permisos del sistema son 36: el Gerente los tiene todos y el Empleado sigue con 32 (todos menos la fórmula y estos tres). Lo esperado de CP-1032, CP-1033, CP-1061 y CP-1067 se actualizó; CP-1484 prueba la migración. |
| D-870 | **La descripción del permiso de ver los proveedores** (paso 12 del módulo de proveedores; respuesta del autor, 15/11/2026; en <a href="../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md">PRUEBAS_proveedores_pantallas.md</a>). La descripción de `proveedores.ver_proveedores` agrega &quot;y a la pestaña del gráfico de precios&quot;: la migración `0007_descripcion_de_ver_proveedores` la cambia, y deshacerla vuelve a la anterior. Cambia lo esperado de CP-1032. |
| D-888 | **El permiso de realizar consultas de disponibilidad** (paso 7 del módulo de proveedores; respuestas del autor, 15/11/2026; la decisión completa está en <a href="../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md">PRUEBAS_proveedores_pantallas.md</a>). Nuevo permiso `proveedores.realizar_consulta`, &quot;Permite realizar consultas de disponibilidad a los proveedores.&quot;, solo para el rol Gerente, con una migración de datos (`0008_permiso_de_realizar_consultas`, como `0006`). Los permisos del sistema son 37: el Gerente los tiene todos y el Empleado sigue con 32. Lo esperado de CP-1032, CP-1033, CP-1061 y CP-1067 se actualiza; CP-1621 prueba la migración. |
| D-759 | **poblar_roles** (pedido del autor, 13/11/2026). Comando nuevo de datos de ejemplo, como poblar_inventario y poblar_descuentos: crea, con la operación del modelo (`Rol.crear`), tres roles además de Gerente y Empleado: &quot;Cajero&quot; (&quot;Registra y cobra ventas, gestiona las reservas y los clientes.&quot;; todos los permisos de ventas y de clientes), &quot;Repositor&quot; (&quot;Gestiona el inventario: productos, clasificaciones, lotes y fraccionamientos.&quot;; todos los permisos de inventario menos modificar la fórmula) y &quot;Encargado de descuentos&quot; (&quot;Gestiona los descuentos por plazo y por expiración.&quot;; todos los permisos de descuentos y el de ver el inventario). No crea usuarios. Repetirlo no duplica: se omite un rol si ya existe uno con ese nombre. Está en `apps/roles/management/commands/poblar_roles.py`; la prueba, en un archivo nuevo, `apps/roles/tests/test_comandos.py`. |
| D-925 | **La limpieza de los casos** (respuesta 283 del autor, 17/11/2026; como D-908, D-912, D-916, D-919 y D-922). Se quitan, con su prueba, CP-1034 (el rol de gerente tiene todos los permisos: lo cubre CP-1126, en el documento del modelo de usuarios), CP-1057 (la baja sin el módulo de usuarios, que ya existe) y CP-1058 (la integración de la baja con la revocación); a los dos últimos los cubre CP-1220, en el documento de pantallas. Pasan a ser pasos del caso que queda: CP-1121 a CP-1036, CP-1122 a CP-1053, CP-1123 a CP-1055 y CP-1125 a CP-1064 (el mismo control para el rol de gerente y para el de empleado). Quedan separados la misma regla en el modelo y en la pantalla y las operaciones simultáneas de operaciones distintas. |
| D-927 | **Las pruebas de caja blanca** (respuestas 286 a 288 del autor, 17/11/2026; como D-910, D-914, D-918, D-921 y D-924). Se analizan tres operaciones: el alta, la modificación y la baja de un rol (las consultas quedan afuera, respuesta 286). Para cada una se listan sus decisiones, de la vista al modelo, se cuentan sus caminos independientes y se verifica, con la cobertura de cada prueba de toda la suite, qué caso recorre cada camino; cada decisión se muta y un camino cuenta como recorrido solo si uno de sus casos falla. Cuatro caminos no los recorría ningún caso (en las tres operaciones, el rechazo del modelo después del control de la vista, porque otro cambió el rol en ese instante): se escriben CP-1657 a CP-1659, de caja blanca, con el resultado esperado de la documentación. El mutante que no vuelve a leer el rol en memoria después de rechazar la modificación es equivalente: nadie reusa ese objeto, y lo documentado (no cambia nada) se cumple igual. Quedan como protección (respuestas 216 y 288) las líneas de `Rol.crear` y `Rol.modificar` que vuelven a validar después de que la base rechaza el nombre. El análisis está en la sección 6. |

### 2.1 Los permisos del sistema (D-538)

| # | Nombre | Descripción | Gerente | Empleado |
|---|---|---|---|---|
| 1 | `inventario.alta_categoria` | Permite crear categorías nuevas. | Sí | Sí |
| 2 | `inventario.baja_categoria` | Permite dar de baja categorías. | Sí | Sí |
| 3 | `inventario.alta_marca` | Permite crear marcas nuevas. | Sí | Sí |
| 4 | `inventario.baja_marca` | Permite dar de baja marcas. | Sí | Sí |
| 5 | `inventario.alta_modelo` | Permite crear modelos nuevos. | Sí | Sí |
| 6 | `inventario.baja_modelo` | Permite dar de baja modelos. | Sí | Sí |
| 7 | `inventario.alta_tamano` | Permite crear tamaños nuevos. | Sí | Sí |
| 8 | `inventario.baja_tamano` | Permite dar de baja tamaños. | Sí | Sí |
| 9 | `inventario.ver_inventario` | Permite ingresar al inventario del sistema, ver los productos y su información, y realizar búsquedas mediante texto o filtros. | Sí | Sí |
| 10 | `inventario.alta_producto` | Permite ingresar un nuevo producto al inventario. | Sí | Sí |
| 11 | `inventario.modificar_producto` | Permite modificar los parámetros de un producto ya existente en el inventario (incluyendo su umbral mínimo). | Sí | Sí |
| 12 | `inventario.modificar_formula` | Permite modificar los valores de la fórmula de cálculo (lo cual modifica el precio de venta de todos los productos existentes en el inventario). | Sí | No |
| 13 | `inventario.fraccionar_producto` | Permite fraccionar un producto empaquetado. | Sí | Sí |
| 14 | `inventario.baja_producto` | Permite dar de baja un producto del inventario. | Sí | Sí |
| 15 | `descuentos.ver_descuentos` | Permite ingresar a la lista de descuentos del sistema (pestaña de descuentos por plazo y pestaña de descuentos por expiración), ver los descuentos y su información, ver los productos de un descuento por plazo y los lotes de un descuento por expiración, y realizar búsquedas mediante texto o filtros. | Sí | Sí |
| 16 | `descuentos.alta_descuento_plazo` | Permite crear un descuento por plazo. | Sí | Sí |
| 17 | `descuentos.modificar_descuento_plazo` | Permite modificar los valores de un descuento por plazo. | Sí | Sí |
| 18 | `descuentos.act_desac_descuento` | Permite activar o desactivar un descuento por plazo existente. | Sí | Sí |
| 19 | `descuentos.baja_descuento_plazo` | Permite dar de baja un descuento por plazo existente. | Sí | Sí |
| 20 | `descuentos.alta_descuento_expiracion` | Permite crear un descuento por expiración (para poder crear un descuento por expiración de forma automática al crear un producto expirable, se debe tener este permiso). | Sí | Sí |
| 21 | `descuentos.modificar_descuento_expiracion` | Permite modificar los valores de un descuento por expiración. | Sí | Sí |
| 22 | `descuentos.baja_descuento_expiracion` | Permite dar de baja un descuento por expiración. | Sí | Sí |
| 23 | `inventario.cargar_lotes` | Permite modificar los lotes de un producto expirable (para que el sistema pida la carga de lotes al fraccionar, al aceptar el ingreso de un pedido de mercancía o durante la creación de un producto, se debe tener este permiso). (Antes `descuentos.cargar_lotes`, D-733 en el documento de pantallas de inventario.) |
| 24 | `ventas.ver_ventas` | Permite ingresar al registro de ventas (pestaña de ventas y pestaña de reservas), ver las ventas y su información (detalles de venta o detalles de reserva), y realizar búsquedas mediante texto o filtros. Además, permite ver el historial de descuentos. | Sí | Sí |
| 25 | `ventas.registrar_venta` | Permite registrar y cobrar una venta. | Sí | Sí |
| 26 | `ventas.anular_venta` | Permite anular una venta registrada. | Sí | Sí |
| 27 | `ventas.gestionar_reservas` | Permite confirmar o cancelar una reserva pendiente. | Sí | Sí |
| 28 | `clientes.ver_clientes` | Permite ingresar a la lista de clientes, ver los clientes y su información, y realizar búsquedas mediante texto o filtros. | Sí | Sí |
| 29 | `clientes.alta_cliente` | Permite registrar un cliente en el sistema. | Sí | Sí |
| 30 | `clientes.modificar_cliente` | Permite modificar los valores de un cliente. | Sí | Sí |
| 31 | `clientes.baja_cliente` | Permite dar de baja un cliente. | Sí | Sí |
| 32 | `clientes.reactivar_cliente` | Permite reactivar un cliente dado de baja. | Sí | Sí |
| 33 | `proveedores.ver_proveedores` | Permite ingresar a la lista de proveedores, ver los proveedores y su información, realizar búsquedas mediante texto, ver y descargar el catálogo de precios de un proveedor, ver sus pedidos y consultas pendientes, y acceder a la pestaña de consultas de disponibilidad y a la pestaña del gráfico de precios. (D-870) | Sí | Sí |
| 34 | `proveedores.alta_proveedor` | Permite registrar un proveedor en el sistema. | Sí | No |
| 35 | `proveedores.modificar_proveedor` | Permite modificar los datos de un proveedor. | Sí | No |
| 36 | `proveedores.baja_proveedor` | Permite dar de baja un proveedor. | Sí | No |
| 37 | `proveedores.realizar_consulta` | Permite realizar consultas de disponibilidad a los proveedores. (D-888) | Sí | No |
| 38 | `pedidos.ver_pedidos` | Permite ingresar a la lista de pedidos, ver los pedidos y su información, y realizar búsquedas mediante texto o filtros. (D-1004) | Sí | Sí |
| 39 | `pedidos.realizar_pedido` | Permite realizar pedidos de mercancía a los proveedores, también a partir de una consulta de disponibilidad. (D-1004) | Sí | Sí |
| 40 | `pedidos.confirmar_pedido` | Permite confirmar la llegada o el rechazo de un pedido de mercancía. (D-1004) | Sí | Sí |
| 41 | `inventario.modificar_precio_en_masa` | Permite modificar en un porcentaje el precio de compra de los productos que cumplen los filtros elegidos (lo cual modifica también su precio de venta). (D-1284) | Sí | No |

---

## 3. Casos de prueba

### 1. Permisos y roles iniciales

#### CP-1032 — Los permisos del sistema

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1032)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los permisos del sistema</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que las migraciones carguen los 41 permisos, cada uno con su nombre y su descripción.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; modelo relacional; D-537, D-538, D-752, D-806, D-817, D-870, D-888, D-1284</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar todos los permisos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Hay exactamente 41 permisos, con los nombres y las descripciones de la tabla de la sección 2.1, ni uno más ni uno menos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1033 — Los roles iniciales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1033)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los roles iniciales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración cree los roles Gerente y Empleado, activos, con su id, su descripción y sus permisos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-539, D-752, D-806, D-817, D-888, D-1284</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar el rol con el id 1.</td></tr><tr><td>2</td><td>Consultar el rol con el id 2.</td></tr><tr><td>3</td><td>Consultar todos los roles.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: es &quot;Gerente&quot;, activo, con la descripción &quot;Acceso total al sistema.&quot; Paso 2: es &quot;Empleado&quot;, activo, con la descripción &quot;Gestión de productos, descuentos, ventas, reservas y clientes.&quot; y los 35 permisos que no son `inventario.modificar_formula` ni los de alta, modificación y baja de proveedores ni el de realizar consultas de disponibilidad. Paso 3: no hay otros roles.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1035 — Los roles nuevos no toman los id de los iniciales

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1035)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los roles nuevos no toman los id de los iniciales</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración haya avanzado el contador de los id, para que un rol nuevo no choque con el 1 ni con el 2.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-539</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el rol &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;, permiso `ventas.registrar_venta`).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El rol se registra, con un id mayor que 2. Los roles Gerente y Empleado no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1036 — Reconocer el rol de gerente y el de empleado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1036)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Reconocer el rol de gerente y el de empleado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que `es_gerente` sea verdadero solo para el rol con el id 1, y `es_empleado` solo para el rol con el id 2.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-540, D-573, D-752</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Consultar `es_gerente` de Gerente, de Empleado y de Cajero.</td></tr><tr><td>2</td><td>Consultar `es_empleado` de Gerente, de Empleado y de Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Gerente: verdadero. Empleado y Cajero: falso. Paso 2: Empleado: verdadero. Gerente y Cajero: falso.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1332 — El permiso de cargar lotes pasa a inventario

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1332)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El permiso de cargar lotes pasa a inventario</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración renombre el permiso y que los roles que lo tenían lo conserven, también al deshacerla.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; RF-21; D-733 (documento de pantallas de inventario)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base de prueba está en la migración de roles anterior al cambio (`0002_datos_iniciales`).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El permiso `descuentos.cargar_lotes` está asignado a los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la migración `0003_permiso_de_cargar_lotes`.</td></tr><tr><td>2</td><td>Deshacer la migración (volver a `0002_datos_iniciales`).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No existe `descuentos.cargar_lotes`. Existe `inventario.cargar_lotes`, que es el mismo permiso (el mismo id), con la descripción Permite modificar los lotes de un producto expirable (para que el sistema pida la carga de lotes al fraccionar, al aceptar el ingreso de un pedido de mercancía o durante la creación de un producto, se debe tener este permiso)., y lo tienen los roles Gerente y Empleado. Paso 2: vuelve a existir `descuentos.cargar_lotes` (el mismo id), con la descripción anterior (Permite modificar los lotes de un descuento por expiración (para que el sistema pida la carga de lotes al aceptar el ingreso de un pedido de mercancía o durante la creación de un producto, se debe tener este permiso).), y lo tienen los roles Gerente y Empleado; no existe `inventario.cargar_lotes`.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. Alta de rol

#### CP-1037 — Alta con datos válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1037)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Alta con datos válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta registre el rol activo, con sus datos y exactamente los permisos recibidos, y lo devuelva.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 pasos 3 a 5; CO-74 a CO-76; DSD CO-76; D-543</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el rol &quot;Cajero&quot;, con la descripción &quot;Registra y cobra ventas.&quot; y los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Queda registrado el rol Cajero, activo, con esa descripción y esos dos permisos, ni uno más. La operación devuelve el rol registrado.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1038 — Se quitan los espacios de los extremos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1038)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Se quitan los espacios de los extremos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre y la descripción se guarden sin los espacios de los extremos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 paso 4; D-541</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el rol &quot;&nbsp;&nbsp;Cajero&nbsp;&nbsp;&quot;, con la descripción &quot;&nbsp;&nbsp;Registra y cobra ventas.&nbsp;&nbsp;&quot; y el permiso `ventas.registrar_venta`.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El rol queda con el nombre &quot;Cajero&quot; y la descripción &quot;Registra y cobra ventas.&quot;</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1039 — Datos obligatorios

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1039)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Datos obligatorios</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta se rechace si falta el nombre o la descripción, también si solo tienen espacios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 paso 4 y excepción; modelo relacional; D-541, D-547</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="5" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un rol sin nombre, con la descripción &quot;Registra y cobra ventas.&quot; y el permiso `ventas.registrar_venta`.</td></tr><tr><td>2</td><td>Crear un rol con el nombre &quot;&nbsp;&nbsp;&nbsp;&quot; (solo espacios).</td></tr><tr><td>3</td><td>Crear el rol &quot;Cajero&quot; sin descripción.</td></tr><tr><td>4</td><td>Crear el rol &quot;Cajero&quot; con la descripción &quot;&nbsp;&nbsp;&nbsp;&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 y 2: error en el nombre, El nombre es obligatorio. Pasos 3 y 4: error en la descripción, La descripción es obligatoria. En ningún caso se registra un rol.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1040 — Largo del nombre y de la descripción

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1040)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Largo del nombre y de la descripción</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica los largos máximos, con los valores límite.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-537, D-541, D-547</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un rol con un nombre de 50 caracteres y una descripción de 500.</td></tr><tr><td>2</td><td>Crear un rol con un nombre de 51 caracteres.</td></tr><tr><td>3</td><td>Crear un rol con una descripción de 501 caracteres.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se registra. Paso 2: error en el nombre, El nombre no puede superar los 50 caracteres. Paso 3: error en la descripción, La descripción no puede superar los 500 caracteres. Los pasos 2 y 3 no registran nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1041 — El nombre admite cualquier carácter

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1041)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El nombre admite cualquier carácter</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el nombre y la descripción admitan números, signos y letras con tilde.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-541</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el rol &quot;Encargado de depósito Nº 2 (turno mañana)&quot;, con la descripción &quot;Controla el stock: altas, bajas y fraccionamiento.&quot; y el permiso `inventario.ver_inventario`.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se registra con el nombre y la descripción tal como se escribieron.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1042 — El rol debe tener al menos un permiso

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1042)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El rol debe tener al menos un permiso</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el alta se rechace sin permisos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 paso 4; RF-21; D-543, D-547</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear el rol &quot;Cajero&quot;, con la descripción &quot;Registra y cobra ventas.&quot; y ningún permiso.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Error en los permisos: El rol debe tener al menos un permiso. No se registra el rol.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1043 — Varios errores a la vez

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1043)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Varios errores a la vez</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los datos inválidos se informen todos juntos, cada uno en su dato.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 excepción; D-543</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un rol sin nombre, con una descripción de 501 caracteres y sin permisos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informan los tres errores, cada uno en su dato: El nombre es obligatorio., La descripción no puede superar los 500 caracteres. y El rol debe tener al menos un permiso. No se registra nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1044 — Nombre repetido

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1044)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Nombre repetido</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se repita el nombre de un rol activo, sin distinguir mayúsculas, y que sí se pueda usar el de un rol dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 excepción; modelo relacional; D-542, D-547</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`. Existe el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="6" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Crear un rol con el nombre &quot;cajero&quot;.</td></tr><tr><td>2</td><td>Crear un rol con el nombre &quot;&nbsp;CAJERO&nbsp;&quot;.</td></tr><tr><td>3</td><td>Crear un rol con el nombre &quot;gerente&quot;.</td></tr><tr><td>4</td><td>Crear el rol &quot;Repositor&quot;, con la descripción &quot;Repone la mercadería.&quot; y el permiso `inventario.ver_inventario`.</td></tr><tr><td>5</td><td>Crear el rol &quot;Cajéro&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Pasos 1 a 3: error en el nombre, Ya existe un rol con ese nombre., y no se registra nada. Paso 4: se registra un rol Repositor activo, y el dado de baja no cambia. Paso 5: se registra (las tildes se distinguen).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1045 — Dos altas simultáneas con el mismo nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1045)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos altas simultáneas con el mismo nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos altas al mismo tiempo con el mismo nombre dejen un solo rol, y que la segunda informe el error del nombre repetido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-70 excepción; D-542</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">No existe el rol &quot;Cajero&quot;.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el permiso `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar el alta de &quot;Cajero&quot; en una conexión, sin terminar su transacción.</td></tr><tr><td>2</td><td>En otra conexión, crear &quot;CAJERO&quot;.</td></tr><tr><td>3</td><td>Terminar la primera transacción.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda alta espera a que termine la primera. Queda un solo rol con ese nombre (Cajero), y la segunda alta informa el error en el nombre: Ya existe un rol con ese nombre.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 3. Modificación de rol

#### CP-1046 — Modificar con datos válidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1046)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar con datos válidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación cambie el nombre y la descripción, sin tocar los permisos, y devuelva el rol.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 pasos 3 a 5; CO-77, CO-78; DSD CO-78; D-543, D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Cajero con el nombre &quot;&nbsp;Cajero principal&nbsp;&quot; y la descripción &quot;Registra, cobra y anula ventas.&quot;</td></tr><tr><td>2</td><td>Modificar el rol con el nombre &quot;CAJERO PRINCIPAL&quot; (el suyo, en mayúsculas) y la misma descripción.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: el rol queda con el nombre &quot;Cajero principal&quot; (sin los espacios) y la descripción nueva; sigue activo y con los mismos dos permisos. La operación devuelve el rol. Paso 2: se acepta (su propio nombre no cuenta como repetido).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1047 — Modificar con datos inválidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1047)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar con datos inválidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación aplique las mismas reglas que el alta y no cambie nada si hay errores.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 excepción; D-541, D-547, D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Cajero sin nombre y con una descripción de solo espacios.</td></tr><tr><td>2</td><td>Modificar Cajero con un nombre de 51 caracteres y una descripción de 501.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: El nombre es obligatorio. y La descripción es obligatoria. Paso 2: El nombre no puede superar los 50 caracteres. y La descripción no puede superar los 500 caracteres. Cada error en su dato; Cajero no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1048 — Modificar al nombre de otro rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1048)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar al nombre de otro rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se pueda usar el nombre de otro rol activo, y sí el de uno dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 excepción; D-542, D-547, D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`. Existe el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Cajero con el nombre &quot;empleado&quot;.</td></tr><tr><td>2</td><td>Modificar Cajero con el nombre &quot;Repositor&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: error en el nombre, Ya existe un rol con ese nombre., y Cajero no cambia. Paso 2: se acepta; el rol dado de baja no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1049 — No se modifica el rol de gerente

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1049)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se modifica el rol de gerente</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación del rol de gerente se rechace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 excepción 2; RF-21; D-545, D-547, D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Gerente con el nombre &quot;Dueño&quot; y la descripción &quot;Acceso total.&quot;</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El rol de gerente no se puede modificar. Gerente no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1050 — No se modifica un rol dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1050)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se modifica un rol dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación de un rol dado de baja se rechace.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71; D-544, D-547, D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Repositor con el nombre &quot;Repositor nocturno&quot; y la descripción &quot;Repone de noche.&quot;</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa No se puede modificar: el rol está dado de baja. El rol no cambia y sigue dado de baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1066 — Dos modificaciones simultáneas al mismo nombre

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1066)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dos modificaciones simultáneas al mismo nombre</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que dos modificaciones al mismo tiempo que ponen el mismo nombre a dos roles distintos dejen un solo rol con ese nombre, y que la segunda informe el error del nombre repetido.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71 excepción; D-542, D-544 (agregado por la mutación 1); D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles activos &quot;Cajero&quot; y &quot;Repositor&quot;, con el permiso `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar la modificación de Cajero con el nombre &quot;Vendedor&quot; en una conexión, sin terminar su transacción.</td></tr><tr><td>2</td><td>En otra conexión, modificar Repositor con el nombre &quot;VENDEDOR&quot;.</td></tr><tr><td>3</td><td>Terminar la primera transacción.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La segunda modificación espera a que termine la primera. Queda un solo rol con ese nombre (Vendedor, el que era Cajero), y la segunda informa el error en el nombre: Ya existe un rol con ese nombre. Repositor no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 4. Baja y eliminación de rol

#### CP-1051 — Dar de baja un rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1051)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dar de baja un rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja sea lógica, conserve los datos y los permisos, y revoque el rol a los usuarios.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72 pasos 3 a 5; CO-79, CO-80; DSD CO-80; D-543, D-546</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto de usuarios está reemplazado por un simulador.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cajero queda dado de baja, con su nombre, su descripción y sus dos permisos. Se pidió revocar el rol una sola vez, con Cajero.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1052 — La baja se deshace si falla la revocación

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1052)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La baja se deshace si falla la revocación</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la revocación se haga dentro de la transacción de la baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72 paso 4; D-546</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto de usuarios está reemplazado por un simulador que falla.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja Cajero.</td></tr><tr><td>2</td><td>Consultar si el rol con el que se pidió la baja figura dado de baja (paso agregado por la mutación 1).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la operación informa la falla y Cajero sigue activo en la base. Paso 2: el rol con el que se pidió la baja también figura activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1053 — No se dan de baja el rol de gerente ni el de empleado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1053)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se dan de baja el rol de gerente ni el de empleado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja del rol de gerente y la del rol Empleado se rechacen, sin revocarlos a nadie.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72 excepción 2a; RF-21; D-545, D-547, D-573, D-752</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto de usuarios está reemplazado por un simulador.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja Gerente.</td></tr><tr><td>2</td><td>Dar de baja Empleado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Se informa El rol de gerente no se puede dar de baja. Gerente sigue activo. Paso 2: Se informa El rol de empleado no se puede dar de baja. Empleado sigue activo. En los dos no se pidió revocar nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1054 — Dar de baja un rol ya dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1054)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dar de baja un rol ya dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que no se dé de baja dos veces el mismo rol.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-72; D-544, D-547</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto de usuarios está reemplazado por un simulador.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Dar de baja Repositor.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Se informa El rol ya está dado de baja. No se pidió revocar nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1055 — No se eliminan el rol de gerente ni el de empleado

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1055)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No se eliminan el rol de gerente ni el de empleado</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el borrado del rol de gerente y el del rol Empleado se rechacen.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; D-545, D-547, D-573, D-806</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar el rol Gerente.</td></tr><tr><td>2</td><td>Borrar el rol Empleado.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Se informa El rol de gerente no se puede eliminar. Gerente sigue existiendo, activo y con todos los permisos. Paso 2: Se informa El rol de empleado no se puede eliminar. Empleado sigue existiendo, activo y con sus 35 permisos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1056 — Operaciones simultáneas sobre el mismo rol

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1056)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Operaciones simultáneas sobre el mismo rol</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la baja y la modificación de un mismo rol al mismo tiempo se hagan de a una, y que la segunda vea el estado que dejó la primera.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y base de datos, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71; CU-72; D-544, D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto de usuarios está reemplazado por un simulador.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;, permiso `ventas.registrar_venta`).</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Iniciar la baja de Cajero en una conexión, sin terminar su transacción; en otra, darlo de baja; terminar la primera.</td></tr><tr><td>2</td><td>Con Cajero activo otra vez: iniciar su baja en una conexión, sin terminar; en otra, modificarlo con el nombre &quot;Cajero principal&quot;; terminar la primera.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la segunda baja espera a que termine la primera y después informa El rol ya está dado de baja.; se pidió revocar el rol una sola vez. Paso 2: la modificación espera y después informa No se puede modificar: el rol está dado de baja.; Cajero queda dado de baja y con el nombre Cajero.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1067 — Un rol que no es el de gerente se borra por código

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1067)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Un rol que no es el de gerente se borra por código</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el borrado por código de un rol común se haga, con sus permisos asignados.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-545 (agregado por la mutación 1); D-806, D-817, D-888, D-1284</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Borrar el rol Cajero por código.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cajero ya no existe. Los permisos no cambian y los roles Gerente y Empleado tampoco.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 5. Integridad en la base

#### CP-1059 — El nombre del rol es único en la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1059)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El nombre del rol es único en la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace dos roles activos con el mismo nombre aunque se guarden sin validar, y que admita el de un rol dado de baja.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">Modelo relacional; D-542</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar otro rol activo con el nombre &quot;CAJERO&quot;.</td></tr><tr><td>2</td><td>Guardar sin validar un rol dado de baja con el nombre &quot;Cajero&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la base lo rechaza. Paso 2: la base lo acepta.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1060 — El nombre del permiso es único en la base

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1060)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El nombre del permiso es único en la base</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base rechace dos permisos con el mismo nombre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo y base de datos), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-80; D-537</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Guardar sin validar otro permiso con el nombre `ventas.ver_ventas`.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">La base lo rechaza.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 6. El admin

#### CP-1061 — Lo que no se hace desde el admin de roles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1061)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Lo que no se hace desde el admin de roles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que desde el admin no se agreguen ni se borren roles, y que los permisos solo se consulten.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de roles), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-548, D-806, D-817, D-888, D-1284</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un superusuario.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Intentar agregar un rol y borrar Cajero y Gerente (también con la acción &quot;Eliminar&quot;).</td></tr><tr><td>2</td><td>Intentar agregar, modificar o borrar el permiso `ventas.ver_ventas`.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El admin no lo permite: no hay botones para hacerlo y un pedido directo se rechaza. Los roles y los permisos se muestran. No cambia nada.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1062 — Modificar un rol desde el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1062)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar un rol desde el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación desde el admin use la operación del modelo y no cambie los permisos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de roles), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-543, D-548</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un superusuario.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Cajero con el nombre &quot;Cajero principal&quot; y la descripción &quot;Registra, cobra y anula ventas.&quot;, enviando también el permiso `ventas.anular_venta`.</td></tr><tr><td>2</td><td>Modificar Cajero con el nombre &quot;Empleado&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Cajero queda con el nombre y la descripción nuevos y con sus dos permisos de antes. Paso 2: el admin muestra Ya existe un rol con ese nombre. y el rol no cambia.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1063 — El rol de gerente y los dados de baja solo se consultan

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1063)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El rol de gerente y los dados de baja solo se consultan</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que en el admin el rol de gerente y un rol dado de baja no se puedan modificar.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de roles), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-545, D-548</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un superusuario.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Abrir Gerente y Repositor en el admin.</td></tr><tr><td>2</td><td>Enviar una modificación de Gerente y otra de Repositor.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se muestran solo para consultar. Paso 2: se rechazan; los dos roles no cambian.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1064 — Dar de baja desde el admin

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1064)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Dar de baja desde el admin</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la acción del admin use la operación del modelo e informe el resultado de cada rol, también por qué no da de baja el rol de gerente ni el rol Empleado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de roles), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-545, D-546, D-548, D-573</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto de usuarios está reemplazado por un simulador. Hay una sesión del admin de un superusuario.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Seleccionar Cajero y Gerente y aplicar la acción &quot;Dar de baja los seleccionados&quot;.</td></tr><tr><td>2</td><td>En otra situación inicial, seleccionar Cajero y Empleado y aplicar la acción &quot;Dar de baja los seleccionados&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Se informa Cajero: dado de baja. y Gerente: El rol de gerente no se puede dar de baja. Cajero queda dado de baja y se pidió revocarlo; Gerente sigue activo. Paso 2: se informa Cajero: dado de baja. y Empleado: El rol de empleado no se puede dar de baja. Cajero queda dado de baja; Empleado sigue activo.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
#### CP-1065 — Búsqueda y filtro en el admin de roles

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1065)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Búsqueda y filtro en el admin de roles</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que en el admin los roles se busquen por nombre y se filtren por la baja, y que ese sea el único filtro.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de roles), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-548</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Hay una sesión del admin de un superusuario.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado. Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`. Existe el rol dado de baja &quot;Repositor&quot;.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Buscar &quot;caj&quot; y después &quot;GERENTE&quot;.</td></tr><tr><td>2</td><td>Filtrar por dados de baja y después por activos.</td></tr><tr><td>3</td><td>Consultar los filtros de la lista.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: primero solo Cajero; después solo Gerente. Paso 2: primero solo Repositor; después Cajero, Empleado y Gerente. Paso 3: el único filtro es el de la baja.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1068 — La modificación desde el admin no reactiva un rol dado de baja

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1068)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La modificación desde el admin no reactiva un rol dado de baja</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que, si otro usuario da de baja el rol mientras se lo modifica desde el admin, la modificación no lo reactive.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (admin y modelo de roles, dos conexiones), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-544, D-548 (agregado por la mutación 1)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">El punto de contacto de usuarios está reemplazado por un simulador. Hay una sesión del admin de un superusuario.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existe el rol activo &quot;Cajero&quot; (descripción &quot;Registra y cobra ventas.&quot;, permiso `ventas.registrar_venta`).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Enviar desde el admin la modificación de Cajero con la descripción &quot;Cobra ventas.&quot;; justo antes de que se guarde, otro usuario, con su propia conexión, da de baja Cajero.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Cajero queda dado de baja y con la descripción de antes: la modificación se rechaza (como CP-1019 en clientes).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 7. El rol de empleado (D-573)

#### CP-1124 — El rol de empleado se modifica

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1124)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El rol de empleado se modifica</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que al rol Empleado se le puedan cambiar el nombre y la descripción, y que siga siendo el Empleado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-71; D-573, D-622, D-806</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Empleado con el nombre &quot;Vendedor&quot; y la descripción &quot;Atiende el mostrador.&quot;.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">El rol con el id 2 queda con el nombre Vendedor y la descripción nueva, activo, con sus 35 permisos, y sigue siendo el Empleado (`es_empleado` verdadero).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 8. La modificación de los permisos (D-622)

#### CP-1204 — Modificar los permisos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1204)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar los permisos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la modificación deje el rol exactamente con los permisos recibidos.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los permisos y los roles iniciales y el rol activo &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Cajero con su mismo nombre y descripción y solo el permiso `inventario.ver_inventario`.</td></tr><tr><td>2</td><td>Modificarlo con `ventas.ver_ventas`, `ventas.anular_venta` e `inventario.ver_inventario`.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: Cajero tiene solo `inventario.ver_inventario`; la operación devuelve el rol. Paso 2: tiene exactamente esos tres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1205 — Modificar sin permisos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1205)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Modificar sin permisos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el rol deba quedar con al menos un permiso, informado junto con los demás errores, y que con un error no cambie nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21; D-547, D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los permisos y los roles iniciales y el rol activo &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Modificar Cajero sin permisos.</td></tr><tr><td>2</td><td>Modificarlo sin nombre y sin permisos.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: &quot;El rol debe tener al menos un permiso.&quot; en `permisos`. Paso 2: además, &quot;El nombre es obligatorio.&quot; en el nombre. En los dos, Cajero no cambia: el mismo nombre, la misma descripción y sus dos permisos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-1206 — El cambio de permisos se aplica en el momento

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1206)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El cambio de permisos se aplica en el momento</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que un cambio de permisos se aplique enseguida a los usuarios que tienen el rol.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (modelo y servicio de usuarios), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-21 condición de verificación; D-574, D-622</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los permisos y los roles iniciales y el rol activo &quot;Cajero&quot; (&quot;Registra y cobra ventas.&quot;), con los permisos `ventas.ver_ventas` y `ventas.registrar_venta`. Existe un usuario activo con el rol Cajero.</td></tr>
<tr><th rowspan="4" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preguntar si el usuario puede registrar ventas y ver el inventario.</td></tr><tr><td>2</td><td>Modificar Cajero con solo `ventas.ver_ventas` e `inventario.ver_inventario`.</td></tr><tr><td>3</td><td>Volver a preguntar.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: registrar ventas, sí; ver el inventario, no. Paso 3: registrar ventas, no; ver el inventario, sí.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>
### 9. El permiso de reactivar clientes (D-752)

#### CP-1361 — La migración del permiso de reactivar clientes

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1361)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La migración del permiso de reactivar clientes</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración cree el permiso y se lo dé a los roles que pueden dar de baja clientes, y que al deshacerla se borre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-127; RF-20; D-752</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base de prueba está en la migración de roles anterior al cambio (`0003_permiso_de_cargar_lotes`).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles Gerente y Empleado (con el permiso `clientes.baja_cliente`), el rol &quot;Cajero&quot; con `clientes.baja_cliente` y el rol &quot;Repositor&quot; sin él.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la migración `0004_permiso_de_reactivar_clientes`.</td></tr><tr><td>2</td><td>Deshacer la migración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existe `clientes.reactivar_cliente` con la descripción Permite reactivar un cliente dado de baja., y lo tienen Gerente, Empleado y Cajero, no Repositor. Paso 2: no existe `clientes.reactivar_cliente`; los roles conservan sus otros permisos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 11. El permiso de ver los proveedores (D-806)

#### CP-1456 — La migración del permiso de ver los proveedores

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1456)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La migración del permiso de ver los proveedores</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración cree el permiso y se lo dé solo a los roles Gerente y Empleado, y que al deshacerla se borre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-31; RF-20; D-806 (en <a href="../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md">PRUEBAS_proveedores_pantallas.md</a>); D-870</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base de prueba está en la migración de roles anterior al cambio (`0004_permiso_de_reactivar_clientes`).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles Gerente, Empleado y &quot;Cajero&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la migración `0005_permiso_de_ver_proveedores`.</td></tr><tr><td>2</td><td>Deshacer la migración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existe `proveedores.ver_proveedores` con la descripción Permite ingresar a la lista de proveedores, ver los proveedores y su información, realizar búsquedas mediante texto, ver y descargar el catálogo de precios de un proveedor, ver sus pedidos y consultas pendientes, y acceder a la pestaña de consultas de disponibilidad y a la pestaña del gráfico de precios. (con la migración `0007`, D-870) y lo tienen Gerente y Empleado, no Cajero. Paso 2: no existe `proveedores.ver_proveedores`.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 12. Los permisos de las operaciones de proveedores (D-817)

#### CP-1484 — La migración de los permisos de las operaciones de proveedores

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1484)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La migración de los permisos de las operaciones de proveedores</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración cree los tres permisos y se los dé solo al rol Gerente, y que al deshacerla se borren.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-28 a CU-30; RF-20; D-817 (en <a href="../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md">PRUEBAS_proveedores_pantallas.md</a>)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base de prueba está en la migración de roles anterior al cambio (`0005_permiso_de_ver_proveedores`).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles Gerente, Empleado y &quot;Cajero&quot;.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la migración `0006_permisos_de_proveedores`.</td></tr><tr><td>2</td><td>Deshacer la migración.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existen `proveedores.alta_proveedor` (Permite registrar un proveedor en el sistema.), `proveedores.modificar_proveedor` (Permite modificar los datos de un proveedor.) y `proveedores.baja_proveedor` (Permite dar de baja un proveedor.), y cada uno lo tiene solo el Gerente. Paso 2: no existe ninguno de los tres.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 10. Los roles de ejemplo (D-759)

#### CP-1376 — poblar_roles carga tres roles de ejemplo

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1376)</th></tr>
<tr><th align="left">Título</th><td colspan="2">poblar_roles carga tres roles de ejemplo</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que poblar_roles cree los roles Cajero, Repositor y Encargado de descuentos con sus permisos, y que repetirlo no duplique nada.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (comando y modelo), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20, RF-21; D-759</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">Ninguna.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Base de prueba con los datos de la migración: los 41 permisos y los roles Gerente y Empleado.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Ejecutar poblar_roles.</td></tr><tr><td>2</td><td>Ejecutarlo de nuevo.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: además de Gerente y Empleado, existen los roles activos &quot;Cajero&quot;, con todos los permisos de ventas y de clientes; &quot;Repositor&quot;, con todos los de inventario menos modificar la fórmula; y &quot;Encargado de descuentos&quot;, con todos los de descuentos y el de ver el inventario; cada uno con su descripción. Ningún usuario tiene esos roles. Paso 2: siguen siendo 5 roles, con los mismos permisos.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 13. La descripción del permiso de ver los proveedores (D-870)

#### CP-1553 — La migración de la descripción del permiso de ver los proveedores

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1553)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La migración de la descripción del permiso de ver los proveedores</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración cambie la descripción y que deshacerla la deje como estaba.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-870</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base de prueba está en la migración de roles anterior al cambio (`0006_permisos_de_proveedores`).</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El permiso de ver los proveedores tiene la descripción anterior.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la migración `0007_descripcion_de_ver_proveedores`.</td></tr><tr><td>2</td><td>Deshacerla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: la descripción termina en &quot;y acceder a la pestaña de consultas de disponibilidad y a la pestaña del gráfico de precios.&quot;. Paso 2: vuelve a terminar en &quot;y acceder a la pestaña de consultas de disponibilidad.&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 14. El permiso de realizar consultas de disponibilidad (D-888)

#### CP-1621 — La migración del permiso de realizar consultas de disponibilidad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1621)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La migración del permiso de realizar consultas de disponibilidad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración cree el permiso, solo para el Gerente, y que deshacerla lo borre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">CU-32; RF-20; D-888 (en <a href="../../Proveedores/pruebas/PRUEBAS_proveedores_pantallas.md">PRUEBAS_proveedores_pantallas.md</a>)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base de prueba está en la migración de roles anterior (`0007_descripcion_de_ver_proveedores`), sin el permiso.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles Gerente, Empleado y Cajero.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la migración `0008_permiso_de_realizar_consultas`.</td></tr><tr><td>2</td><td>Deshacerla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existe `proveedores.realizar_consulta`, con su descripción, y lo tiene solo el Gerente. Paso 2: el permiso ya no existe.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 15. Los permisos de pedidos (D-1004)

#### CP-1868 — La migración de los permisos de pedidos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-1868)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La migración de los permisos de pedidos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la migración cree los tres permisos de pedidos, para el Gerente y el Empleado, y que deshacerla los borre.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Integración (base de datos)</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">RF-20; D-1004 (en el documento de pantallas de pedidos, respuesta del autor 548)</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La base de prueba está en la migración de roles anterior (`0008_permiso_de_realizar_consultas`), sin los permisos.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Existen los roles Gerente, Empleado y Cajero.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Aplicar la migración `0009_permisos_de_pedidos`.</td></tr><tr><td>2</td><td>Deshacerla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: existen `pedidos.ver_pedidos`, `pedidos.realizar_pedido` y `pedidos.confirmar_pedido`, con sus descripciones; los tienen el Gerente y el Empleado, y Cajero no. Paso 2: los tres permisos ya no existen.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-1032 | Los permisos del sistema | 1 |
| CP-1033 | Los roles iniciales | 1 |
| CP-1035 | Los roles nuevos no toman los id de los iniciales | 1 |
| CP-1036 | Reconocer el rol de gerente y el de empleado | 1 |
| CP-1037 | Alta con datos válidos | 2 |
| CP-1038 | Se quitan los espacios de los extremos | 2 |
| CP-1039 | Datos obligatorios | 2 |
| CP-1040 | Largo del nombre y de la descripción | 2 |
| CP-1041 | El nombre admite cualquier carácter | 2 |
| CP-1042 | El rol debe tener al menos un permiso | 2 |
| CP-1043 | Varios errores a la vez | 2 |
| CP-1044 | Nombre repetido | 2 |
| CP-1045 | Dos altas simultáneas con el mismo nombre | 2 |
| CP-1046 | Modificar con datos válidos | 3 |
| CP-1047 | Modificar con datos inválidos | 3 |
| CP-1048 | Modificar al nombre de otro rol | 3 |
| CP-1049 | No se modifica el rol de gerente | 3 |
| CP-1050 | No se modifica un rol dado de baja | 3 |
| CP-1051 | Dar de baja un rol | 4 |
| CP-1052 | La baja se deshace si falla la revocación | 4 |
| CP-1053 | No se dan de baja el rol de gerente ni el de empleado | 4 |
| CP-1054 | Dar de baja un rol ya dado de baja | 4 |
| CP-1055 | No se eliminan el rol de gerente ni el de empleado | 4 |
| CP-1056 | Operaciones simultáneas sobre el mismo rol | 4 |
| CP-1059 | El nombre del rol es único en la base | 5 |
| CP-1060 | El nombre del permiso es único en la base | 5 |
| CP-1061 | Lo que no se hace desde el admin de roles | 6 |
| CP-1062 | Modificar un rol desde el admin | 6 |
| CP-1063 | El rol de gerente y los dados de baja solo se consultan | 6 |
| CP-1064 | Dar de baja desde el admin | 6 |
| CP-1065 | Búsqueda y filtro en el admin de roles | 6 |
| CP-1066 | Dos modificaciones simultáneas al mismo nombre | 3 |
| CP-1067 | Un rol que no es el de gerente se borra por código | 4 |
| CP-1068 | La modificación desde el admin no reactiva un rol dado de baja | 6 |
| CP-1124 | El rol de empleado se modifica | 7 |
| CP-1204 | Modificar los permisos | 8 |
| CP-1205 | Modificar sin permisos | 8 |
| CP-1206 | El cambio de permisos se aplica en el momento | 8 |
| CP-1361 | La migración del permiso de reactivar clientes | 9 |
| CP-1376 | poblar_roles carga tres roles de ejemplo | 10 |
| CP-1456 | La migración del permiso de ver los proveedores | 11 |
| CP-1484 | La migración de los permisos de las operaciones de proveedores | 12 |
| CP-1553 | La migración de la descripción del permiso de ver los proveedores | 13 |
| CP-1621 | La migración del permiso de realizar consultas de disponibilidad | 14 |
| CP-1868 | La migración de los permisos de pedidos | 15 |

### 4.2 Sección → casos

| Sección | CP |
|---|---|
| 1. Permisos y roles iniciales | CP-1032, CP-1033, CP-1035, CP-1036 |
| 2. Alta de rol | CP-1037, CP-1038, CP-1039, CP-1040, CP-1041, CP-1042, CP-1043, CP-1044, CP-1045 |
| 3. Modificación de rol | CP-1046, CP-1047, CP-1048, CP-1049, CP-1050, CP-1066 |
| 4. Baja y eliminación de rol | CP-1051, CP-1052, CP-1053, CP-1054, CP-1055, CP-1056, CP-1067 |
| 5. Integridad en la base | CP-1059, CP-1060 |
| 6. El admin | CP-1061, CP-1062, CP-1063, CP-1064, CP-1065, CP-1068 |
| 7. El rol de empleado (D-573) | CP-1124 |
| 8. La modificación de los permisos (D-622) | CP-1204, CP-1205, CP-1206 |
| 9. El permiso de reactivar clientes (D-752) | CP-1361 |
| 10. Los roles de ejemplo (D-759) | CP-1376 |
| 11. El permiso de ver los proveedores (D-806) | CP-1456 |
| 12. Los permisos de las operaciones de proveedores (D-817) | CP-1484 |
| 13. La descripción del permiso de ver los proveedores (D-870) | CP-1553 |
| 14. El permiso de realizar consultas de disponibilidad (D-888) | CP-1621 |
| 15. Los permisos de pedidos (D-1004) | CP-1868 |

### 4.3 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| CU-28 | CP-1484 |
| CU-30 | CP-1484 |
| CU-31 | CP-1456 |
| CU-32 | CP-1621 |
| CU-70 | CP-1037, CP-1038, CP-1039, CP-1042, CP-1043, CP-1044, CP-1045 |
| CU-71 | CP-1046, CP-1047, CP-1048, CP-1049, CP-1050, CP-1056, CP-1066, CP-1124 |
| CU-72 | CP-1051, CP-1052, CP-1053, CP-1054, CP-1056 |
| CU-127 | CP-1361 |
| CO-74 | CP-1037 |
| CO-76 | CP-1037 |
| CO-77 | CP-1046 |
| CO-78 | CP-1046 |
| CO-79 | CP-1051 |
| CO-80 | CP-1051 |
| RF-20 | CP-1032, CP-1033, CP-1332, CP-1361, CP-1376, CP-1456, CP-1484, CP-1553, CP-1621 |
| RF-21 | CP-1032, CP-1033, CP-1042, CP-1049, CP-1053, CP-1055, CP-1204, CP-1205, CP-1206, CP-1332, CP-1376 |
| MR | CP-1032, CP-1039, CP-1040, CP-1044, CP-1059 |
| DSD | CP-1037, CP-1046, CP-1051 |
| D-80 | CP-1060 |
| D-537 | CP-1032, CP-1040, CP-1060 |
| D-538 | CP-1032 |
| D-539 | CP-1033, CP-1035 |
| D-540 | CP-1036 |
| D-541 | CP-1038, CP-1039, CP-1040, CP-1041, CP-1047 |
| D-542 | CP-1044, CP-1045, CP-1048, CP-1059, CP-1066 |
| D-543 | CP-1037, CP-1042, CP-1043, CP-1046, CP-1051, CP-1062 |
| D-544 | CP-1050, CP-1054, CP-1056, CP-1066, CP-1068 |
| D-545 | CP-1049, CP-1053, CP-1055, CP-1063, CP-1064, CP-1067 |
| D-546 | CP-1051, CP-1052, CP-1064 |
| D-547 | CP-1039, CP-1040, CP-1042, CP-1044, CP-1047, CP-1048, CP-1049, CP-1050, CP-1053, CP-1054, CP-1055, CP-1205 |
| D-548 | CP-1061, CP-1062, CP-1063, CP-1064, CP-1065, CP-1068 |
| D-573 | CP-1036, CP-1053, CP-1055, CP-1064, CP-1124 |
| D-574 | CP-1206 |
| D-622 | CP-1046, CP-1047, CP-1048, CP-1049, CP-1050, CP-1056, CP-1066, CP-1124, CP-1204, CP-1205, CP-1206 |
| D-733 | CP-1332 |
| D-752 | CP-1032, CP-1033, CP-1036, CP-1053, CP-1361 |
| D-759 | CP-1376 |
| D-806 | CP-1032, CP-1033, CP-1055, CP-1061, CP-1067, CP-1124, CP-1456 |
| D-817 | CP-1032, CP-1033, CP-1061, CP-1067, CP-1484 |
| D-870 | CP-1032, CP-1456, CP-1553 |
| D-888 | CP-1032, CP-1033, CP-1061, CP-1067, CP-1621 |
| D-1004 (en el documento de pantallas de pedidos) | CP-1032, CP-1033, CP-1055, CP-1061, CP-1067, CP-1124, CP-1868 |
| D-1284 (en el documento de precio en masa de inventario) | CP-1032, CP-1033, CP-1061, CP-1067 |
| D-927 | CP-1657, CP-1658, CP-1659 (en PRUEBAS_roles_pantallas.md) |

Decisiones generales, que no prueba un caso en particular y por eso no están en la tabla: el plan del módulo, D-536; cómo se prueba, D-549.

---

## 5. Cambios a realizar en la documentación del TF

| Documento | Cambio | Decisión |
|---|---|---|
| Modelo relacional, Rol y Permiso; CU-70 (paso 3) | La descripción del rol y la del permiso pasan de 200 a 500 caracteres. | D-537 |
| Modelo relacional, Permiso | `nombre` es único: el sistema identifica cada permiso por su nombre al controlarlo (D-80). | D-537 |
| Modelo relacional, todas las tablas | Los id pasan a ser de tipo bigint, como los que genera el sistema. Los nombres (`id_rol`, `id_producto`…) se mantienen. | D-06 |
| RF-20 (descripción y condición de verificación) | La lista de lo que puede hacer el empleado es más corta que la de los casos de uso donde es actor: el Empleado tiene todos los permisos menos el de modificar la fórmula de cálculo (CU-24). | D-539 |
| RF-21 (descripción y condición de verificación) | Sin cambios: D-622 deja la modificación de un rol como dice RF-21 (los permisos se agregan o se revocan y se aplican de inmediato). Antes, D-543 pedía cambiar RF-21. | D-543, D-622 |
| CU-72 (excepción 2a), CO-79, CO-80, RF-21 | El rol Empleado, como el de gerente, no se puede dar de baja ni eliminar (sí modificar). | D-573 |
| CU-71 (pasos 2, 3 y 5; postcondición) y CO-78 | La modificación de un rol también cambia sus permisos (al menos uno), como dice RF-21: &quot;confirmarModificarRol(nombre_rol, descripcion)&quot; recibe también los permisos. | D-622 |
| Modelo relacional, Rol | `nombre_rol` único → único entre los roles activos, sin distinguir mayúsculas. | D-542 |
| Modelo relacional, Rol | Agregar el valor por defecto de `baja`: false. | D-706 |

---

## 6. Análisis de caja blanca (D-927)

Hecho el 17/11/2026, con la cobertura de cada prueba de toda la suite (`--cov-branch --cov-context=test`): 432 de 444 sentencias y todas las decisiones de roles. En cada operación, las decisiones van de la vista al modelo; los caminos independientes son el camino exitoso más uno por cada decisión con el otro resultado (V(G) = decisiones + 1). La columna &quot;Lo recorre&quot; nombra los casos que fuerzan cada resultado y verifican lo que produce; los casos nuevos van en negrita. Los casos de pantallas están en [PRUEBAS_roles_pantallas.md](PRUEBAS_roles_pantallas.md).

**Verificación con mutantes.** Cada decisión que es un `if`, un `except` o una parte de una condición del código de roles se mutó y se corrieron solo los casos citados para ella: de los 45 mutantes, 44 se detectan (el de los datos inválidos de la modificación, después de citar CP-1205) y 1 es equivalente. Los 4 mutantes de los caminos nuevos los detectan los casos nuevos ([Pruebas_Mutacion_Roles_10.md](Pruebas_Mutacion_Roles_10.md)).

### 6.1 El alta de un rol

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Es el gerente? (la ventana, Aceptar, Cancelar y Aceptar de la confirmación) | CP-1203 |
| 2 | Aceptar: ¿los datos son válidos? | CP-1194, CP-1195, CP-1198 |
| 3 | Modelo: ¿los datos no cumplen las reglas (obligatorios, largos)? | CP-1039, CP-1040, CP-1043 |
| 4 | ¿El nombre lo tiene otro rol activo? | CP-1044, CP-1197 |
| 5 | ¿La baja cuenta aunque el formulario no la edite? | CP-1044, CP-1048, CP-1062, CP-1068, CP-1197 |
| 6 | ¿No tiene permisos? | CP-1042, CP-1043 |
| 7 | ¿Hay errores? | CP-1037, CP-1039, CP-1042 |
| 8 | ¿La base rechaza el nombre? (dos altas a la vez) | CP-1045 |
| 9 | Aceptar de la confirmación: ¿los datos siguen siendo válidos? | CP-1200, CP-1201 |
| 10 | ¿El alta rechaza los datos después de que el formulario los aceptó? | **CP-1657** |
| 11 | ¿Falla de forma inesperada? | CP-1202 |

11 decisiones: **12 caminos.** Sin recorrer antes del análisis: el 10. La línea de `Rol.crear` que vuelve a validar después de que la base rechaza el nombre y vuelve a lanzar el error no se puede recorrer: la validación ya informa el nombre repetido. Queda como protección (respuestas 216 y 288).

### 6.2 La modificación de un rol

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Es el gerente? | CP-1215 |
| 2 | ¿El rol no existe? | CP-1214 |
| 3 | ¿Es el rol de gerente? (vista) | CP-1214 |
| 4 | ¿Está dado de baja? (vista) | CP-1212, CP-1214 |
| 5 | Aceptar: ¿los datos son válidos? | CP-1208, CP-1209 |
| 6 | Aceptar de la confirmación: ¿los datos siguen siendo válidos? | CP-1211, CP-1212 |
| 7 | Modelo: ¿es el rol de gerente? | CP-1049 |
| 8 | Modelo: ¿está dado de baja? | CP-1050, CP-1056, CP-1068 |
| 9 | ¿Los datos no cumplen las reglas? | CP-1047, CP-1048, CP-1205 |
| 10 | ¿No tiene permisos? | CP-1205 |
| 11 | ¿Hay errores? | CP-1046, CP-1047, CP-1205 |
| 12 | ¿La base rechaza el nombre? (dos modificaciones a la vez) | CP-1066 |
| 13 | Rechazada, ¿se vuelve a leer el rol? | — (mutante equivalente) |
| 14 | ¿La modificación rechaza los datos después de que el formulario los aceptó? | **CP-1658** |
| 15 | ¿Porque el rol ya no se puede modificar, o por los datos? | **CP-1658** |
| 16 | ¿Falla de forma inesperada? | CP-1213 |

16 decisiones: **17 caminos.** Sin recorrer antes del análisis: el 14 y el 15. En el 13, el mutante (el rol no se vuelve a leer en memoria) no cambia nada de lo documentado: la vista y el admin vuelven a leer el rol de la base; es equivalente (respuesta 288). La línea de `Rol.modificar` que vuelve a validar después de que la base rechaza el nombre queda como protección, como en el alta.

### 6.3 La baja de un rol

| # | Decisión | Lo recorre |
|---|---|---|
| 1 | ¿Es el gerente? | CP-1224 |
| 2 | ¿El rol no existe? | CP-1223 |
| 3 | ¿Es el rol de gerente? (vista) | CP-1223 |
| 4 | ¿Es el rol Empleado? (vista) | CP-1223 |
| 5 | ¿Está dado de baja? (vista) | CP-1221, CP-1223 |
| 6 | La confirmación: ¿el usuario queda sin roles? | CP-1218 |
| 7 | ¿Ningún usuario tiene el rol? | CP-1218 |
| 8 | Modelo: ¿es el rol de gerente? | CP-1053, CP-1064 |
| 9 | Modelo: ¿es el rol Empleado? | CP-1053, CP-1064 |
| 10 | Modelo: ¿ya está dado de baja? | CP-1054, CP-1056 |
| 11 | ¿Falla la revocación o la base? (la baja se deshace) | CP-1052, CP-1054 |
| 12 | ¿La baja se rechaza después del control de la vista? | **CP-1659** |
| 13 | ¿Falla de forma inesperada? | CP-1222 |

13 decisiones: **14 caminos.** Sin recorrer antes del análisis: el 12.

### 6.4 Lo que queda afuera

Las consultas (la pantalla, los permisos y los usuarios de un rol) no se analizan: no cambian nada y todas sus decisiones están recorridas (respuesta 286).
