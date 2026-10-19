"""
Paquete de configuración del proyecto — Gestión Gama.
"""

# Django importa este módulo al arrancar, así que es el lugar donde la
# aplicación de Celery queda disponible para el resto del proyecto. Sin esta
# línea, el decorador @shared_task de las tareas no encontraría a qué aplicación
# registrarse.
from .celery import app as celery_app

__all__ = ("celery_app",)
