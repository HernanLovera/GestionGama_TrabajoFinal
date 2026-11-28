# Pruebas — Despliegue

| | |
|---|---|
| **Alcance** | Que el sistema desplegado en el servidor quede completo y funcionando después de cada despliegue: en la PC, la revisión de seguridad de Django con la configuración del servidor; en el servidor, los servicios, las migraciones, la configuración real, HTTPS, los estáticos, Celery, el certificado y el correo (D-1299). |
| **Código de pruebas** | `apps/comun/tests/test_produccion.py` (CP-2275) y `deploy/verificar_despliegue.sh` (CP-2276 a CP-2283, en el servidor) |
| **Documento relacionado** | [PRUEBAS_general.md](PRUEBAS_general.md), sección 4 (la configuración del servidor, CP-1377 a CP-1385) |
| **Plantilla de los casos** | `docs/Estructuracaso de prueba.docx` |

Los casos y las decisiones continúan la numeración global. "Estado" se completa después de ejecutar la prueba.

---

## 1. Estrategia

- **En la PC.** Una prueba automática carga `config/settings/production.py` como las demás pruebas de la configuración del servidor (CP-1377 a CP-1385) y corre la revisión de seguridad de Django (`check --deploy`).
- **En el servidor.** Lo que solo existe allí no se puede probar en la PC: los servicios, la base, el certificado y el correo. Lo verifica un script de solo lectura, `deploy/verificar_despliegue.sh`, que se corre a mano después de cada despliegue. Cada ejecución se registra en un `Pruebas_Despliegue_N.md`, con lo que mostró el script.
- **La primera ejecución** es la del despliegue de IMPL-216 a IMPL-220 y de la migración `roles/0010` (respuesta 1250).

---

## 2. Decisiones del autor

| D | Decisión |
|---|---|
| D-1299 | **Las pruebas de despliegue** (pedido del autor y respuestas 1248 a 1251, 24/11/2026). Dos partes, en un solo paso. **En la PC** (CP-2275), la revisión de seguridad de Django (`check --deploy`) con la configuración del servidor no da ninguna advertencia. Para esa revisión se usa una clave secreta larga y aleatoria, como la del servidor: la de la PC es la de desarrollo, y la real se revisa en el servidor. El único aviso silenciado sigue siendo W021 (la lista &quot;preload&quot; de los navegadores no admite un subdominio de cloudapp.azure.com). **En el servidor** (CP-2276 a CP-2283), después de cada despliegue, el autor corre `bash deploy/verificar_despliegue.sh <correo>` desde `/srv/gestiongama/app`. El script solo consulta: no aplica migraciones, no reinicia servicios, no instala nada, no escribe en la base ni borra archivos. Corre sus comandos uno por uno, para no sumar memoria. Toma el dominio de la configuración del servidor. Muestra OK o FALLA por cada verificación, la memoria y el disco libres como información, y al final la cantidad de fallas. Lo único que hace fuera de consultar es mandar un correo de prueba a la dirección que se le pasa; su llegada la confirma el autor en la casilla. |

---

## 3. Casos de prueba

### 1. En la PC

#### CP-2275 — La revisión de seguridad de Django no avisa nada

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2275)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La revisión de seguridad de Django no avisa nada</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la configuración del servidor pase la revisión de seguridad de Django sin ninguna advertencia.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Unitaria (configuración), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1299; D-760 a D-763</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La configuración del servidor (production.py), cargada con el dominio de ejemplo, como en CP-1377 a CP-1385.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Una clave secreta larga y aleatoria, como la del servidor.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr la revisión de seguridad de Django (<code>check --deploy</code>), con las advertencias como fallas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">&quot;System check identified no issues (1 silenced).&quot;: ninguna advertencia, y un solo aviso silenciado (W021).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

### 2. En el servidor, después de cada despliegue

Precondición común: el despliegue terminó (código actualizado, dependencias, migraciones, estáticos y servicios reiniciados, según `Extras/Guia_de_despliegue.md`). Una sesión SSH con el usuario gama, en `/srv/gestiongama/app`. Todos los casos se ejecutan juntos, con `bash deploy/verificar_despliegue.sh <correo>`.

