"""Punto de entrada que expone los esquemas públicos del dominio Facematch."""

from .schema_quality import QualityAssessment
from .schema_attributes import AttributesAssessment
from .schema_search import SearchRecord
from .schema_audit import AuditRecord

# Facilita importaciones explícitas desde tz_facematch.schemas
__all__ = [
    'QualityAssessment',
    'AttributesAssessment',
    'SearchRecord',
    'AuditRecord',
]
