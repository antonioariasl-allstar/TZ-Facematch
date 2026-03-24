# -*- coding: utf-8 -*-
"""Define la interfaz abstracta para motores de busqueda de rostros."""

from abc import ABC, abstractmethod

from tz_facematch.schemas.schema_search import SearchRecord


class SearchEngine(ABC):
    """Interfaz para componentes que buscan coincidencias faciales."""

    @abstractmethod
    def search(
        self,
        query_embedding: list[float],
        attributes_snapshot: dict,
        max_results: int,
    ) -> SearchRecord:
        """Busca coincidencias mediante un embedding de consulta y atributos contextuales."""
        ...
