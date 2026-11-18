# Pruebas: verificación por mutación, Inventario, ejecución 22

| | |
|---|---|
| **Fecha** | 25/10/2026 |
| **Módulo** | Gestión de inventario: la ventana del historial de un producto, sin el botón Cerrar |
| **Pruebas** | `apps/inventario/tests/test_vistas_historial.py` (CP-551 a CP-557) |
| **Fase verde** | [Pruebas_FVerde_Inventario_40.md](Pruebas_FVerde_Inventario_40.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_21.md](Pruebas_Mutacion_Inventario_21.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia se aplicó cada mutación por separado (una regla rota en la plantilla) y se corrieron las pruebas de la ventana del historial. Una mutación está detectada si algún caso que pasaba antes falla.

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | la ventana vuelve a tener el botón Cerrar | CP-553 | `test_muestra_las_entradas_de_la_mas_reciente_a_la_mas_vieja` | Detectada |

**1 de 1 detectadas.**

## 3. Conclusión

Volver a poner el botón Cerrar en la ventana lo detecta CP-553, el caso de la regla nueva.
