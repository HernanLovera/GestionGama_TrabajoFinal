# IMPL-146: El modelo del módulo de proveedores (paso 1)

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Módulo** | Gestión de proveedores (modelo); pedidos (un punto de contacto) |
| **Tipo de cambio** | Pruebas nuevas, fases rojas (en el proyecto y en una copia), implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (14/11/2026): el plan del módulo y su reestructuración (D-766, D-795), las decisiones D-767 a D-797, las pruebas y su corrección en la fase roja, la implementación y el cierre de la mutación |
| **Decisiones** | D-766 a D-797 (en [PRUEBAS_proveedores_modelos.md](../pruebas/PRUEBAS_proveedores_modelos.md)) |
| **Pruebas** | CP-1386 a CP-1438 |
| **Documentación** | CU-27 a CU-30, CU-32 a CU-36; CO-32 a CO-42, CO-128 a CO-130 y los DSD de CO-32 a CO-36; RF-07 a RF-10; RNF-14; modelo relacional (`Proveedor`, `Consulta`, `RespuestaProveedor`, `ItemConsulta`, `CatalogoPrecios`, `ItemCatalogoPrecios`, `ArchivoExcel`) |
| **Registros** | [Fase roja 1](../pruebas/Pruebas_FRoja_Proveedores_1.md), [fase roja 2](../pruebas/Pruebas_FRoja_Proveedores_2.md), [fase verde 1](../pruebas/Pruebas_FVerde_Proveedores_1.md), [mutación 1](../pruebas/Pruebas_Mutacion_Proveedores_1.md), [fase verde 2](../pruebas/Pruebas_FVerde_Proveedores_2.md) |

---

## 1. Qué se resolvió

**El plan del módulo** (D-766, reestructurado por D-795): 13 pasos, con el modelo completo en el primero, como el paso 1 de ventas (IMPL-080) y el modelo del usuario (IMPL-110).

**Todo el modelo del módulo, desde la documentación:**

- **`Proveedor`**, con las reglas de sus datos (nombre obligatorio de hasta 50; correo con el formato de clientes, de hasta 80, único sin distinguir mayúsculas también con los dados de baja; teléfono y dirección opcionales) y sus operaciones: `crear`, `modificar` (sin el correo), `consultas_pendientes` y `dar_baja`, que es lógica y se rechaza con pedidos o consultas pendientes, que se listan. La modificación y la baja se hacen con el proveedor bloqueado y releído, como en clientes.
- **`Consulta`**, manual (con usuario y mensaje) o automática (sin usuario ni mensaje), con el código CON- y ocho dígitos, el vencimiento a las 48 horas exactas y los estados &quot;Pendiente&quot; y &quot;Finalizada&quot;.
- **`RespuestaProveedor`**, una por proveedor consultado, con la huella del código del enlace, si el correo salió, la fecha de la respuesta y el precio total (vacío sin oferta), con los estados &quot;Pendiente&quot; y &quot;Respondida&quot;.
- **`ItemConsulta`**, de cada respuesta, con la cantidad (mayor que 0) y los precios según la disponibilidad.
- **`CatalogoPrecios`** (uno por proveedor), **`ItemCatalogoPrecios`** (código único en cada catálogo, precio obligatorio) y **`ArchivoExcel`** (un solo archivo más reciente por proveedor).
- Cada regla de las tablas se controla en la validación del modelo y en la base. Nada referenciado se borra.

