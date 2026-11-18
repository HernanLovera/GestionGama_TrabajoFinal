# Pruebas: verificación por mutación, Inventario, ejecución 13

| | |
|---|---|
| **Fecha** | 18/10/2026 |
| **Módulo** | Gestión de inventario (pantallas): paso 6, modificación de la fórmula de cálculo (CU-23 y CU-24) |
| **Pruebas** | `apps/inventario/tests/test_vistas_formula.py` (CP-233, CP-235 a CP-247), `apps/usuarios/tests/test_servicios.py` (CP-234) y `apps/comun/tests/test_operaciones.py` (CP-128 a CP-131, por el cambio en `ejecutar_operacion`) |
| **Documento de pruebas** | [PRUEBAS_inventario_pantallas.md](PRUEBAS_inventario_pantallas.md) (sección 15) |
| **Fase verde** | [Pruebas_FVerde_Inventario_31.md](Pruebas_FVerde_Inventario_31.md) |
| **Verificación anterior** | [Pruebas_Mutacion_Inventario_12.md](Pruebas_Mutacion_Inventario_12.md) |
| **Cambios en el proyecto** | **Ninguno.** Todo se hizo sobre una copia. |

---

## 1. Método

En una copia del proyecto con la implementación del paso 6 (base de prueba `test_gamagestion_mutacion13`; línea base: 63 casos pasan), se aplicó cada mutación por separado: cada una rompe **una** regla de la implementación (vistas, formulario, permiso, expresión, plantillas y `ejecutar_operacion`). Una mutación se detecta si hace fallar al menos un caso que pasaba en la línea base. M47 se agregó después de la primera corrida, para el caso del cajero de CP-234, que no tenía una mutación propia.

## 2. Resultado por mutación

| Mutación | Regla alterada | CP que debería detectarla | Casos que fallan (CP) | Resultado |
|---|---|---|---|---|
| M01 | el formulario de la fórmula no exige sesión | CP-233 | 1 (CP-233) | Detectada |
| M02 | "Guardar" no exige sesión | CP-233 | 1 (CP-233) | Detectada |
| M03 | "Cancelar" no exige sesión | CP-233 | 1 (CP-233) | Detectada |
| M04 | "Confirmar" no exige sesión | CP-233 | 1 (CP-233) | Detectada |
| M05 | el empleado tiene el permiso de modificar la fórmula | CP-234, CP-235, CP-236 | 3 (CP-234, CP-235, CP-236) | Detectada |
| M06 | nadie tiene el permiso de modificar la fórmula | CP-234, CP-235 | 23 (CP-234, CP-235, CP-237, CP-238, CP-239, CP-240, CP-241, CP-242, CP-243, CP-244, CP-245, CP-246, CP-247) | Detectada |
| M07 | el botón de la fórmula se muestra sin el permiso | CP-235 | 1 (CP-235) | Detectada |
| M08 | el botón de la fórmula no se muestra con el permiso | CP-235 | 1 (CP-235) | Detectada |
| M09 | el formulario no controla el permiso | CP-236 | 1 (CP-236) | Detectada |
| M10 | "Guardar" no controla el permiso | CP-236 | 1 (CP-236) | Detectada |
| M11 | "Cancelar" no controla el permiso | CP-236 | 1 (CP-236) | Detectada |
| M12 | "Confirmar" no controla el permiso | CP-236 | 1 (CP-236) | Detectada |
| M13 | sin el permiso no se informa la falta de acceso | CP-236 | 1 (CP-236) | Detectada |
| M14 | el formulario no trae los parámetros vigentes | CP-237 | 1 (CP-237) | Detectada |
| M15 | el formulario no muestra la fórmula vigente | CP-237 | 1 (CP-237) | Detectada |
| M16 | la expresión se muestra con punto decimal | CP-235, CP-237, CP-238, CP-240, CP-241 | 7 (CP-235, CP-237, CP-238, CP-240, CP-241) | Detectada |
| M17 | la expresión no muestra el factor con dos decimales | CP-238, CP-241 | 7 (CP-235, CP-237, CP-238, CP-240, CP-241) | Detectada |
| M18 | la confirmación no muestra la nueva expresión | CP-238, CP-241 | 3 (CP-238, CP-241) | Detectada |
| M19 | la confirmación no avisa que se modifican todos los precios | CP-238, CP-241, CP-244 | 5 (CP-238, CP-241, CP-244) | Detectada |
| M20 | la confirmación no pide la contraseña | CP-238 | 1 (CP-238) | Detectada |
| M21 | "Guardar" pide la contraseña aunque los parámetros sean inválidos | CP-243 | 12 (CP-238, CP-243, CP-244) | Detectada |
| M22 | "Cancelar" no conserva los parámetros | CP-239 | 1 (CP-239) | Detectada |
| M23 | el IVA no es obligatorio | CP-243 | 1 (CP-243) | Detectada |
| M24 | el IVA acepta decimales | CP-243 | 1 (CP-243) | Detectada |
| M25 | el IVA acepta 0 | CP-243 | 1 (CP-243) | Detectada |
| M26 | el IVA acepta más de 99 | CP-243 | 2 (CP-243, CP-245) | Detectada |
| M27 | el IVA no acepta 1 | CP-244 | 1 (CP-244) | Detectada |
| M28 | el IVA no acepta 99 | CP-244 | 1 (CP-244) | Detectada |
| M29 | la ganancia no es obligatoria | CP-243 | 1 (CP-243) | Detectada |
| M30 | la ganancia acepta decimales | CP-243 | 1 (CP-243) | Detectada |
| M31 | la ganancia acepta 0 | CP-243 | 1 (CP-243) | Detectada |
| M32 | la ganancia no acepta 1 | CP-244 | 2 (CP-244) | Detectada |
| M33 | la contraseña no se verifica | CP-241 | 2 (CP-241, CP-242) | Detectada |
| M34 | con la contraseña incorrecta se aplica igual | CP-241 | 3 (CP-241, CP-242) | Detectada |
| M35 | con la contraseña incorrecta se vuelve al formulario y no a la confirmación | CP-241 | 2 (CP-241) | Detectada |
| M36 | "Confirmar" aplica aunque los parámetros sean inválidos | CP-245 | 9 (CP-240, CP-241, CP-242, CP-244, CP-245, CP-246, CP-247) | Detectada |
| M37 | la operación se anuncia con otro nombre | CP-240, CP-247 | 2 (CP-240, CP-247) | Detectada |
| M38 | el detalle del éxito no dice que se actualizaron los precios | CP-240 | 1 (CP-240) | Detectada |
| M39 | la vista no indica el detalle de la falla | CP-247 | 1 (CP-247) | Detectada |
| M40 | ejecutar_operacion ignora el detalle de la falla | CP-247 | 1 (CP-247) | Detectada |
| M41 | ejecutar_operacion usa siempre el detalle de la falla | CP-130 | 1 (CP-130) | Detectada |
| M42 | "Confirmar" no recarga la pantalla | CP-240, CP-242, CP-247 | 3 (CP-240, CP-242, CP-247) | Detectada |
| M43 | el mensaje de éxito no se informa | CP-240 | 1 (CP-240) | Detectada |
| M44 | la falla inesperada no se informa | CP-247 | 1 (CP-247) | Detectada |
| M45 | un precio superior al máximo se trata como falla inesperada | CP-246 | 1 (CP-246) | Detectada |
| M46 | el error del precio máximo no se muestra | CP-246 | 1 (CP-246) | Detectada |
| M47 | un rol sin el permiso (cajero) puede modificar la fórmula | CP-234 | 1 (CP-234) | Detectada |

