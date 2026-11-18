# Pruebas — Fase roja 5 (TDD) — General

| | |
|---|---|
| **Fecha** | 14/11/2026 |
| **Alcance** | La configuración del servidor (D-760 a D-763) y el tiempo del bloqueo por intentos fallidos (D-765) |
| **Pruebas** | Todas las del proyecto; nueva: `apps/comun/tests/test_produccion.py` (CP-1377 a CP-1385); cambian CP-1151, CP-1152 y CP-1162 en `apps/usuarios/tests/test_sesion.py` |
| **Documentos de pruebas** | [PRUEBAS_general.md](PRUEBAS_general.md) (D-760 a D-764, CP-1377 a CP-1385) y [PRUEBAS_usuarios_pantallas.md](../../Usuarios/pruebas/PRUEBAS_usuarios_pantallas.md) (D-765, CP-1151, CP-1152, CP-1162) |
| **Ejecución anterior** | [Pruebas_FRoja_General_4.md](Pruebas_FRoja_General_4.md) |
| **Cambios en el proyecto** | Los casos y las pruebas, aprobados por el autor (14/11/2026). Los ajustes de `config/settings/production.py`, `config/settings/base.py` (`DETRAS_DE_PROXY = False`, sin `MAILERS`) y `requirements.txt` (`gunicorn`) los escribió el autor a mano antes de las pruebas; por eso esta fase se corrió en una copia con esos dos archivos de configuración como estaban en el último commit. |
| **Comando** | `pytest`, en dos partes (todo menos ventas, y ventas), en una copia del proyecto |

---

## 1. Resultado

| Parte | Pasan | Fallan | Errores | Omitidas |
|---|---|---|---|---|
| Todo menos ventas | 2057 | 14 | 0 | 6 |
| Ventas | 739 | 0 | 0 | — |

## 2. Por qué fallan

| Causa | Cuántas | Qué falta |
|---|---|---|
| La configuración del servidor rechaza todo pedido (`ALLOWED_HOSTS = []`): responde 400 | 7 (CP-1377, CP-1378, CP-1379, CP-1382 y CP-1383 reciben el 400; CP-1380 y CP-1381, porque sin la pantalla no hay cookie del token: `KeyError: 'csrftoken'`) | Los dominios del servidor (D-760) y, detrás de ellos, HTTPS (D-761) y el dispositivo real (D-762). |
| La configuración del servidor no tiene registro de mensajes (`LOGGING`) | 1 (CP-1385: `AttributeError`) | El registro de los errores (D-763). |
| El mensaje del bloqueo dice 5 minutos | 4 (CP-1151, CP-1152, CP-1162 y CP-1384) | El bloqueo de 20 segundos (D-765). |
| CP-1148 y CP-1149 (el botón Pedidos) | 2 | Fallan siempre: el módulo de pedidos no existe. |

**Lectura.** Fallan los 12 casos nuevos o modificados. Con la configuración anterior, el primer control del servidor (el dominio) rechaza todos los pedidos, así que CP-1378 a CP-1383 fallan antes de llegar a su propia regla; CP-1384 falla por el mensaje, porque la configuración de la PC ya usa la dirección de la conexión (su regla es de las de "no ocurre"). Que cada caso detecte la falta de su propia regla se verifica en la mutación, con un mutante por ajuste (los dominios, el aviso de HTTPS, la redirección, las cookies, HSTS, `DETRAS_DE_PROXY`, la lectura de `X-Real-IP`, el uso de la conexión sin el encabezado, el registro y el tiempo del bloqueo).
