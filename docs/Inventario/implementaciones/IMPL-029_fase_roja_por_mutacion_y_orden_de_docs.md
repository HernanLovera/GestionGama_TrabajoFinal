# IMPL-029: renombrado de las ejecuciones, fase roja por mutación y orden de la documentación

| | |
|---|---|
| **Fecha** | 15/10/2026 |
| **Módulo** | Gestión de inventario (documentación de pruebas) |
| **Tipo de cambio** | Documentación. **No se modificó código del proyecto.** |
| **Pedido por** | Autor del proyecto (15/10/2026) |

---

## 1. Renombrado de las ejecuciones

- **Qué se renombró:** los documentos `Pruebas_FRoja_Inventario_18.md` a `Pruebas_FRoja_Inventario_34.md` pasaron a llamarse `Pruebas_FRoja_Inventario_2.md` a `Pruebas_FVerde_Inventario_17.md` (el número baja en 1).
- **Cambios dentro de cada documento:**
  - el título pasó a "Fase verde";
  - se agregó una fila con el nombre anterior.
- **Referencias actualizadas:** las de "ejecución N", "fase roja N" y los enlaces, en `Pruebas_FRoja_Extra.md`, `Pruebas_FRoja_Inventario_1.md` e IMPL-006 a IMPL-028.
- **Sin cambios:** `Pruebas_FRoja_Inventario_1.md` (la primera fase roja) conserva su nombre.

## 2. Verificación por mutación: [Pruebas_Mutacion_Inventario_2](../pruebas/Pruebas_Mutacion_Inventario_2.md)

**Objetivo.** Verificar que cada uno de los 290 casos que pasan falla con el error de su propia regla, igual que en [Pruebas_Mutacion_Inventario_1](../pruebas/Pruebas_Mutacion_Inventario_1.md).

**Cómo se hizo.**
- Se trabajó sobre una copia del proyecto, en el área temporal de trabajo.
- Se usaron 195 mutaciones:
  - las 102 de la verificación anterior; 4 se corrigieron porque el código había cambiado;
  - 93 nuevas (N01 a N93), para todo lo implementado en IMPL-012 a IMPL-028.

| Resultado | Valor |
|---|---|
| Casos que fallan con una mutación de su propia regla | **290 de 290** |
| Mutaciones detectadas | 189 de 195 |
| No detectadas | 6: dos equivalentes (M92, N90), dos protecciones ya acordadas (M93, N83) y **dos hallazgos** (N18, N39) |
| Casos omitidos | 12 casos de integración: no se pueden ejecutar hasta que existan los otros módulos |

**Hallazgos (no corregidos, a decisión del autor):**
1. Ningún caso usa exactamente el precio de venta máximo (9.999.999.999,99).
2. Ningún caso fracciona todo el stock (por ejemplo, 40 → 0).

## 3. Orden de la documentación

| Antes | Ahora |
|---|---|
| `docs/pruebas/` | `docs/Inventario/pruebas/` |
| `docs/implementaciones/` | `docs/Inventario/implementaciones/` |

- **Enlaces:** los relativos entre documentos (`../pruebas/...`) siguen funcionando, porque las dos carpetas se movieron juntas. Se verificaron los 125 enlaces y no hay ninguno roto.
- **Menciones antiguas:** las de `docs/pruebas/...` en el texto de las IMPL anteriores se dejaron como estaban, porque registran lo que se hizo en su momento.
- **Generadores:** se actualizaron en el área temporal de trabajo:
  - `generar_roja.py` ahora escribe `Pruebas_FVerde_Inventario_N.md` en la carpeta nueva;
  - `casos_inventario.py` apunta a la ruta nueva del documento de pruebas.

## 4. Problemas encontrados

| Problema | Solución |
|---|---|
| Cuatro mutaciones del catálogo anterior ya no se podían aplicar (cambió el código). | Se corrigió su texto de búsqueda. |
| Algunos CP no estaban en las listas de CP esperados del catálogo anterior, porque se escribieron después. | Se agregaron a las listas. El ajuste quedó documentado en el reporte (sección 1). |
| El ejecutor fallaba al leer la salida de consola, por la codificación. | Se pasó a leer en UTF-8. Los resultados no se afectaron, porque salen del XML. |
