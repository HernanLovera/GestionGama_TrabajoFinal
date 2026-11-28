# Pruebas — Despliegue 1 — La primera verificación en el servidor

| | |
|---|---|
| **Fecha** | 24/11/2026 |
| **Servidor** | https://gestiongama.northcentralus.cloudapp.azure.com (Azure, Ubuntu 24.04) |
| **Pruebas** | CP-2276 a CP-2283 ([PRUEBAS_despliegue.md](PRUEBAS_despliegue.md)), con `deploy/verificar_despliegue.sh` |
| **Ejecución anterior** | [Pruebas_FVerde_General_9.md](Pruebas_FVerde_General_9.md) (la parte de la PC, CP-2275) |
| **Qué se desplegó** | IMPL-216 a IMPL-220 (con la migración `roles/0010_permiso_de_precio_en_masa`), las pruebas de despliegue y la corrección de CP-1126 ([Pruebas_FVerde_Usuarios_21.md](../../Usuarios/pruebas/Pruebas_FVerde_Usuarios_21.md)), después de que el CI del repositorio pasara. |

---

## 1. El despliegue

Lo hizo el autor, de a un comando, según la guía de despliegue (sección &quot;Actualizar el sistema&quot;):

1. Respaldo de la base antes de migrar: `respaldo_antes_precio_en_masa_20261124.dump` (729 KB), en la carpeta del usuario gama.
2. `git pull`: llegaron, entre otros, la migración `roles/0010` y el script.
3. `pip install -r requirements.txt`: sin bibliotecas nuevas.
4. `migrate`: se aplicó solo `roles.0010_permiso_de_precio_en_masa`.
5. `collectstatic`: 2 archivos copiados (`inventario.css` y `cargando.js`), 198 sin cambios.
6. Reinicio de `gama-web`, `gama-celery` y `gama-beat`: los tres activos.

## 2. La verificación

`bash deploy/verificar_despliegue.sh <casilla de pruebas del autor>`, desde `/srv/gestiongama/app`:

```
Verificando https://gestiongama.northcentralus.cloudapp.azure.com

OK     1. El servicio gama-web está activo.
OK     1. El servicio gama-celery está activo.
OK     1. El servicio gama-beat está activo.
OK     1. El servicio nginx está activo.
OK     1. El servicio postgresql está activo.
OK     1. El servicio redis-server está activo.
OK     2. No hay migraciones sin aplicar.
OK     3. La revisión de seguridad de Django no avisa nada.
OK     4. La página de ingreso responde por https.
OK     4. Por http se redirige a https.
OK     5. Los estáticos se sirven (/static/css/temas.css).
OK     6. Celery responde.
OK     7. El certificado vence en 79 días.
OK     8. Se envió el correo de prueba a <casilla de pruebas del autor>: confirme que llegó.

Memoria (MB):
                   total        used        free      shared  buff/cache   available
    Mem:             841         523          56          13         296         317
    Swap:           2047         103        1944
Disco:
    Filesystem      Size  Used Avail Use% Mounted on
    /dev/root        61G  5.4G   56G   9% /

Sin fallas.
```

El autor confirmó que el correo de prueba llegó a la casilla.

## 3. Resumen

| Caso | Resultado |
|---|---|
| CP-2276 Los servicios están activos | Los seis, activos |
| CP-2277 No faltan migraciones | Ninguna sin aplicar |
| CP-2278 La configuración real pasa la revisión de seguridad | Sin advertencias |
| CP-2279 HTTPS | https responde; http redirige a https |
| CP-2280 Los estáticos se sirven | `/static/css/temas.css`, como hoja de estilos |
| CP-2281 Celery responde | Responde |
| CP-2282 El certificado no está por vencer | Vence en 79 días |
| CP-2283 El correo sale | Se envió y llegó |

**Sin fallas: los ocho casos pasan.**

## 4. Observaciones

- **Memoria:** 317 MB disponibles de 841 MB, y 103 MB de swap en uso de 2047 MB.
- **Ubuntu pide reiniciar** (&quot;System restart required&quot;) por actualizaciones del sistema operativo. No se reinició en este despliegue; queda para hacerlo aparte.
