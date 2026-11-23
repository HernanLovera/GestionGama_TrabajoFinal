# Pruebas — Mutación 1 — Auditoría

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Alcance** | El modelo del módulo (D-1129 a D-1131, D-1133) |
| **Pruebas** | Para cada mutante: `apps/auditoria/tests/test_models.py` (CP-2042 a CP-2048) |
| **Ejecución anterior** | — (primera del módulo) |
| **Implementación** | [IMPL-196](../implementaciones/IMPL-196_modelo_de_auditoria.md) |
| **Método** | 29 mutantes en una copia del proyecto igual a él: 16 sobre el modelo (`apps/auditoria/models.py`) y 13 sobre la migración (`auditoria/0001_inicial`: la regla de la base y las restricciones). Cada uno cambia una regla, se corren las pruebas y se restaura el archivo. La base de prueba se crea de nuevo en cada corrida, porque los mutantes de la migración cambian la base. Sin mutantes, no falla ninguna. |

---

## 1. Resultado

**29 de 29 detectados.** La primera corrida (27 mutantes, 27 detectados) se hizo antes de corregir los nombres que se muestran de los tipos y los módulos (respuesta 894); esta incluye dos mutantes más para esa corrección (A15, A16).

| Mutante | Qué cambia | Resultado |
|---|---|---|
| A01 | se puede guardar un cambio | Detectado (CP-2047, CP-2048) |
| A02 | se puede borrar uno | Detectado (CP-2047, CP-2048) |
| A03 | se puede actualizar en lote | Detectado (CP-2047, CP-2048) |
| A04 | se puede borrar en lote | Detectado (CP-2047, CP-2048) |
| A05 | se puede actualizar con bulk_update | Detectado (CP-2047) |
| A06 | sin el control del nombre del sistema | Detectado (CP-2043) |
| A07 | otro nombre para el sistema | Detectado (CP-2042) |
| A08 | el tipo Consulta permitido | Detectado (CP-2042, CP-2043) |
| A09 | el módulo Contabilidad permitido | Detectado (CP-2042, CP-2043) |
| A10 | el código del reporte con cualquier prefijo | Detectado (CP-2046) |
| A11 | sin el control del rango | Detectado (CP-2046) |
| A12 | el archivo puede faltar | Detectado (CP-2046) |
| A13 | el mismo log dos veces en un reporte (modelo) | Detectado (CP-2046) |
| A14 | borrar al usuario borra sus logs | Detectado (CP-2044) |
| A15 | el tipo Modificación se muestra sin tilde | Detectado (CP-2042) |
| A16 | el módulo Auditoría se muestra sin tilde | Detectado (CP-2042) |
| G01 | sin la regla en los logs | Detectado (CP-2047) |
| G02 | sin la regla en los reportes | Detectado (CP-2048) |
| G03 | sin la regla en los vínculos | Detectado (CP-2048) |
| G04 | la regla solo para modificar | Detectado (CP-2047, CP-2048) |
| G05 | la regla solo para borrar | Detectado (CP-2047, CP-2048) |
| G06 | la base acepta el tipo Consulta | Detectado (CP-2043) |
| G07 | la base acepta el módulo Contabilidad | Detectado (CP-2043) |
| G08 | la base acepta la operación vacía | Detectado (CP-2043) |
| G09 | la base acepta un log sin usuario con otro nombre | Detectado (CP-2043) |
| G10 | la base acepta cualquier prefijo de código | Detectado (CP-2046) |
| G11 | la base acepta el rango invertido | Detectado (CP-2046) |
| G12 | la base acepta el reporte sin archivo | Detectado (CP-2046) |
| G13 | la base acepta el mismo log dos veces | Detectado (CP-2046) |

## 2. Observaciones

- **Los nombres que se muestran** (respuesta 894): al revisar la migración apareció que Django armaba los nombres de los tipos y los módulos a partir de sus nombres internos, sin tildes (&quot;Modificacion&quot;, &quot;Inicio De Sesion&quot;, &quot;Auditoria&quot;). Se corrigieron en el modelo y en la migración, y CP-2042 los verifica (aprobado por el autor, respuesta 895).
