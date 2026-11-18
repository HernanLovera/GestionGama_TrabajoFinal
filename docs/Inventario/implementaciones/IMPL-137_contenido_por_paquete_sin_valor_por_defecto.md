# IMPL-137: El contenido por paquete sin valor por defecto

| | |
|---|---|
| **Fecha** | 12/11/2026 |
| **Módulo** | Inventario |
| **Tipo de cambio** | Corrección pedida por el autor al revisar el modelo contra el modelo relacional, sin pruebas nuevas (ninguna prueba depende del valor por defecto) |
| **Aprobado por** | Autor del proyecto: quitar el valor por defecto, mantener el mínimo (mayor a 0, con hasta dos decimales si se mide por peso, CP-43), la migración y su aplicación en la base real |
| **Decisiones** | D-704 (corregida) |
| **Pruebas** | Ninguna nueva ni modificada |

---

## 1. Qué se resolvió

`cant_paquete` tenía en el modelo un valor por defecto de 1 que no pedía ninguna decisión ni el modelo relacional: se había puesto al implementar el modelo, y D-704 lo documentó después. El autor indicó que no tiene valor por defecto: el alta lo carga siempre (lo escribe la persona). Se quitó del modelo y de D-704. El mínimo no cambia: mayor a 0, entero si se mide por unidades y con hasta dos decimales si se mide por peso (CP-43, CU-01 paso 6).

## 2. Qué se cambió

| Archivo | Cambio |
|---|---|
| `apps/inventario/models.py` | `cant_paquete` sin `default`. |
| `apps/inventario/migrations/0009_contenido_sin_valor_por_defecto.py` | La migración del cambio (sin cambios en la tabla: en SQL no hace nada). |
| `docs/Inventario/pruebas/PRUEBAS_inventario_modelos.md` | D-704 y su fila de cambios en el modelo relacional, sin el valor por defecto de `cant_paquete`. |
| `Cambios_pendientes_documentacion.md` y `Cambios_pendiente_documentacion2.md` | La fila de D-704, igual. |

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `pytest` completo, en una copia | **2733 pasan, 2 fallan (CP-1148 y CP-1149, el botón Pedidos, esperado), 6 omitidas.** |
| `check`, `makemigrations --check` y pre-commit | Sin problemas. |
| Pruebas de inventario, en el proyecto | 777 pasan, 6 omitidas. |
| Migración en la base real | Aplicada (`inventario.0009`). |

## 4. Para tener en cuenta

- **Respaldo de la base antes de migrar:** `respaldos/gamagestion_antes_contenido_sin_defecto_20261112.dump`.
- **Respaldo de los archivos originales:** `scratchpad/respaldo_contenido`.
