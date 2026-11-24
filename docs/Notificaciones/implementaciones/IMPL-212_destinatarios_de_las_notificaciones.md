# IMPL-212: a quién le llega cada notificación

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Módulo** | Notificaciones (los destinatarios) |
| **Tipo de cambio** | Paso 3 del plan del módulo: decisiones, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (23/11/2026): las respuestas 1119 a 1129 (la tabla, operación por operación), los detalles 1130 y el documento con la sección 1.14; las pruebas y sus nombres (1131); la implementación y sus nombres (1132); el filtro redundante quitado después de la mutación (1133). |
| **Decisiones** | D-1255 a D-1261 ([PRUEBAS_notificaciones_destinatarios.md](../pruebas/PRUEBAS_notificaciones_destinatarios.md)) |
| **Pruebas** | CP-2220 a CP-2227 (`apps/notificaciones/tests/test_destinatarios.py`) |

---

## 1. Qué se resolvió

- **La tabla de destinatarios:** las 87 operaciones que el sistema anuncia, cada una con su regla.
  - Las reglas son cinco: &quot;quien la hizo&quot;, &quot;quien la hizo y el gerente&quot;, &quot;todos&quot;, &quot;el gerente&quot; y &quot;nadie&quot;.
  - Está en `apps/notificaciones/destinatarios.py` y en la sección 4 del documento.
- **La función que decide los destinatarios.** Dada una operación, quién la hizo (un usuario o el sistema) y si salió bien, devuelve a quién le llega y por qué canal:
  - **Cuando sale bien:** se aplica la regla, por &quot;Personal&quot;. Lo que el sistema hace en lugar de un usuario le llega al gerente.
  - **Cuando falla:** si la hizo un usuario, solo a él. Si la hizo el sistema o es una sesión, al gerente.
  - **&quot;Gestión&quot;:** siempre llega además al gerente, salvo las operaciones de &quot;nadie&quot; que salen bien.
  - **&quot;Todos&quot;:** son los usuarios activos.
  - **Sin repetidos:** cada destinatario aparece una sola vez por canal.
- **Ninguna operación queda fuera de la tabla:** una prueba lee el código, junta todas las operaciones que se anuncian y las compara con la tabla.
- **Todavía no se crea ninguna notificación:** la tabla y la función se usan en el paso 4.

## 2. Archivos

| Archivo | Cambio |
|---|---|
| `apps/notificaciones/destinatarios.py` | Nuevo: `REGLAS` y `destinatarios(operacion, usuario, exito)`, con las constantes de los canales, las reglas, las clasificaciones y las sesiones. |
| Pruebas | Nuevo: `apps/notificaciones/tests/test_destinatarios.py`. |
| Documentos | Nuevo: [PRUEBAS_notificaciones_destinatarios.md](../pruebas/PRUEBAS_notificaciones_destinatarios.md), con D-1255 a D-1261, CP-2220 a CP-2227 y la tabla. En `Extras/Cambios_pendientes_documentacion3.md`, cinco filas de RNF-10 y CU-117 en la sección 1.14. |

## 3. Registros

- [Pruebas_FRoja_Notificaciones_3.md](../pruebas/Pruebas_FRoja_Notificaciones_3.md): las pruebas nuevas no cargan (no existía el módulo).
- [Pruebas_FVerde_Notificaciones_3.md](../pruebas/Pruebas_FVerde_Notificaciones_3.md): suite completa, 4143 pasan, ninguna falla y ninguna omitida.
- [Pruebas_Mutacion_Notificaciones_3.md](../pruebas/Pruebas_Mutacion_Notificaciones_3.md): 14 de 15 en la primera corrida (un mutante equivalente); con la respuesta 1133, 14 de 14.

## 4. Pendiente

- **Paso 4:** crear las notificaciones con esta tabla al recibir cada anuncio, y quitar `solo_gerente` de los anuncios (D-1255).
