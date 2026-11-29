# GestionGama+

Sistema web para gestionar una ferretería: el inventario de productos (empaquetados y fraccionados, con sus lotes y vencimientos), las ventas en efectivo y con Mercado Pago, las reservas de los clientes, los descuentos por plazo y por vencimiento, los proveedores con sus catálogos de precios, los pedidos de mercadería, los informes de ventas y la auditoría de todo lo que se hace en el sistema. Lo usan el gerente y los empleados de Gama ferretería, cada uno con los permisos de su rol.

Es el Proyecto Final de Software de Ricardo Hernán Lovera, de la carrera Analista en Sistemas de Computación de la Facultad de Ciencias Exactas, Químicas y Naturales de la Universidad Nacional de Misiones.

> **Mercado Pago, con las credenciales de prueba:** el cobro crea la orden en Mercado Pago y muestra su QR, que se paga con la cuenta compradora de prueba (sin dinero real). Además, dos botones simulan el pago aprobado o rechazado, para agilizar la demostración. Sin el token de Mercado Pago, el QR es uno simulado y el cobro se hace solo con los botones.

---

## Tecnologías

- Python 3.12 o superior (desarrollado con 3.13 y desplegado con 3.12)
- Django 6.0.8
- PostgreSQL 16 o superior (desarrollado con 18 y desplegado con 16)
- Redis 7: intermediario de Celery y caché
- Celery 5.6.3, con Celery Beat para las tareas programadas
- HTMX 2.0.4 (`static/js/htmx.min.js`), con django-htmx 1.29.0
- WeasyPrint 70.0: los PDF de los informes y de los reportes de auditoría
- openpyxl 3.1.5: los catálogos de los proveedores en Excel
- Gunicorn 23.0.0 y Nginx, solo en el servidor

Para las pruebas: pytest 9.1.1, pytest-django 4.13.0, pytest-cov 7.1.0, factory_boy 3.3.3 y freezegun 1.5.5. Para revisar el código antes de cada commit: pre-commit con black, ruff y bandit.

---

## Requisitos previos

