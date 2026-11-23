# IMPL-195: el despliegue del módulo de informes

| | |
|---|---|
| **Fecha** | 22/11/2026 |
| **Módulo** | Informes estadísticos (despliegue en el servidor de Azure) |
| **Tipo de cambio** | Paso 11, el último del plan del módulo: actualización del servidor, sin cambios en el código |
| **Aprobado por** | Autor del proyecto (22/11/2026): el paso a paso de la actualización, los paquetes del sistema, el respaldo, la base repoblada como la de la PC (respuestas 873 b, 876 a y 877 a) y la guía (875). El autor ejecutó cada comando en el servidor. |
| **Guía** | `Extras/Guia_de_despliegue.md` (secciones 3.2, 3.8, 4, 5 y 7), fuera del repositorio |

---

## 1. Qué se hizo en el servidor

1. **Respaldo de la base** antes de actualizar (`pg_dump`).
2. **Los paquetes del sistema para los PDF:** `libpango-1.0-0`, `libpangoft2-1.0-0`, `libharfbuzz-subset0` y `fonts-liberation` (la fuente &quot;Liberation Sans&quot; de la plantilla). Verificado con `fc-list`.
3. **El código del módulo** (`git pull`, commit `9d00bd6`), `pip install -r requirements.txt` (instala `weasyprint==70.0`) y la prueba de que WeasyPrint arma un PDF.
4. **Las migraciones** `ventas.0007_fechas_de_anulacion_y_de_la_reserva` e `informes.0001_inicial`, `collectstatic`, `check --deploy` y el reinicio de `gama-web`, `gama-celery` y `gama-beat` (el beat toma la tarea del informe mensual, a las 00:10).
5. **La base repoblada como la de la PC** (D-1099, respuestas 873 b, 876 a y 877 a):
   - un respaldo nuevo;
   - la limpieza con `limpiar_base.py`, que conserva solo el superusuario gerente, los roles Gerente y Empleado, los permisos y la fórmula;
   - `poblar_inventario`, `poblar_descuentos`, `poblar_roles`, `poblar_clientes` y `poblar_ventas`, en ese orden.
6. **La verificación con `verificar.py`:**
   - 1 usuario, 5 roles, 1492 productos y los clientes Lovera y Fernandez;
   - 415 ventas (333 comunes y 82 de reservas confirmadas), ninguna reserva pendiente y la liquidación inactiva, con 8 ventas con pérdida;
   - el informe de mayo a octubre: 355 ventas exitosas y 16 anuladas, igual que en la PC.

   Los importes difieren un poco de los de la PC ($ 146.260.115,59 de facturación contra $ 147.566.008,37). Los lotes y los descuentos por vencimiento se calculan desde el día en que corren los comandos: el 22/11 en el servidor y el 21/11 en la PC.
7. **La prueba del autor en el servidor:** el informe a pedido se genera, llega por correo con el PDF y se ve y se descarga desde la pantalla de informes. **Funciona correctamente.**

## 2. Además

- **El CI de GitHub** instala los mismos paquetes de WeasyPrint antes de las pruebas. El paso lo agregó el autor en `.github/workflows/ci.yml`; con él, el aviso de HarfBuzz-Subset no debería volver a aparecer (se confirma en la próxima corrida del CI).
- **No hubo variables nuevas en el `.env`** ni cambios en `deploy/`. Los PDF se guardan en `MEDIA_ROOT` (`/srv/gestiongama/media/informes/`) y no se publican.

## 3. Pendiente

- **Verificar el primer informe automático**, el de octubre, que se genera la noche siguiente al despliegue a las 00:10. Se comprueba con el correo al gerente, o con `journalctl -u gama-celery --since "today 00:00" --no-pager | grep -i informe`.
- Con este paso termina el plan del módulo de informes. Siguen pendientes el módulo de notificaciones, que mostrará los avisos de los informes, y lo que figura en la sección 7 de la guía.
