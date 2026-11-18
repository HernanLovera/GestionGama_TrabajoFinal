# Pruebas — Mutación 5 — Clientes

| | |
|---|---|
| **Fecha** | 07/11/2026 |
| **Módulo** | Gestión de clientes: el alta, la modificación y la baja (paso 3 del plan, D-441 a D-453) |
| **Código mutado** | `apps/clientes/views/clientes.py` (las vistas del alta, la modificación y la baja y sus ayudas), `apps/clientes/forms.py`, el control del estado en `apps/clientes/models.py` y las plantillas de la lista y de la ventana |
| **Pruebas** | Todas las de `apps/clientes/tests` |
| **Ejecución anterior** | [Pruebas_FVerde_Clientes_5.md](Pruebas_FVerde_Clientes_5.md) |
| **Método** | Cada mutante se aplica en una copia del proyecto, se corren las pruebas hasta la primera falla y se restaura. Tres copias en paralelo, cada una con su propia base de pruebas y sus propias bases de Redis. |

---

## 1. Resumen

| Dato | Valor |
|---|---|
| Mutantes | **29** |
| Detectados | **27** |
| Sobreviven | **2** (1 equivalente) |

| Mutante | Resultado | Prueba que lo detecta |
|---|---|---|
| H01 no pide recargar la pantalla | Detectado | CP-870 |
| H02 el DNI de la confirmación sin puntos | Detectado | CP-867 |
| H03 no controla el estado del cliente | Detectado | CP-876 |
| H04 la falla del correo no se avisa | Detectado | CP-873 |
| A01 Confirmar del alta sin controlar el permiso | Detectado | CP-865 |
| A02 la confirmación del alta reenvía lo recibido | Detectado | CP-868 |
| A03 Cancelar del alta no valida | Detectado | CP-869 |
| A04 el alta no envía el correo | Detectado | CP-870 |
| A05 otro asunto del correo del alta | Detectado | CP-870 |
| A06 el aviso de la falla del correo del alta | Detectado | CP-873 |
| A07 otro mensaje de la falla del alta | Detectado | CP-874 |
| M01 la confirmación nombra al cliente con los datos nuevos | Detectado | CP-877 |
| M02 la confirmación de la modificación reenvía lo recibido | Detectado | CP-877 |
| M03 Cancelar de la modificación no valida | Detectado | CP-878 |
| M04 la modificación anuncia el nombre anterior | Detectado | CP-879 |
| M05 el mensaje de la modificación con otro texto | Detectado | CP-879 |
| B01 la ventana de la baja no controla las reservas | Detectado | CP-884 |
| B02 la baja sin el aviso de lo que deja de recibir | Detectado | CP-883 |
| B03 el rechazo al confirmar la baja recarga | Detectado | CP-886 |
| B04 la baja no envía el correo | Detectado | CP-885 |
| B05 el modelo no controla las reservas al dar de baja | Detectado | CP-846 (modelo) |
| F01 el dato obligatorio con el mensaje de Django | Sobrevive | — |
| F02 el DNI repetido también con el mensaje de Django | Sobrevive | — |
| F03 la modificación con el DNI | Detectado | CP-875 |
| T01 un cliente inactivo con los botones | Detectado | CP-864 |
| T02 el botón de modificar sin controlar el permiso | Detectado | CP-864 |
| P01 el botón Agregar cliente sin controlar el permiso | Detectado | CP-864 |
| P02 sin los mensajes arriba de la lista | Detectado | CP-870 |
| C01 la ventana sin las etiquetas de los datos | Detectado | CP-866 |

## 2. Los mutantes que sobreviven

| Mutante | Qué cambia | Análisis |
|---|---|---|
| F02 el DNI repetido también con el mensaje de Django | El formulario agrega también el control de unicidad propio de Django. | **Equivalente**, como U05 en la mutación 1: Django no controla la unicidad de un dato que ya tiene un error, y el DNI repetido ya tiene el error del modelo. |
| F01 el dato obligatorio con el mensaje de Django | Un dato vacío se informa con el mensaje genérico de Django (&quot;Este campo es obligatorio.&quot;) y no con el del modelo (&quot;El nombre es obligatorio.&quot;). | **Hueco.** CP-871 y CP-880 dicen que cada error se informa con el mensaje del modelo, pero sus pruebas verifican solo en qué dato está el error, no el mensaje (salvo el del DNI repetido). |

Los detalles de cada mutante están en el registro de la corrida (`scratchpad/clientes/m5/`).
