"""
Campos propios del módulo de Auditoría — Gestión Gama.
"""

import json

from django.db import models


class JSONConOrden(models.JSONField):
    """
    Un campo JSON que conserva el orden en que se guardaron los datos. El
    campo JSON de Django usa en PostgreSQL el tipo jsonb, que reordena las
    claves de cada objeto por su largo; este usa json, que guarda el texto tal
    cual. Con json la base no puede buscar ni comparar dentro del dato: se
    guarda y se lee entero.
    """

    def db_type(self, connection):
        return "json"

    def get_db_prep_value(self, value, connection, prepared=False):
        # Django lo envía marcado como jsonb, y la base lo reordenaría antes de
        # guardarlo: se envía como texto JSON, que la columna json toma tal cual.
        if not prepared:
            value = self.get_prep_value(value)
        return json.dumps(value, cls=self.encoder)

    def from_db_value(self, value, expression, connection):
        # Una columna json llega de la base ya convertida, en su orden.
        if isinstance(value, (dict, list)):
            return value
        return super().from_db_value(value, expression, connection)