## 3. Cada caso nuevo falla con una mutación de su propia regla

| CP | Caso | Mutaciones de su regla que lo hacen fallar |
|---|---|---|
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:aplicar_formula-post]` | M04 |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:confirmar_formula-post]` | M02 |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:modificar_formula-get]` | M01 |
| CP-233 | `test_sin_sesion_se_pide_iniciar_sesion[inventario:volver_formula-post]` | M03 |
| CP-234 | `test_permiso_de_modificar_la_formula[cajero-False]` | M47 |
| CP-234 | `test_permiso_de_modificar_la_formula[empleado-False]` | M05 |
| CP-234 | `test_permiso_de_modificar_la_formula[gerente-True]` | M06 |
| CP-235 | `test_boton_de_la_formula_segun_el_permiso[empleado]` | M05, M07, M16 |
| CP-235 | `test_boton_de_la_formula_segun_el_permiso[gerente]` | M06, M08, M16 |
| CP-236 | `test_sin_el_permiso_de_modificar_la_formula` | M05, M09, M10, M11, M12, M13 |
| CP-237 | `test_formulario_con_los_parametros_vigentes` | M14, M15, M16 |
| CP-238 | `test_guardar_muestra_la_nueva_expresion_y_pide_la_contrasena` | M16, M17, M18, M19, M20 |
| CP-239 | `test_cancelar_vuelve_al_formulario_con_los_parametros` | M22 |
| CP-240 | `test_confirmar_con_la_contrasena_correcta` | M16, M37, M38, M42, M43 |
| CP-241 | `test_contrasena_incorrecta_no_aplica_y_la_vuelve_a_pedir[]` | M16, M17, M18, M19, M34, M35 |
| CP-241 | `test_contrasena_incorrecta_no_aplica_y_la_vuelve_a_pedir[otra-clave]` | M16, M17, M18, M19, M33, M34, M35 |
| CP-242 | `test_sin_limite_de_intentos` | M42 |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[-40-iva]` | M21, M23 |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[0-40-iva]` | M21, M25 |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10--5-ganancia]` | M21 |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10--ganancia]` | M21, M29 |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10-0-ganancia]` | M21, M31 |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10-4.5-ganancia]` | M21, M30 |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[10.5-40-iva]` | M21, M24 |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[100-40-iva]` | M21, M26 |
| CP-243 | `test_un_parametro_invalido_se_informa_en_su_campo[diez-40-iva]` | M21 |
| CP-244 | `test_valores_limite_validos[1-1]` | M19, M27, M32 |
| CP-244 | `test_valores_limite_validos[99-1]` | M19, M28, M32 |
| CP-245 | `test_al_confirmar_un_parametro_invalido` | M36 |
| CP-246 | `test_un_precio_de_venta_superior_al_maximo` | M45, M46 |
| CP-247 | `test_falla_inesperada_al_modificar_la_formula` | M37, M39, M40, M42, M44 |

## 4. Conclusión

- **47 de 47 mutaciones detectadas.**
- **31 de 31 casos nuevos fallan con una mutación de su propia regla**, incluidos los dos que pasaban en la fase roja 30 porque verifican que algo no ocurra (CP-234, empleado y cajero: M05 y M47).
- El argumento nuevo `detalle_falla` de `ejecutar_operacion` queda cubierto en sus dos ramas: si se ignora, falla CP-247 (M40); si se usa siempre, falla la prueba unitaria de la falla inesperada, CP-130 (M41).

**Archivos de la verificación** (en el área temporal de trabajo, fuera del proyecto): `mutacion13/catalogo.py`, `mutacion13/ejecutar.py`, `mutacion13/base.xml`, `mutacion13/res_M*.xml`, `mutacion13/resultados.json` y `mutacion13/generar_reporte.py`.
