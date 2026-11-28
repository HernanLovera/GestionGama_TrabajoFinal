# IMPL-221: las pruebas de despliegue

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Módulo** | General: la configuración del servidor y el despliegue |
| **Tipo de cambio** | Pruebas nuevas, pedidas por el autor: una prueba automática en la PC y un script de verificación de solo lectura para el servidor, con su primera ejecución en un despliegue real |
| **Aprobado por** | Autor del proyecto (24/11/2026): el plan (respuestas 1248 a 1251); la prueba, el script, el documento y sus nombres (1252). |
| **Decisiones** | D-1299 ([PRUEBAS_despliegue.md](../pruebas/PRUEBAS_despliegue.md)) |
| **Pruebas** | CP-2275 (en la PC) y CP-2276 a CP-2283 (en el servidor) |

---

## 1. Qué se agregó

- **En la PC (CP-2275):** la revisión de seguridad de Django (`check --deploy`) con la configuración del servidor no da ninguna advertencia. Para esa revisión se usa una clave secreta larga y aleatoria, como la del servidor, y se controla que el único aviso silenciado siga siendo W021.
- **En el servidor (CP-2276 a CP-2283):** el script `deploy/verificar_despliegue.sh`, que el autor corre a mano después de cada despliegue, con una dirección de correo para la prueba. Revisa:
  - los seis servicios;
  - que no falten migraciones;
  - la revisión de seguridad con la configuración real;
  - HTTPS y la redirección desde http;
  - los estáticos;
  - Celery;
  - el vencimiento del certificado;
  - el envío de un correo.

  Además muestra la memoria y el disco libres como información. Solo consulta; lo único que hace aparte es mandar el correo de prueba.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `deploy/verificar_despliegue.sh` (nuevo) | El script de verificación. |
| `apps/comun/tests/test_produccion.py` | CP-2275. |
| `docs/general/pruebas/PRUEBAS_despliegue.md` (nuevo) | D-1299 y los casos. |

## 3. Registros

- [Pruebas_FVerde_General_9.md](../pruebas/Pruebas_FVerde_General_9.md): CP-2275; 37 pasan. La prueba detecta los dos cambios de la configuración que se probaron.
- [Pruebas_Despliegue_1.md](../pruebas/Pruebas_Despliegue_1.md): la primera ejecución en el servidor, con el despliegue de IMPL-216 a IMPL-220. Sin fallas; el correo de prueba llegó.

## 4. Pendiente

- Reiniciar el servidor por las actualizaciones de Ubuntu que lo piden, aparte del despliegue.
- Medir CP-2263 (el recálculo de la fórmula) en el servidor, en otro momento (respuesta del autor).
