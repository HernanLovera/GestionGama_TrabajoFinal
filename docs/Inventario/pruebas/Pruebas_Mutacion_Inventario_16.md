# Pruebas: verificación por mutación, Inventario, ejecución 16

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 7, fraccionamiento. Diseño nuevo del formulario |
| **Pruebas** | `apps/inventario/tests/test_vistas_fraccionar.py` (CP-253 reescrito) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 16) |
| **Fase verde** | [Pruebas_FVerde_Inventario_34.md](Pruebas_FVerde_Inventario_34.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_15.md](Pruebas_Mutacion_Inventario_15.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto con el diseño nuevo (base de prueba `test_gamagestion_mutacion16`; línea base: 50 casos pasan y 1 se omite), se aplicó cada mutación por separado sobre la plantilla `_modal_fraccionar.html`: cada una rompe **una** regla del recuadro o de la cuenta que arma el servidor. La actualización de la cuenta mientras se escribe (JavaScript) no se muta: las pruebas no ejecutan JavaScript y la revisa el autor a mano (D-138).

## 2. Resultado

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan | Resultado |
|---|---|---|---|---|
| M01 | el recuadro no nombra el paquete | CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]`, `test_formulario_con_los_datos_del_paquete[peso_con_decimales-textos2]`, `test_formulario_con_los_datos_del_paquete[un_paquete-textos3]`, `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | Detectada |
| M02 | el recuadro no informa los paquetes disponibles | CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]`, `test_formulario_con_los_datos_del_paquete[peso_con_decimales-textos2]`, `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | Detectada |
| M03 | con 1 paquete, el recuadro no va en singular | CP-253 | `test_formulario_con_los_datos_del_paquete[un_paquete-textos3]` | Detectada |
| M04 | el recuadro no informa el contenido de cada paquete | CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]`, `test_formulario_con_los_datos_del_paquete[peso_con_decimales-textos2]`, `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | Detectada |
| M05 | la cuenta no dice cuántos paquetes se fraccionan | CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]`, `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | Detectada |
| M06 | la cuenta dice unidades en un producto por peso | CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]` | Detectada |
| M07 | la cuenta no nombra el fraccionado | CP-253 | `test_formulario_con_los_datos_del_paquete[peso-textos1]`, `test_formulario_con_los_datos_del_paquete[unidades-textos0]` | Detectada |

## 3. Conclusión

- **7 de 7 mutaciones detectadas.**
- Los cuatro casos de CP-253 fallan con alguna mutación de su regla: `test_formulario_con_los_datos_del_paquete[peso-textos1]`, `test_formulario_con_los_datos_del_paquete[peso_con_decimales-textos2]`, `test_formulario_con_los_datos_del_paquete[un_paquete-textos3]`, `test_formulario_con_los_datos_del_paquete[unidades-textos0]`.

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion16/catalogo.py`, `mutacion16/ejecutar.py`, `mutacion16/base.xml`, `mutacion16/res_M*.xml`, `mutacion16/resultados.json` y `mutacion16/generar_reporte.py`.
