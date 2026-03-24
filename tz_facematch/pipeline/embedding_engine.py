# -*- coding: utf-8 -*-
"""Define la interfaz abstracta para generar embeddings faciales."""

from abc import ABC, abstractmethod


class EmbeddingEngine(ABC):
    """Interfaz para motores que producen representaciones vectoriales de rostros."""

    @abstractmethod
    def generate(self, image_path: str, face_id: str) -> list[float]:
        """Genera un embedding para el rostro indicado."""
        ...

    @abstractmethod
    def model_version(self) -> str:
        """Devuelve la version del modelo usado para generar embeddings."""
        ...
