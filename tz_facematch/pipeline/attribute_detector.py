# -*- coding: utf-8 -*-
"""Define la interfaz abstracta para detectar atributos faciales."""

from abc import ABC, abstractmethod

from tz_facematch.schemas.schema_attributes import AttributesAssessment


class AttributeDetector(ABC):
    """Interfaz para componentes que infieren atributos de una cara."""

    @abstractmethod
    def detect(self, image_id: str, face_id: str, image_path: str) -> AttributesAssessment:
        """Obtiene atributos descriptivos del rostro indicado."""
        ...