#### CP-2276 — Los servicios están activos

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2276)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los servicios están activos</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los seis servicios del sistema estén funcionando.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Despliegue (verificación en el servidor, script de solo lectura), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1299; D-764</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La común de la sección 2.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">gama-web, gama-celery, gama-beat, nginx, postgresql y redis-server.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preguntar el estado de cada servicio (<code>systemctl is-active</code>).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Los seis, &quot;active&quot;.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2277 — No faltan migraciones

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2277)</th></tr>
<tr><th align="left">Título</th><td colspan="2">No faltan migraciones</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la base del servidor tenga aplicadas todas las migraciones del código desplegado.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Despliegue (verificación en el servidor, script de solo lectura), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1299</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La común de la sección 2.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">Las migraciones del código desplegado; en la primera ejecución, entre ellas, <code>roles/0010_permiso_de_precio_en_masa</code>.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preguntar si faltan migraciones (<code>migrate --check</code>, que no aplica ninguna).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">No falta ninguna.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2278 — La configuración real pasa la revisión de seguridad

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2278)</th></tr>
<tr><th align="left">Título</th><td colspan="2">La configuración real pasa la revisión de seguridad</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que la configuración del servidor, con sus valores reales (entre ellos, la clave secreta), pase la revisión de seguridad de Django.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Despliegue (verificación en el servidor, script de solo lectura), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1299; CP-2275</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La común de la sección 2.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La configuración del servidor, con su archivo de valores (.env).</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Correr <code>check --deploy</code> con las advertencias como fallas.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Sin advertencias.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2279 — HTTPS

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2279)</th></tr>
<tr><th align="left">Título</th><td colspan="2">HTTPS</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el sistema responda por https y que un pedido por http lleve a https.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Despliegue (verificación en el servidor, script de solo lectura), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1299; D-761</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La común de la sección 2.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La página de ingreso (<code>/login/</code>) del dominio del sistema.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir la página de ingreso por https.</td></tr><tr><td>2</td><td>Pedirla por http.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: responde 200. Paso 2: responde 301 y lleva a la misma página por https.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2280 — Los estáticos se sirven

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2280)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Los estáticos se sirven</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que los archivos estáticos (las hojas de estilo) se sirvan después de juntarlos con collectstatic.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Despliegue (verificación en el servidor, script de solo lectura), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1299</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La común de la sección 2.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La primera hoja de estilos que nombra la página de ingreso.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Pedir esa hoja de estilos por https.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Responde 200, como hoja de estilos (text/css).</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2281 — Celery responde

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2281)</th></tr>
<tr><th align="left">Título</th><td colspan="2">Celery responde</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el trabajador de Celery, que ejecuta las tareas en segundo plano, esté conectado y responda.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Despliegue (verificación en el servidor, script de solo lectura), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1299</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La común de la sección 2.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">—</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Preguntarles a los trabajadores si responden (<code>celery inspect ping</code>, que no ejecuta ninguna tarea).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Al menos un trabajador responde.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2282 — El certificado no está por vencer

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2282)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El certificado no está por vencer</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el certificado de HTTPS venza en más de 15 días: certbot lo renueva solo, y esto avisa a tiempo si la renovación falló.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Despliegue (verificación en el servidor, script de solo lectura), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1299; D-761</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La común de la sección 2.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">El certificado que presenta el dominio del sistema.</td></tr>
<tr><th rowspan="2" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Leer la fecha de vencimiento del certificado (<code>openssl</code>).</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Vence en más de 15 días.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

#### CP-2283 — El correo sale

<table style="width:100%">
<tr><th colspan="3" align="left">Identificador del caso de prueba (CP-2283)</th></tr>
<tr><th align="left">Título</th><td colspan="2">El correo sale</td></tr>
<tr><th align="left">Descripción</th><td colspan="2">Verifica que el servidor pueda mandar correos con su configuración real.</td></tr>
<tr><th align="left">Tipo de prueba</th><td colspan="2">Despliegue (verificación en el servidor, script de solo lectura; el envío del correo de prueba lo confirma el autor), caja negra</td></tr>
<tr><th align="left">Referencias</th><td colspan="2">D-1299</td></tr>
<tr><th align="left">Precondición</th><td colspan="2">La común de la sección 2.</td></tr>
<tr><th align="left">Datos de prueba</th><td colspan="2">La dirección que el autor le pasa al script.</td></tr>
<tr><th rowspan="3" align="left">Pasos de la prueba</th><th>Paso</th><th>Acción</th></tr><tr><td>1</td><td>Mandar el correo de prueba de Django (<code>sendtestemail</code>) a esa dirección.</td></tr><tr><td>2</td><td>Mirar la casilla.</td></tr>
<tr><th align="left">Resultado esperado</th><td colspan="2">Paso 1: se envía sin error. Paso 2: el correo llegó.</td></tr>
<tr><th align="left">Estado de la prueba</th><td colspan="2">Aprobada</td></tr>
</table>

---

## 4. Trazabilidad

### 4.1 Casos en orden numérico

| CP | Título | Sección |
|---|---|---|
| CP-2275 | La revisión de seguridad de Django no avisa nada | 1 |
| CP-2276 | Los servicios están activos | 2 |
| CP-2277 | No faltan migraciones | 2 |
| CP-2278 | La configuración real pasa la revisión de seguridad | 2 |
| CP-2279 | HTTPS | 2 |
| CP-2280 | Los estáticos se sirven | 2 |
| CP-2281 | Celery responde | 2 |
| CP-2282 | El certificado no está por vencer | 2 |
| CP-2283 | El correo sale | 2 |

### 4.2 Elemento de la documentación → casos

| Elemento | CP |
|---|---|
| D-1299 | CP-2275 a CP-2283 |
| D-760 a D-763 (la configuración del servidor, en PRUEBAS_general.md) | CP-2275, CP-2278, CP-2279, CP-2282 |
| D-764 (Gunicorn) | CP-2276 |
