# IMPL-011 — `dar_baja()` en clasificaciones y productos

| | |
|---|---|
| **Fecha** | 10/10/2026 |
| **Módulo** | Gestión de inventario |
| **Tipo de cambio** | Implementación de una operación del dominio (método a: una operación por vez, rojo → verde) |
| **Aprobado por** | Autor del proyecto (10/10/2026) |
| **Decisiones** | D-14, D-17, D-30, D-31, D-39, D-44, D-48, D-49, D-50, D-51, D-56 |
| **Pruebas** | Clasificaciones: CP-18, CP-20, CP-21, CP-22, CP-28 (parte de baja), CP-31, CP-95. Productos: CP-81 a CP-94 |
| **Documentación** | CU-03, CU-06, CU-08, CU-10, CU-12, CU-14; CO-05, CO-06, CO-12, CO-16, CO-20, CO-24; DSD CO-06 |

---

## 1. Acuerdos previos con el autor

| Tema | Decisión |
|---|---|
| Cómo se informa una baja rechazada | Error **general** de Django (sin campo): no hay un campo con un valor equivocado, sino una condición del registro. El mensaje informa el motivo al usuario (D-56). |
| Lista de productos que impiden la baja (CU-08/10/12/14, excepción 4) | La arma la pantalla con `productos_asignados()`; el modelo da el mensaje general. |
| Mensajes | Los propuestos fueron aprobados. |
| Alcance | Implementar `dar_baja()` completo (clasificaciones y productos) antes de `crear()`, aunque las bajas de productos no se puedan verificar hasta que exista `crear()`. |
| Fraccionado en una reserva pendiente | El autor consultó si estaba contemplado. Lo está: CU-03 paso 4 ("o su fraccionado"), D-51, CP-91, y el código lo controla antes de dar de baja nada. |

---

## 2. Qué se hizo

### 2.1 Puntos de contacto en inventario

`apps/inventario/models.py` importa las funciones de contacto que usa la baja, para que las pruebas puedan reemplazarlas donde inventario las usa (D-39):

```python
from apps.descuentos.servicios import quitar_de_descuentos
from apps.pedidos.servicios import producto_en_pedido_pendiente
from apps.proveedores.servicios import producto_en_consulta_pendiente
from apps.ventas.servicios import producto_en_reserva_pendiente
```

### 2.2 Clasificaciones

| Clase | Reglas |
|---|---|
| `Categoria` | Rechaza si ya está dada de baja (D-49), si algún producto activo la usa (D-31) o si tiene subcategorías activas (D-17). Si no, `baja = True`. |
| `Marca`, `Modelo`, `Tamano` | Rechaza si ya está dada de baja (D-49) o si algún producto activo la usa (D-31). Si no, `baja = True`. Cada clase tiene su propio método (sin clase compartida). |

### 2.3 Productos

**`ProductoEmpaquetado.dar_baja()`**
1. Rechaza si ya está dado de baja (D-49).
2. Consulta, **antes de modificar nada**:
   - pedidos pendientes del empaquetado (DEP-01);
   - consultas de disponibilidad pendientes del empaquetado (DEP-02);
   - reservas pendientes del empaquetado **y de su fraccionado** (DEP-03, D-51).
   
   Si alguna da positivo, rechaza y no se da de baja ninguno de los dos.
3. En una transacción: marca el empaquetado como dado de baja, avisa a descuentos (DEP-04) y da de baja su fraccionado. Si cualquier paso falla, se deshace todo (D-44, D-48).

**`ProductoFraccionado.dar_baja()`**
- Rechaza si ya está dado de baja (D-49) o si su paquete de origen sigue activo (D-50). Así, el fraccionado solo se da de baja a través de su paquete.
- Si no, `baja = True` y avisa a descuentos (DEP-04).

**Diferencia con el ejemplo aprobado:** el ejemplo obtenía el fraccionado con `self.producto_fraccionado if self.es_fraccionable else None`. Se implementó como `getattr(self, "producto_fraccionado", None)`, que da el mismo resultado pero no falla si un paquete marcado como fraccionable no tuviera fraccionado.

---

## 3. Verificación

| Comprobación | Resultado |
|---|---|
| `ruff check apps/inventario/models.py` | Sin observaciones |
| `makemigrations --check` | Sin cambios (`dar_baja()` no modifica la estructura) |
| Importar los puntos de contacto | Sin importaciones circulares (la suite carga y se ejecuta) |
| CP-18, CP-20, CP-31, CP-95 | **Pasan** |
| CP-21, CP-22, CP-81 a CP-94 | Fallan en la preparación porque falta `ProductoEmpaquetado.crear()`. Se verificarán al implementarlo. |
| CP-28 | La baja de la subcategoría funciona; el caso sigue fallando por el campo del error de nombre repetido (pendiente aparte). |
| Suite completa | 47 pasan (antes 34), 112 fallan, 92 con error de preparación, 7 omitidas. Ya no hay fallos por falta de `dar_baja()`. Detalle en [Pruebas_FVerde_Inventario_2](../pruebas/Pruebas_FVerde_Inventario_2.md). |

---

## 4. Problemas encontrados

Ninguno.

---

## 5. Próximo paso

Implementar `ProductoEmpaquetado.crear()` y `ProductoFraccionado.crear()`, que destraban la mayoría de las pruebas (incluidas las de baja de productos), previa aprobación del autor.
