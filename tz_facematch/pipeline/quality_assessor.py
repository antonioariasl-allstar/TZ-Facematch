# -*- coding: utf-8 -*-
"""Define la interfaz abstracta para evaluar la calidad de una cara detectada."""

from abc import ABC, abstractmethod

from tz_facematch.schemas.schema_quality import QualityAssessment


class QualityAssessor(ABC):
    """Interfaz para servicios que puntuan la calidad de un recorte facial."""

    @abstractmethod
    def assess(self, image_id: str, face_id: str, image_path: str) -> QualityAssessment:
        """Calcula una evaluacion de calidad para el rostro indicado."""
        ...
