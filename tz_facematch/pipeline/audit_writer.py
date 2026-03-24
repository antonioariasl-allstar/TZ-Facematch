# -*- coding: utf-8 -*-
"""Define la interfaz abstracta para registrar auditorias de busquedas."""

from abc import ABC, abstractmethod

from tz_facematch.schemas.schema_audit import AuditRecord


class AuditWriter(ABC):
    """Interfaz para servicios que generan trazas de auditoria de una busqueda."""

    @abstractmethod
    def write(
        self,
        search_id: str,
        context: dict,
        input_snapshot: dict,
        quality_snapshot: dict,
        attributes_snapshot: dict,
        user_interventions: list,
        execution_snapshot: dict,
        results_summary: dict,
    ) -> AuditRecord:
        """Persiste la informacion relevante de una ejecucion de busqueda."""
        ...
