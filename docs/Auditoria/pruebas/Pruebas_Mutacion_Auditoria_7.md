# Pruebas — Mutación 7 — Auditoría

| | |
|---|---|
| **Fecha** | 23/11/2026 |
| **Alcance** | Los logs de informes (D-1177, D-1178) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_registro.py`, `apps/informes/tests/test_auditoria.py`, `apps/informes/tests/test_automatico.py` y `apps/informes/tests/test_a_pedido.py` |
| **Ejecución anterior** | [Pruebas_Mutacion_Auditoria_6.md](Pruebas_Mutacion_Auditoria_6.md) |
| **Implementación** | [IMPL-202](../implementaciones/IMPL-202_logs_de_informes.md) |
| **Método** | 5 mutantes en una copia del proyecto igual a él: 3 sobre `apps/informes/auditoria.py` y 2 sobre `InformeVenta.generar`. Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**4 de 5 detectados y 1 equivalente.**

| Mutante | Qué cambia | Resultado |
|---|---|---|
| I01 | el mensual y el de la gerente al revés | Detectado (CP-2135, CP-2136) |
| I02 | el informe sin leerlo de la base | Equivalente (ver observaciones) |
| I03 | el informe de la gerente como del sistema | Detectado (CP-2136) |
| I04 | el informe sin su log | Detectado (CP-2135, CP-2136, CP-2137) |
| I05 | el log después de guardar el informe, fuera de su transacción | Detectado (CP-2137) |

## 2. Observaciones

- **I02** (el informe sin releerlo de la base), equivalente (respuesta 990): `registrar_informe` recibe el informe que `generar` acaba de guardar, con su archivo ya asignado; releerlo da los mismos datos.
- **CP-2138** (la prueba de cierre del paso 2) no se muta en este paso (respuesta 990): ya falla, a propósito, por las cinco operaciones de los pasos 3 y 6 (D-1180), y un mutante que la afecte quedaría oculto detrás de esa falla. Se muta en el paso 6, cuando pase, con tres mutantes: sin el control de las operaciones que faltan, sin el de las que sobran y sin el de los casos que no existen.
