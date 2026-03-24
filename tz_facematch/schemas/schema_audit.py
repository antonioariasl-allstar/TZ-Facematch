from __future__ import annotations
from datetime import datetime
from enum import Enum
from typing import Optional, Any
from pydantic import BaseModel, Field, model_validator


# --- Enums ---

class UserRole(str, Enum):
    """Roles habilitados en la bitácora de auditoría."""
    perito = "perito"
    analista = "analista"
    admin = "admin"


class OperationType(str, Enum):
    """Tipo de operación auditada por el sistema."""
    face_search = "face_search"


class InterventionAction(str, Enum):
    """Acciones posibles que un usuario puede aplicar sobre un atributo."""
    use = "use"
    ignore = "ignore"
    force = "force"


# --- Sub-modelos ---

class AuditContext(BaseModel):
    """Metadatos generales de la operación y del usuario que la ejecuta."""
    case_id: Optional[str] = None
    user_id: str
    user_role: UserRole
    operation_type: OperationType
    environment: str


class InputSnapshot(BaseModel):
    """Información relevante del archivo procesado y la cara seleccionada."""
    image_id: str
    image_hash: str
    original_filename: str
    faces_detected: int = Field(..., ge=0)  # Conteo total de rostros para transparencia
    selected_face_id: str


class UserIntervention(BaseModel):
    """Registro detallado de una intervención manual sobre atributos o pesos."""
    attribute: str
    action: InterventionAction
    previous_state: str
    new_state: str
    reason: Optional[str] = None
    timestamp: datetime

    @model_validator(mode="after")
    def reason_required_if_force(self) -> UserIntervention:
        """Exige documentar la razón cuando la acción elegida es 'force'."""
        if self.action == InterventionAction.force and not self.reason:
            raise ValueError(
                "reason es obligatorio cuando action = force"
            )
        return self


class ExecutionSnapshot(BaseModel):
    """Configura los parámetros técnicos usados durante la ejecución auditada."""
    search_id: str
    search_mode: str
    embedding_model_version: str
    quality_assessor_version: str
    attribute_pipeline_version: str
    similarity_metric: str
    min_face_similarity_threshold: float
    max_results: int


class ResultsSummary(BaseModel):
    """Resumen estadístico de la búsqueda ejecutada."""
    total_results: int = Field(..., ge=0)
    top_score: Optional[float] = Field(None, ge=0, le=1)
    search_status: str


class AuditTimestamps(BaseModel):
    """Tiempos clave del flujo de auditoría y ejecución."""
    created_at: datetime
    analysis_completed_at: Optional[datetime] = None
    execution_started_at: Optional[datetime] = None
    execution_completed_at: Optional[datetime] = None


class SystemInfo(BaseModel):
    """Versiones de componentes que participaron en la operación auditada."""
    pythonembedding_model_name: str = "buffalo_l"
    embedding_model_version: str = "insightface_v0.7"
    embedding_dimension: int = 512
    quality_assessor_version: str
    attribute_pipeline_version: str
    app_version: str


# --- Schema principal ---

class AuditRecord(BaseModel):
    """Entidad principal que consolida la bitácora de una búsqueda."""
    audit_id: str
    search_id: str
    context: AuditContext
    input_snapshot: InputSnapshot
    quality_snapshot: dict[str, Any]  # Estructura dinámica con los datos de calidad originales
    attributes_full_snapshot: dict[str, Any]  # Estado completo de atributos previo al reranking
    user_interventions: list[UserIntervention] = Field(default_factory=list)
    execution_snapshot: ExecutionSnapshot
    results_summary: ResultsSummary
    timestamps: AuditTimestamps
    system_info: SystemInfo

    @model_validator(mode="after")
    def analista_cannot_force(self) -> AuditRecord:
        """Impide que usuarios con rol analista utilicen la acción 'force'."""
        if self.context.user_role == UserRole.analista:
            forced = [
                i for i in self.user_interventions
                if i.action == InterventionAction.force
            ]
            if forced:
                raise ValueError(
                    "El rol analista NO puede usar la accion force (R11)"
                )
        return self