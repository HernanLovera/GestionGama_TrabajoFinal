# IMPL-099: la lista de clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes (pantalla: la lista con la búsqueda) |
| **Tipo de cambio** | Paso 2 del plan del módulo de clientes: decisiones, pruebas, fases rojas, implementación (fases verdes) y verificación por mutación |
| **Aprobado por** | Autor del proyecto (07/11/2026): las decisiones (con la imagen de la pantalla), las pruebas, la implementación y el cierre de los huecos de la mutación 3 |
| **Decisiones** | D-434 a D-440 (en [PRUEBAS_clientes_pantallas.md](../pruebas/PRUEBAS_clientes_pantallas.md)) |
| **Pruebas** | CP-850 a CP-862 (nuevos); CP-856 (paso 2) y CP-860 (el contador) ajustados al cerrar los huecos |
| **Documentación** | CU-114, CU-115; RF-20, RF-21; la imagen de la pantalla aportada por el autor |

---

## 1. Qué se resolvió

El botón Clientes del menú lateral no llevaba a ninguna pantalla. Ahora lleva a la lista de clientes, como en la imagen del autor:

- **La lista:**
  - todos los clientes, activos y dados de baja, ordenados por apellido y nombre;
  - cada fila muestra el nombre y el apellido, el DNI con puntos, el correo, el teléfono tal como se guardó y el estado (Activo o Inactivo);
- **La búsqueda**, mientras se escribe y sin botón:
  - **por nombre:** busca en el nombre, el apellido o el nombre completo ("Carlos Ben"), sin distinguir mayúsculas pero sí las tildes, como dice el CU;
  - **por DNI:** no cuenta los puntos que se escriban;
- **La paginación:** de a 15. El total va en el encabezado ("N clientes" o "1 cliente") y se actualiza al buscar.
- **El permiso** `clientes.ver_clientes` (gerente y empleado):
  - sin él, el botón del menú no aparece;
  - si se pide la pantalla igual, muestra que no tiene acceso.
- **Las pautas:** la búsqueda la controla un formulario. Lo que no se puede validar toma su valor por defecto, y los enlaces de las páginas llevan solo lo validado.

El botón "Agregar cliente" y los botones de modificar y dar de baja llegan en el paso 3 (D-438). Un cliente inactivo no los tendrá.

## 2. Decisiones del autor

| D | Resumen |
|---|---|
| D-434 | La lista: activos y dados de baja, por apellido y nombre; el teléfono tal como se guardó (opción a). |
| D-435 | La búsqueda por nombre (con el nombre completo, distinguiendo las tildes: opción a) y por DNI (sin contar los puntos). |
| D-436 | 15 por página; el total en el encabezado; el mensaje sin resultados. |
| D-437 | El permiso `clientes.ver_clientes` y el botón del menú. |
| D-438 | "Agregar cliente" y las acciones van en el paso 3; un cliente inactivo no tiene los botones. |
| D-439 | `FiltroClientesForm`, como en las otras listas. |
| D-440 | Los nombres de la dirección, los parámetros y los datos. |

**En las respuestas y la revisión, el autor:**
- aportó la imagen de la pantalla e indicó que el estado depende de la baja y que un cliente inactivo no tiene los botones de modificar ni de dar de baja;
- eligió mostrar el teléfono tal cual y distinguir las tildes, después de que se le explicara el caso de "Benitez" y "Benítez";
- pidió que las vistas vayan en una carpeta `views/` (`views/clientes.py` y su `__init__.py`), como en los otros módulos, y no en un `views.py`;
- preguntó si el contador y la respuesta al buscar ya existían en otros módulos, y aprobó seguir su esquema:
  - `_respuesta_filtrado.html`, como en inventario y ventas;
  - el contador escrito en la pantalla y en la respuesta, sin una plantilla aparte;
- aprobó la implementación y el cierre de los huecos.

## 3. Proceso

| Etapa | Resultado | Registro |
|---|---|---|
| Fase roja | Fallan las 28: la pantalla no existía. | [Pruebas_FRoja_Clientes_3.md](../pruebas/Pruebas_FRoja_Clientes_3.md) |
| Implementación | Verificada en una copia: suite, `check`, `makemigrations --check` y hooks. Aprobada (con las vistas en carpeta y las plantillas del patrón del proyecto) y aplicada. | — |
| Fase verde | **2132 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Clientes_3.md](../pruebas/Pruebas_FVerde_Clientes_3.md) |
| Mutación | **21 de 23 detectados.** P01 y R02 (el contador del encabezado) muestran huecos. | [Pruebas_Mutacion_Clientes_3.md](../pruebas/Pruebas_Mutacion_Clientes_3.md) |
| Fase roja de los huecos | CP-856 y CP-860 fallan con P01 y R02. | [Pruebas_FRoja_Clientes_4.md](../pruebas/Pruebas_FRoja_Clientes_4.md) |
| Fase verde | **2133 pasan, 6 omitidas, ninguna falla.** | [Pruebas_FVerde_Clientes_4.md](../pruebas/Pruebas_FVerde_Clientes_4.md) |
| Mutación | **23 de 23 detectados.** | [Pruebas_Mutacion_Clientes_4.md](../pruebas/Pruebas_Mutacion_Clientes_4.md) |

## 4. Qué se implementó

| Archivo | Cambio |
|---|---|
| `apps/usuarios/servicios.py` | El permiso `clientes.ver_clientes` (gerente y empleado). |
| `config/urls.py` | La dirección `clientes/`. |
| `templates/partials/sidebar.html` | El botón Clientes lleva a la pantalla, aparece solo con el permiso y se marca como activo en ella. |
| `apps/clientes/urls.py` (nuevo) | `clientes:clientes`. |
| `apps/clientes/forms.py` (nuevo) | `FiltroClientesForm`, con `clean_campo` y `filtros()`. |
| `apps/clientes/views/__init__.py` y `views/clientes.py` (nuevos) | La vista `clientes`. |
| `apps/clientes/templates/clientes/` (nuevos) | `clientes.html`, `partials/_tabla_clientes.html` y `partials/_respuesta_filtrado.html`. |
| `static/css/clientes.css` (nuevo) | Lo propio de la pantalla: el selector, el correo, el DNI y el teléfono en fuente monoespaciada, las etiquetas de estado. |
| Pruebas (nuevas) | `apps/clientes/tests/test_vistas_clientes.py` (CP-850 a CP-862). |

## 5. Verificación

| Comprobación | Resultado |
|---|---|
| `manage.py check` | Sin problemas. |
| `makemigrations --check` | Sin cambios pendientes (no hay migraciones). |
| Hooks de pre-commit (black, ruff, bandit) | Pasan (corridos en una copia). |
| `pytest` | **2133 pasan, 6 omitidas, ninguna falla.** |
| Base real | No se modificó. |
| Verificación manual | A cargo del autor. Hay que comparar la pantalla con la imagen y probar:<br>• buscar por nombre (también "Carlos Ben") y por DNI (con y sin puntos);<br>• pasar de página;<br>• ver un cliente dado de baja como Inactivo;<br>• entrar con un usuario sin el permiso. |

## 6. Para tener en cuenta

- **Siguiente:** el paso 3. Hay que hacer:
  - las ventanas de alta, modificación y baja, con los correos al cliente;
  - el botón "Agregar cliente" y la columna de acciones, sin los botones para un cliente inactivo (D-438).