**El punto de contacto con pedidos** `pedidos_pendientes_del_proveedor(proveedor)`: devuelve la lista vacía hasta que exista el módulo de pedidos (D-775).

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/proveedores/models.py` | Las siete clases, con sus reglas, restricciones y operaciones. Constante `PLAZO_DE_LA_CONSULTA` (48 horas), aprobada. |
| `apps/proveedores/migrations/0001_initial.py` | Nueva: las siete tablas y sus restricciones. Aplicada en la base de desarrollo con permiso del autor (14/11/2026), después del respaldo `respaldos/gamagestion_antes_proveedores_20261114.dump`. |
| `apps/pedidos/servicios.py` | `pedidos_pendientes_del_proveedor`, provisorio; el comentario del módulo lo menciona. |
| `apps/proveedores/tests.py` | Borrado: el archivo vacío de `startapp`. Las pruebas van en la carpeta `tests/`, como en los demás módulos. |
| `apps/proveedores/tests/` (nuevo) | `__init__.py`, `conftest.py`, `test_models.py` (CP-1386 a CP-1410) y `test_tablas.py` (CP-1411 a CP-1438). |
| Documentos | `docs/Proveedores/pruebas/` (el documento de pruebas y los cinco registros) y este IMPL. Los cambios al TF y al modelo relacional, en la sección 5 del documento de pruebas y en `Cambios_pendiente_documentacion2.md` (secciones 1.1 y 1.7). |

## 3. Problemas y errores

- **Un paso 1 solo con el proveedor.** El primer plan dejaba las tablas de las consultas para un paso posterior: las pruebas de la baja con consultas pendientes no podían cargarse, porque importaban clases que no existían, y arrastraban a todas las demás. El autor pidió definir todo el modelo en el paso 1, como en ventas y usuarios (D-795).
- **Las ayudas de las pruebas recibían un dato dos veces.** En la fase roja 2, nueve casos fallaban por la prueba (`got multiple values for argument`), no por el sistema: el mismo error de la fase roja 2 de ventas. Se corrigió marcando como posicionales los primeros datos de las cinco ayudas de `conftest.py`, con aprobación del autor.
- **La restricción de los precios del item dejaba pasar datos vacíos.** En la base, una comparación con un dato vacío no es ni verdadera ni falsa, y una restricción así la acepta: un item sin responder con precio pasaba. Se pide cada dato no vacío antes de compararlo (se vio en la copia, antes de presentar el código).
- **El campo del archivo no controla el largo de la ruta.** El `FileField` de Django no valida su largo máximo; lo controla `ArchivoExcel.clean()` (se vio en la copia, antes de presentar el código).
- **La mutación encontró que CP-1438 no detectaba borrados permitidos** (M75, M76, M79, M80, M82): con todos los datos armados juntos, otra relación siempre impedía el borrado. Se rehízo en ocho casos (D-797).
- **Los mensajes de error de la base en la PC.** PostgreSQL responde con la configuración regional de Windows y psycopg2 no puede leer el mensaje (`UnicodeDecodeError`) cuando falla la conexión. Pasó al generar migraciones en las copias con una base de nombre propio que no existía: se generaron con la configuración del proyecto (que solo lee la tabla de migraciones).

## 4. Verificación

| Comprobación | Resultado |
|---|---|
| Fase roja 1 (en el proyecto) | 0 ejecutados: `ImportError`, sin las clases. |
| Fase roja 2 (en una copia, con el esqueleto) | 123 fallan por lo que falta; 39 pasan (guardan datos, aceptan valores válidos o los rechaza ya el tipo de la columna). |
| Fase verde 1: `pytest apps/proveedores` (en el proyecto) | **162 pasan.** |
| Fase verde 1: suite completa (en una copia, en dos partes) | **2970 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| Mutación 1 | 76 de 82 en la primera ejecución; **87 de 88** después del cierre (M52 equivalente). Los 53 casos con al menos un mutante propio. |
| Fase verde 2: `pytest apps/proveedores` (en el proyecto) | **169 pasan.** |
| `check`, `makemigrations --check` y pre-commit (black, ruff, bandit) | Sin problemas. |

## 5. Pendiente

- **Aplicar la migración en el servidor** al desplegar (`migrate` en la guía de actualización). En la base de desarrollo ya está aplicada.
- Paso 2 del plan: la lista de proveedores con la búsqueda por nombre (CU-31, RF-09).
