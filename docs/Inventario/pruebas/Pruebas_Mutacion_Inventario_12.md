# Pruebas: verificación por mutación, Inventario, ejecución 12

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 5, umbral mínimo. La mutación que no se detectaba en la verificación 11 |
| **Pruebas** | `apps/inventario/tests/test_vistas_umbral.py`, con CP-224 ampliado |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 13) |
| **Fase roja** | [Pruebas_FRoja_Inventario_29.md](Pruebas_FRoja_Inventario_29.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_11.md](Pruebas_Mutacion_Inventario_11.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

Se repitió, en una copia del proyecto con CP-224 ampliado (base de prueba `test_gamagestion_mutacion12`; línea base: 35 casos pasan y 1 se omite), la mutación que la verificación 11 no detectaba, del mismo catálogo. El resto del catálogo no cambia de resultado: el caso nuevo solo agrega detecciones.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M27 | se pregunta también cuando el stock es igual al umbral | CP-224 | `test_confirmar_sin_quedar_por_debajo_del_umbral[40]` | Detectada |

## 3. Conclusión

- **La mutación se detecta**, por el caso nuevo de su regla (umbral igual al stock).
- Con la verificación 11, **las 36 mutaciones del paso 5 quedan detectadas**, y cada caso del paso 5 falla con una mutación de su propia regla.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion12/catalogo.py`, `mutacion12/ejecutar.py`, `mutacion12/res_M27.xml` y `mutacion12/resultados.json`.
