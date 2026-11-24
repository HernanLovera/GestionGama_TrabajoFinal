# IMPL-210: el modelo del módulo de notificaciones

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones (modelo) |
| **Tipo de cambio** | Paso 1 del plan del módulo: decisiones, pruebas, fase roja, implementación con migración (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): el plan (1083); las respuestas 1084 a 1090 y la aclaración sobre el borrado; el documento, la sección 1.14 y los nombres de los modelos (1091); las pruebas y sus nombres (1092); la implementación, con la operación de hasta 200 caracteres (1093); el permiso para aplicar la migración (1094). La aplicación y su lugar en `INSTALLED_APPS` los agregó Claude a pedido del autor (1084). |
| **Decisiones** | D-1238 a D-1243 ([PRUEBAS_notificaciones_modelos.md](../pruebas/PRUEBAS_notificaciones_modelos.md)) |
| **Pruebas** | CP-2200 a CP-2204 (`apps/notificaciones/tests/test_models.py`) |

---

## 1. Qué se resolvió

- **La aplicación `notificaciones`**, con dos modelos:
  - `Notificacion`, el aviso de una operación;
  - `UsuarioNotificacion`, a quién le llega cada una y por qué canal.
- **La notificación** tiene:
  - el mensaje (hasta 4000 caracteres);
  - la operación concreta (hasta 200 caracteres);
  - el usuario que la causó, una referencia sin restricción en la base, y su nombre del momento, o &quot;Sistema&quot;;
  - si salió bien (las fallas no se muestran distintas);
  - la fecha y hora.

  El modelo y la base rechazan el mensaje y la operación vacíos, y una notificación sin usuario cuyo nombre no es &quot;Sistema&quot;.
- **Los destinatarios** tienen el canal, &quot;Personal&quot; o &quot;Gestión&quot; (el del gerente, donde recibe todas), y si la leyeron (al guardarse, no leída). Cada uno la lee por su cuenta. El modelo y la base rechazan otro canal y la misma notificación dos veces al mismo usuario por el mismo canal.
- **El borrado:** borrar una notificación borra sus destinatarios; borrar un usuario borra los suyos, sin cambiar las notificaciones que causó. Nadie las borra a mano: el sistema las borrará al mes (paso 6).

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/notificaciones/` | Nueva aplicación: `__init__.py`, `apps.py` (`NotificacionesConfig`), `models.py` (`Notificacion`, `UsuarioNotificacion` con `Canal`) y `migrations/0001_initial.py` (las dos tablas y sus cinco restricciones). |
| `config/settings/base.py` | `apps.notificaciones` en `INSTALLED_APPS`. |
| Pruebas | Nuevos: `apps/notificaciones/tests/__init__.py`, `conftest.py` y `test_models.py`. |
| Documentos | Nuevo: [PRUEBAS_notificaciones_modelos.md](../pruebas/PRUEBAS_notificaciones_modelos.md), con D-1238 a D-1243 y CP-2200 a CP-2204. En `Extras/Cambios_pendientes_documentacion3.md`, la sección nueva 1.14 (Notificaciones). |

## 3. Base de datos

Con el permiso del autor (respuesta 1094), la migración `notificaciones/0001_initial` se aplicó a la base de desarrollo, después del respaldo `respaldos/gamagestion_antes_notificaciones_20261123.dump`. Quedaron las dos tablas vacías.

## 4. Registros

- [Pruebas_FRoja_Notificaciones_1.md](../pruebas/Pruebas_FRoja_Notificaciones_1.md): las pruebas no cargan (no existían los modelos).
- [Pruebas_FVerde_Notificaciones_1.md](../pruebas/Pruebas_FVerde_Notificaciones_1.md): suite completa, 4109 pasan, ninguna falla y ninguna omitida.
- [Pruebas_Mutacion_Notificaciones_1.md](../pruebas/Pruebas_Mutacion_Notificaciones_1.md): 16 de 16 detectados.

## 5. Pendiente

- **Paso 2:** el panel (CU-118), sin el botón &quot;Marcar todo como leído&quot;.
- **En el servidor:** aplicar la migración en el paso 9 (despliegue).
