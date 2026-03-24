from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, model_validator


# --- Enums ---

class SearchMode(str, Enum):
    """Define si la búsqueda usa solo rostro o combina atributos."""
    face_only = "face_only"
    face_plus_attributes = "face_plus_attributes"


class SearchStatus(str, Enum):
    """Estado operativo del flujo de búsqueda en la plataforma."""
    ready = "ready"
    executed = "executed"
    blocked = "blocked"
    failed = "failed"


class ParticipationValue(str, Enum):
    """Describe si cada atributo participó o fue descartado en el reranking."""
    used_in_reranking = "used_in_reranking"
    ignored = "ignored"
    forced_by_user = "forced_by_user"
    not_applied = "not_applied"


class FinalAction(str, Enum):
    """Acción final tomada para un atributo dentro del snapshot."""
    use = "use"
    ignore = "ignore"


class Source(str, Enum):
    """Origen de la decisión aplicada al atributo (modelo o usuario)."""
    model = "model"
    user_override = "user_override"


# --- Sub-modelos ---

class AttributeSnapshot(BaseModel):
    """Estado final y peso asignado a un atributo durante la búsqueda."""
    final_action: FinalAction
    final_weight: float = Field(..., ge=0, le=1)
    source: Source


class AttributesSnapshot(BaseModel):
    """Colección de snapshots para todos los atributos soportados."""
    beard: AttributeSnapshot
    mustache: AttributeSnapshot
    baldness: AttributeSnapshot
    hair_type: AttributeSnapshot
    eyebrows: AttributeSnapshot
    age: AttributeSnapshot
    gender: AttributeSnapshot
    face_shape: AttributeSnapshot


class ExecutionConfig(BaseModel):
    """Parámetros de ejecución utilizados al disparar la búsqueda."""
    pythonembedding_model_name: str = "buffalo_l"
    embedding_model_version: str = "insightface_v0.7"
    embedding_dimension: int = 512
    quality_assessor_version: str
    attribute_pipeline_version: str
    similarity_metric: str = "cosine"
    face_similarity_weight: float = Field(1.0, ge=0, le=1)
    attribute_reranking_enabled: bool = True  # Permite atenuar completamente la capa de atributos
    max_results: int = Field(20, le=20)  # Tope duro para mantener latencia predecible
    min_face_similarity_threshold: float = Field(0.45, ge=0, le=1)  # Evita retornar coincidencias débiles
    include_low_reliability_warning: bool = True


class ParticipationInReranking(BaseModel):
    """Explica cómo se consideró cada atributo durante el reranking final."""
    beard: ParticipationValue
    mustache: ParticipationValue
    baldness: ParticipationValue
    hair_type: ParticipationValue
    eyebrows: ParticipationValue
    age: ParticipationValue
    gender: ParticipationValue
    face_shape: ParticipationValue


class SearchResult(BaseModel):
    """Resultado individual devuelto por la búsqueda de rostros."""
    rank: int = Field(..., ge=1)
    candidate_image_id: str
    candidate_face_id: str
    face_similarity_score: float = Field(..., ge=0, le=1)
    attribute_adjustment_score: float = Field(..., ge=0, le=1)
    final_score: float = Field(..., ge=0, le=1)
    participation_in_reranking: ParticipationInReranking
    candidate_quality_reliability: str
    notes: Optional[str] = None


# --- Schema principal ---

class SearchRecord(BaseModel):
    """Representa una ejecución completa de búsqueda y su trazabilidad."""
    search_id: str
    case_id: Optional[str] = None
    user_id: str
    query_image_id: str
    query_face_id: str
    quality_assessment_id: str  # Referencia a la evaluación de calidad usada como insumo
    attributes_snapshot: AttributesSnapshot
    search_mode: SearchMode
    status: SearchStatus
    execution_config: ExecutionConfig
    results: list[SearchResult] = Field(default_factory=list)  # Colección ordenada de candidatos
    created_at: datetime
    executed_at: Optional[datetime] = None

    @model_validator(mode="after")
    def validate_search_mode(self) -> SearchRecord:
        """Valida que el modo de búsqueda sea coherente con los atributos activos."""
        active = [
            a for a in [
                self.attributes_snapshot.beard,
                self.attributes_snapshot.mustache,
                self.attributes_snapshot.baldness,
                self.attributes_snapshot.hair_type,
                self.attributes_snapshot.eyebrows,
                self.attributes_snapshot.age,
                self.attributes_snapshot.gender,
                self.attributes_snapshot.face_shape,
            ]
            if a.final_weight > 0
        ]
        if active and self.search_mode == SearchMode.face_only:
            raise ValueError(
                "search_mode debe ser face_plus_attributes si hay atributos activos"
            )
        if not active and self.search_mode == SearchMode.face_plus_attributes:
            raise ValueError(
                "search_mode debe ser face_only si no hay atributos activos"
            )
        return self