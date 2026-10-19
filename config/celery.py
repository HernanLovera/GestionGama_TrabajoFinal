"""
Configuración de Celery — Gestión Gama.

Guardar como config/celery.py

Celery ejecuta tareas fuera del ciclo de petición y respuesta. En este proyecto
resuelve dos necesidades:

  - Tareas periódicas: la limpieza diaria de lotes vencidos (RF-09), que hasta
    ahora corría al abrir la pantalla de descuentos.
  - Tareas largas: el recálculo masivo de precios al cambiar la fórmula
    (CU-09), que con un inventario grande puede tardar más de lo que un usuario
    tolera esperando con la pantalla bloqueada.

Redis actúa como intermediario: Django deposita ahí las tareas y el worker las
retira para ejecutarlas. Es lo que permite que el servidor responda de
inmediato mientras el trabajo ocurre en otro proceso.
"""

import os

from celery import Celery

# DJANGO_SETTINGS_MODULE debe estar definido antes de crear la aplicación: el
# worker es un proceso independiente de runserver y no hereda su configuración.
os.environ.setdefault("DJANGO_SETTINGS_MODULE", "config.settings.development")

app = Celery("gestion_gama")

# namespace="CELERY" hace que Celery lea únicamente las variables de settings
# que empiezan con ese prefijo. Sin él, tomaría cualquier nombre que coincida
# con una opción suya, con el riesgo de que una configuración de Django termine
# alterando el comportamiento del worker por accidente.
app.config_from_object("django.conf:settings", namespace="CELERY")

# Descubre automáticamente los módulos tasks.py de cada aplicación instalada.
# Sin esto habría que registrar cada tarea a mano en este archivo, y olvidarse
# de una produciría un error recién al intentar ejecutarla.
app.autodiscover_tasks()


@app.task(bind=True, ignore_result=True)
def probar_worker(self):
    """
    Tarea de diagnóstico: confirma que el worker está recibiendo trabajo.

    Es lo primero que conviene ejecutar tras configurar el entorno, porque
    distingue un problema de conexión con Redis de un error en las tareas
    propias.

    Uso desde la consola de Django:

        from config.celery import probar_worker
        probar_worker.delay()

    Si el worker está corriendo, imprime su identificador en la terminal donde
    se lo lanzó.
    """
    print(f"Worker operativo. Tarea: {self.request!r}")
