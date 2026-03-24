from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, model_validator


# --- Enums ---

class ReliabilityLevel(str, Enum):
    """Nivel global de confianza asignado a la evaluación de calidad."""
    high = "high"
    medium = "medium"
    low = "low"


class AttributeUsability(str, Enum):
    """Define si un atributo es utilizable o si debe descartarse durante la búsqueda."""
    usable = "usable"
    usable_with_caution = "usable_with_caution"
    not_determinable = "not_determinable"
    not_reliable = "not_reliable"


# --- Sub-modelos ---

class QualityMetrics(BaseModel):
    """Agrupa las métricas numéricas capturadas durante la evaluación facial."""
    face_size_px: float = Field(..., ge=0)
    interocular_distance_px: float = Field(..., ge=0)
    sharpness_score: float = Field(..., ge=0)
    yaw_deg: float
    pitch_deg: float
    roll_deg: float
    illumination_score: float = Field(..., ge=0, le=1)
    occlusion_score: float = Field(..., ge=0, le=1)
    face_detection_confidence: float = Field(..., ge=0, le=1)


class QualityFlags(BaseModel):
    """Banderas binarias que describen problemas detectados durante el análisis."""
    low_resolution: bool = False
    low_sharpness: bool = False
    extreme_pose: bool = False
    poor_illumination: bool = False
    high_occlusion: bool = False
    multiple_faces_detected: bool = False
    face_not_detected: bool = False


class AttributeUsabilityMap(BaseModel):
    """Mapa uno a uno entre cada atributo facial y su usabilidad declarada."""
    beard: AttributeUsability
    mustache: AttributeUsability
    baldness: AttributeUsability
    hair_type: AttributeUsability
    eyebrows: AttributeUsability
    age: AttributeUsability
    gender: AttributeUsability
    face_shape: AttributeUsability


# --- Schema principal ---

class QualityAssessment(BaseModel):
    """Modelo principal que describe el dictamen de calidad para una cara individual."""
    quality_assessment_id: str
    image_id: str
    face_id: str
    processable: bool
    reliability_level: ReliabilityLevel
    overall_quality_score: float = Field(..., ge=0, le=1)  # Puntaje normalizado entre 0 y 1
    metrics: QualityMetrics
    quality_flags: QualityFlags
    attribute_usability: AttributeUsabilityMap
    warnings: list[str] = Field(default_factory=list)  # Advertencias no bloqueantes
    blocking_reason: Optional[str] = None
    assessed_at: datetime
    assessor_version: str

    @model_validator(mode="after")
    def blocking_reason_required_if_not_processable(self) -> QualityAssessment:
        """Exige especificar un motivo cuando la imagen no se puede procesar."""
        if not self.processable and not self.blocking_reason:
            raise ValueError(
                "blocking_reason es obligatorio cuando processable = False"
            )
        return self