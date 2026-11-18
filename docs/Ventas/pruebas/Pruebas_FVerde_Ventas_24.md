# Pruebas — Fase verde 24 (TDD) — Ventas

| | |
|---|---|
| **Fecha** | 08/11/2026 |
| **Módulo** | Gestión de ventas: corrección de las pautas (lo enviado se controla con formularios) y la consulta del cobro sin la pantalla de carga |
| **Pruebas** | Todas las del proyecto; detalle de CP-938 a CP-947 |
| **Ejecución anterior** | [Pruebas_FRoja_Ventas_33.md](Pruebas_FRoja_Ventas_33.md) |
| **Cambio previo a esta ejecución** | La implementación aprobada por el autor (08/11/2026), verificada antes en una copia (suite completa, `check`, `makemigrations --check` y hooks de pre-commit) y aplicada con respaldo de los archivos reemplazados: los formularios `FiltroVentasForm`, `QuitarProductoForm`, `MetodoYComentarioForm`, `OrdenCajeroForm`, `SimularPagoForm` y `AvisoPasarelaForm`; lo cargado leído (`cargas_leidas`) y el comprobante vencido (`comprobante_vencido`) guardados aparte por sus formularios; las vistas de la lista, del registro y del cobro, que ya no leen el pedido directamente; y `data-sin-carga` en la consulta del cobro. Sin cambios en la base. |
| **Comando** | `pytest`, en dos partes (todo salvo ventas, y ventas) por la memoria de la máquina |

---

## 1. Resumen

| Dato | Todo el proyecto |
|---|---|
| Casos ejecutados | **2255** |
| Pasaron (`.`) | **2249** |
| Fallaron (`F`) | **0** |
| Omitidas (`s`) | **6** |

## 2. Casos

| CP | Ejecuciones | Resultado |
|---|---|---|
| CP-938 a CP-947 | 16 | PASARON |

**Interpretación.** Pasan las 11 ejecuciones que fallaban en la fase roja, y las 5 de regresión siguen pasando. Las demás pruebas de ventas (CP-657 a CP-804), que verifican las mismas pantallas, siguen pasando: lo que ve el usuario no cambió. Los formularios y las vistas de ventas quedan cubiertos al 100 %.