- **Python 3.12 o superior**
- **PostgreSQL 16 o superior**
- **Redis 7**, instalado como servicio o con Docker (el proyecto trae un `docker-compose.yml` que lo levanta)
- **Git**
- **Las bibliotecas que necesita WeasyPrint** para armar los PDF (Pango y HarfBuzz):
  - **Windows:** instalar [MSYS2](https://www.msys2.org/) y, en su terminal, ejecutar `pacman -S mingw-w64-x86_64-pango`. Después agregar `C:\msys64\mingw64\bin` a la variable de entorno `Path` de Windows.
  - **Linux (Ubuntu):** `sudo apt install -y libpango-1.0-0 libpangoft2-1.0-0 libharfbuzz-subset0 fonts-liberation`. La fuente Liberation Sans es la que usan los informes.

---

## Instalación

**1. Clonar el repositorio**

```bash
git clone https://github.com/HernanLovera/GestionGama_TrabajoFinal.git
cd GestionGama_TrabajoFinal
```

**2. Crear y activar el entorno virtual**

Windows (PowerShell):

```powershell
python -m venv venv
venv\Scripts\Activate.ps1
```

Linux:

```bash
python3 -m venv venv
source venv/bin/activate
```

**3. Instalar las dependencias**

```bash
pip install -r requirements-dev.txt
```

`requirements-dev.txt` incluye las del sistema (`requirements.txt`) y las de las pruebas. En el servidor alcanza con `requirements.txt`.

**4. Crear la base de datos en PostgreSQL**

```bash
psql -U postgres -c "CREATE USER gama_user WITH PASSWORD 'una_contraseña' CREATEDB;"
psql -U postgres -c "CREATE DATABASE gestion_gama OWNER gama_user;"
```

El permiso `CREATEDB` hace falta para las pruebas, que crean su propia base.

**5. Crear el archivo `.env`**

Copiar `.env.example` a `.env` y completar los valores (ver [Configuración](#configuración)).

Windows:

```powershell
copy .env.example .env
```

Linux:

```bash
cp .env.example .env
```

**6. Aplicar las migraciones**

```bash
python manage.py migrate
```

Las migraciones crean también los roles Gerente y Empleado y los permisos.

**7. Crear el usuario gerente**

```bash
python manage.py createsuperuser
```

Pide el correo, el nombre, el apellido, el DNI, el teléfono, la dirección y la contraseña. Crea el gerente activo, con el rol Gerente y acceso al admin. Hay un solo gerente: si ya existe, no se crea otro.

**8. Opcional: cargar datos de ejemplo**

En este orden:

```bash
python manage.py poblar_inventario
python manage.py poblar_descuentos
python manage.py poblar_roles
python manage.py poblar_clientes
python manage.py poblar_ventas
```

- `poblar_inventario` carga los 1000 artículos de `apps/inventario/management/articulos_ferreteria.md`.
- `poblar_descuentos` carga descuentos por plazo y por vencimiento.
- `poblar_roles` agrega los roles Cajero, Repositor y Encargado de descuentos.
- `poblar_clientes` carga los clientes de ejemplo. Va después de los descuentos para que no se envíen correos de promoción.
- `poblar_ventas` carga ventas y reservas de los últimos meses.

**9. Opcional: cobrar con el QR de Mercado Pago**

Con `MERCADOPAGO_ACCESS_TOKEN` cargado en el `.env`, crear una sola vez la sucursal y la caja de ejemplo en Mercado Pago:

```bash
python manage.py configurar_mercadopago
```

Termina indicando el valor de `MERCADOPAGO_CAJA`. Para que Mercado Pago avise los pagos, en la aplicación de Mercado Pago (Webhooks) se carga la dirección `https://<dominio del sistema>/ventas/pasarela/aviso/` con el evento "Order (Mercado Pago)". Sin esa dirección el cobro funciona igual: la ventana del cobro le pregunta el estado a Mercado Pago cada 3 segundos.

---

## Configuración

Las variables van en el archivo `.env`, en la raíz del proyecto. El `.env` está en el `.gitignore` y nunca se sube al repositorio. El archivo [.env.example](.env.example) tiene todas las variables con valores de ejemplo.

| Variable | Descripción | Obligatoria |
|---|---|---|
| `SECRET_KEY` | Clave secreta de Django | Sí |
| `DB_NAME` | Nombre de la base de datos | Sí |
| `DB_USER` | Usuario de PostgreSQL | Sí |
| `DB_PASSWORD` | Contraseña de ese usuario | Sí |
| `DB_HOST` | Servidor de la base (`localhost`) | Sí |
| `DB_PORT` | Puerto de la base (`5432`) | Sí |
| `HOSTS_EXTRA` | Direcciones extra desde las que se accede al sistema, separadas por coma | Solo en el servidor |
| `URL_DEL_SISTEMA` | Dirección completa del sistema, para los enlaces de los correos a los clientes (por defecto `http://localhost:8000`) | No |
| `EMAIL_HOST` | Servidor SMTP para enviar correos (por ejemplo `smtp.gmail.com`) | Para enviar correos |
| `EMAIL_PORT` | Puerto del servidor SMTP (por ejemplo `587`) | Para enviar correos |
| `EMAIL_HOST_USER` | Cuenta desde la que se envían los correos | Para enviar correos |
| `EMAIL_HOST_PASSWORD` | Contraseña de esa cuenta. En Gmail, una contraseña de aplicación (Cuenta de Google → Seguridad → Contraseñas de aplicaciones) | Para enviar correos |
| `EMAIL_USE_TLS` | `True` para usar TLS (puerto 587) | Para enviar correos |
| `EMAIL_USE_SSL` | `True` para usar SSL (puerto 465) | No |
| `DEFAULT_FROM_EMAIL` | Remitente de los correos | Para enviar correos |
| `CATALOGOS_IMAP_HOST` | Servidor IMAP de la casilla que recibe los catálogos de los proveedores (por ejemplo `imap.gmail.com`). Vacío, no se revisa la casilla | Para recibir catálogos |
| `CATALOGOS_IMAP_PUERTO` | Puerto IMAP (por defecto `993`) | No |
| `CATALOGOS_IMAP_USUARIO` | Cuenta de esa casilla | Para recibir catálogos |
| `CATALOGOS_IMAP_CONTRASENA` | Contraseña de esa casilla (en Gmail, una contraseña de aplicación) | Para recibir catálogos |
| `GOOGLE_CLIENT_ID` | Identificador del cliente OAuth, para ingresar con Google. Se crea en Google Cloud Console → APIs y servicios → Credenciales | Para ingresar con Google |
| `GOOGLE_CLIENT_SECRET` | Secreto de ese cliente | Para ingresar con Google |
| `MERCADOPAGO_ACCESS_TOKEN` | Access Token de prueba de la aplicación de Mercado Pago (Tus integraciones → la aplicación → Datos de integración → Pruebas → Credenciales de prueba; empieza con `APP_USR-`). Vacío, el QR es el simulado | Para cobrar con el QR de Mercado Pago |
| `MERCADOPAGO_CAJA` | La caja de Mercado Pago en la que se cobra: la que crea `configurar_mercadopago` (por defecto `GAMA001CAJA1`) | No |
| `PASARELA_SIMULADA` | `True` muestra los botones para simular el pago con Mercado Pago (por defecto `True`) | No |
| `MERCADOPAGO_WEBHOOK_SECRET` | Clave secreta de los avisos (webhooks) de la aplicación de Mercado Pago. La usan los avisos simulados; los de Mercado Pago no se validan con ella: el sistema le pregunta a Mercado Pago el estado de la orden | No |
| `MEDIA_ROOT` | Carpeta de los archivos que se guardan: catálogos, informes y reportes. Sin la variable se usa `media/` dentro del proyecto; no dejarla vacía | No |
| `REDIS_URL` | Redis de las tareas de Celery (por defecto `redis://localhost:6379/0`) | No |
| `REDIS_URL_RESULTADOS` | Redis de los resultados de las tareas (por defecto `redis://localhost:6379/1`) | No |
| `REDIS_URL_CACHE` | Redis de la caché (por defecto `redis://localhost:6379/2`) | No |

Las tres variables de Redis se leen del entorno del sistema, no del `.env`. En la PC se usan los valores por defecto. En el servidor, los servicios de `deploy/` cargan el `.env` en el entorno, y ahí sí se toman. Por eso en `.env.example` están comentadas, igual que `MEDIA_ROOT`.

---

## Ejecución

El sistema usa cuatro procesos. Cada uno va en una terminal separada, con el entorno virtual activado.

**1. Redis:** si no está instalado como servicio, levantarlo con Docker:

```bash
docker compose up -d
```

Sin Redis no se ejecutan las tareas en segundo plano.

**2. El servidor de Django:** el sistema en sí.

```bash
python manage.py runserver
```

**3. El trabajador de Celery:** ejecuta las tareas en segundo plano, como los correos a los clientes, los informes a pedido y la revisión de los catálogos que llegan por correo. Sin él, esas tareas quedan esperando.

Windows:

```powershell
celery -A config worker --loglevel=INFO --pool=solo
```

Linux:

```bash
celery -A config worker --loglevel=INFO
```

**4. Celery Beat:** dispara las tareas programadas. Por ejemplo, vence las órdenes de pago y las reservas, revisa los descuentos y los lotes por la noche, y genera el informe mensual. Sin él, nada de eso pasa solo.

```bash
celery -A config beat --loglevel=INFO
```

El sistema queda disponible en **http://localhost:8000**, y el admin de Django en **http://localhost:8000/admin/**.

---

## Pruebas

Todas las pruebas, con la cobertura en la terminal:

```bash
pytest
```

Con poca memoria conviene correrlas en dos partes:

```bash
pytest apps/auditoria apps/clientes apps/comun apps/descuentos apps/inventario apps/roles apps/usuarios apps/notificaciones
pytest apps/informes apps/pedidos apps/proveedores apps/ventas
```

Las de una sola app:

```bash
pytest apps/ventas
```

La cobertura en HTML, en la carpeta `htmlcov/`:

```bash
pytest --cov-report=html
```

Antes de cada commit, los hooks de pre-commit revisan el código (black, ruff y bandit). Se instalan una vez con:

```bash
pre-commit install
```

---

## Estructura del proyecto

| Carpeta | Qué contiene |
|---|---|
| `apps/inventario` | Productos empaquetados y fraccionados, clasificaciones (categoría, marca, modelo y tamaño), lotes y vencimientos, fraccionamiento, fórmula de precios y cambio de precios en masa |
| `apps/ventas` | Ventas en efectivo y con Mercado Pago, órdenes de pago, reservas de los clientes y anulaciones |
| `apps/descuentos` | Descuentos por plazo y por vencimiento, y su historial |
| `apps/clientes` | Clientes, correos de promociones y enlaces para reservar |
| `apps/proveedores` | Proveedores, catálogos de precios (cargados a mano o recibidos por correo) y consultas de disponibilidad |
| `apps/pedidos` | Pedidos de mercadería a los proveedores y su recepción |
| `apps/informes` | Informes de ventas en PDF, a pedido y mensuales |
| `apps/auditoria` | Registro de las operaciones y reportes de auditoría |
| `apps/notificaciones` | Panel de notificaciones de cada usuario |
| `apps/usuarios` | Cuentas, registro, ingreso con correo o con Google, Mi cuenta y sesiones |
| `apps/roles` | Roles y permisos |
| `apps/comun` | Lo que comparten los módulos |
| `config` | Configuración de Django (desarrollo, pruebas y producción) y de Celery |
| `templates` y `static` | Plantilla base, estilos, scripts e imágenes comunes |
| `deploy` | Servicios del servidor, sitio de Nginx y verificación del despliegue |
| `docs` | Documentación de las pruebas y de las implementaciones |

---

## Documentación

- **Documento del proyecto (trabajo final):** [docs/TF - 2026 - GestiónGama+.pdf](<docs/TF - 2026 - GestiónGama+.pdf>).
- **Manual de usuario:** [docs/Manual_de_Usuario.pdf](docs/Manual_de_Usuario.pdf).
- **Pruebas:** en `docs/<Módulo>/pruebas/` están las decisiones, los casos de prueba y los registros de cada fase. Por ejemplo, [docs/Ventas/pruebas/](docs/Ventas/pruebas/). Las pruebas generales y las de despliegue están en [docs/general/pruebas/](docs/general/pruebas/).
- **Implementaciones:** en `docs/<Módulo>/implementaciones/` está qué se cambió en cada paso y por qué.
- **Modelo relacional:** [docs/modelo_relacional.dbml](docs/modelo_relacional.dbml).

---

## Autor y licencia

Ricardo Hernán Lovera.

Proyecto de uso académico, sin licencia de uso.
