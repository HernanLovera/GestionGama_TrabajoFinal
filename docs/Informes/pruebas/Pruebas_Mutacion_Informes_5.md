# Pruebas — Mutación 5 — Informes

| | |
|---|---|
| **Fecha** | 21/11/2026 |
| **Alcance** | El informe mensual automático (D-1100 a D-1104) |
| **Pruebas** | Para cada mutante: `apps/informes/tests/test_automatico.py` (CP-2011 a CP-2017) |
| **Ejecución anterior** | [Pruebas_Mutacion_Informes_4.md](Pruebas_Mutacion_Informes_4.md) |
| **Implementación** | [IMPL-191](../implementaciones/IMPL-191_informe_automatico.md) |
| **Método** | 18 mutantes sobre `apps/informes/tasks.py` y la programación en `config/settings/base.py`, en una copia del proyecto igual a él (con su propia base de pruebas, reusada entre corridas): cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**17 de 18 detectados.** T01 queda sin cubrir: es equivalente (respuesta 809).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| T01 | siempre con la fecha de hoy | Sobrevivió: equivalente (respuesta 809) |
| T02 | el mes de antes del último cerrado | Detectado (CP-2011 a CP-2016) |
| T03 | sin el control del automático ya generado | Detectado (CP-2012, CP-2015) |
| T04 | los manuales cuentan como automáticos | Detectado (CP-2012) |
| T05 | la falla de la generación se propaga | Detectado (CP-2016) |
| T06 | sin el aviso de no generado | Detectado (CP-2016) |
| T07 | la falla del correo sin el aviso de sin enviar | Detectado (CP-2015) |
| T08 | el aviso de generado también si falla el correo | Detectado (CP-2015) |
| T09 | el detalle con el mes en mayúscula | Detectado (CP-2011) |
| T10 | el correo a otro usuario | Detectado (CP-2011, CP-2014) |
| T11 | el asunto sin el mes | Detectado (CP-2011) |
| T12 | el cuerpo sin el fin del período | Detectado (CP-2011) |
| T13 | el adjunto con otro nombre | Detectado (CP-2011, CP-2014) |
| T14 | el adjunto con otro tipo | Detectado (CP-2011) |
| T15 | sin el adjunto | Detectado (CP-2011, CP-2014) |
| T16 | los avisos para todos | Detectado (CP-2011, CP-2015, CP-2016) |
| T17 | el aviso con usuario | Detectado (CP-2011, CP-2015, CP-2016) |
| P01 | programada a las 00:00 | Detectado (CP-2017) |

## 2. Observaciones

- **T01:** el mutante ignora la fecha recibida y usa la del reloj. Las pruebas congelan el reloj en el mismo día que le pasan a la tarea (así la fecha de creación del informe es la de ese día), y en producción Celery no le pasa la fecha: en los dos casos dan lo mismo. El autor decidió registrarlo como equivalente (respuesta 809).
