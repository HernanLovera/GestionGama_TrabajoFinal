# IMPL-111: solo vale el último enlace de cada promoción

| | |
|---|---|
| **Fecha** | 10/11/2026 |
| **Módulo** | Gestión de clientes |
| **Tipo de cambio** | Corrección pedida por el autor: decisión, pruebas, fase roja, implementación (fase verde) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (10/11/2026): la regla, el mensaje, que reemplace aunque el correo nuevo no haya salido, el orden de los controles, el caso simultáneo, los casos y la implementación |
| **Decisiones** | D-582 (en [PRUEBAS_clientes_modelos.md](../pruebas/PRUEBAS_clientes_modelos.md)); modifica D-459 y D-467 |
| **Pruebas** | CP-1136 a CP-1139 (modelo) y CP-1140 (pantallas), nuevos |
| **Documentación** | CU-112, CU-113, CU-79, RNF-09 |

---

## 1. Qué se resolvió

- **El problema:** cada aviso de una promoción le manda al cliente un enlace nuevo, y los anteriores seguían valiendo. Si el gerente desactivaba un descuento para corregirlo y lo volvía a activar, el cliente podía seguir usando el enlace del aviso anterior, y además podía reservar una vez con cada enlace.
- **La corrección:** solo vale el último enlace de cada promoción. Cuando a un cliente se le registra un aviso nuevo de la misma promoción, sus enlaces anteriores de esa promoción dejan de valer, aunque el correo nuevo no haya salido. Al abrirlos, y en cada paso de la página, se informa El enlace ya no es válido: te enviamos uno más nuevo para esta promoción.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-582 | Solo vale el último enlace de cada promoción; el mensaje; el orden de los controles (no válido → ya usado → reemplazado → vencido → promoción no disponible); el caso simultáneo se acepta. |

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | 5 fallan, ninguna pasa. Se corrigió en CP-1140 la forma de pedir "Cancelar" (un enlace, con GET). | [Pruebas_FRoja_Clientes_14.md](../pruebas/Pruebas_FRoja_Clientes_14.md) |
| Fase verde | **2482 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Clientes_12.md](../pruebas/Pruebas_FVerde_Clientes_12.md) |
| Mutación | **8 de 8.** | [Pruebas_Mutacion_Clientes_11.md](../pruebas/Pruebas_Mutacion_Clientes_11.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/clientes/models.py` | `EnlaceReserva.abrir` rechaza un enlace si existe otro del mismo cliente y del mismo descuento registrado después. Como la página y el registro de la reserva usan `abrir`, el control vale en los dos. |
| Pruebas | **Secciones nuevas:** la 12 de `test_alta_reserva.py` y la 16 de `test_reserva_cliente.py`. Ninguna prueba anterior cambió. |

Sin funciones, clases ni constantes nuevas, y sin cambios en la base de datos.

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` y `makemigrations --check` | Sin problemas ni cambios pendientes. |
| Hooks de pre-commit (black, ruff, bandit) | Pasan. |
| `pytest` | Ver la sección 3. |
| Verificación manual | A cargo del autor: activar un descuento por plazo (llega un correo), desactivarlo y volver a activarlo (llega otro); el enlace del primer correo informa que ya no es válido y el del segundo abre la página. |

## 6. Para tener en cuenta

- **Respaldo del archivo original:** `scratchpad/clientes/respaldo_d582`.
- **Los enlaces de la red local:** el enlace usa `URL_DEL_SISTEMA` del `.env`; si cambia la dirección de la computadora, hay que actualizarla y reiniciar el servidor (con `0.0.0.0:8000`) y el worker de Celery.
- **Cambio para el TF:** CU-113 y RNF-09, en la sección 5 del documento de pruebas y en `Cambios_pendientes_documentacion.md`.
