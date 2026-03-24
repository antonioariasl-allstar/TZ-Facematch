from __future__ import annotations
from enum import Enum
from typing import Optional
from pydantic import BaseModel, Field, model_validator


# --- Enums ---

class DetectedValue(str, Enum):
    """Posibles valores categóricos detectados automáticamente por el modelo."""
    # beard
    beard_present = "present"
    beard_absent = "absent"
    beard_light = "light"
    # mustache
    mustache_present = "present"
    mustache_absent = "absent"
    # baldness
    baldness_none = "none"
    baldness_partial = "partial"
    baldness_marked = "marked"
    # hair_type
    hair_short = "short"
    hair_long = "long"
    hair_curly = "curly"
    # eyebrows
    eyebrows_thick = "thick"
    eyebrows_thin = "thin"
    eyebrows_normal = "normal"
    # age
    age_young = "young"
    age_adult = "adult"
    age_senior = "senior"
    # gender
    gender_male = "male"
    gender_female = "female"
    # face_shape
    face_oval = "oval"
    face_square = "square"
    face_round = "round"
    # universal
    unknown = "unknown"


class Visibility(str, Enum):
    """Grado de visibilidad del atributo dentro de la imagen analizada."""
    high = "high"
    medium = "medium"
    low = "low"
    none = "none"


class Usability(str, Enum):
    """Indica si un atributo puede usarse para búsquedas o revisiones."""
    usable = "usable"
    usable_with_caution = "usable_with_caution"
    not_determinable = "not_determinable"
    not_reliable = "not_reliable"


class SystemDefaultAction(str, Enum):
    """Acción que propone el sistema antes de cualquier intervención humana."""
    use = "use"
    ignore = "ignore"


class UserAction(str, Enum):
    """Acción seleccionada por el perito o analista durante la revisión."""
    none = "none"
    use = "use"
    ignore = "ignore"
    force = "force"


class FinalAction(str, Enum):
    """Acción definitiva tras combinar reglas del sistema e intervenciones humanas."""
    use = "use"
    ignore = "ignore"


class Source(str, Enum):
    """Fuente que originó la decisión final (modelo o usuario)."""
    model = "model"
    user_override = "user_override"


# --- Sub-modelo por atributo ---

class AttributeDetail(BaseModel):
    """Describe el estado completo de un atributo facial individual."""
    detected_value: Optional[str] = None  # Valor categórico detectado por el modelo
    confidence: float = Field(..., ge=0, le=1)  # Confianza asociada al valor detectado
    visibility: Visibility
    usability: Usability
    system_default_action: SystemDefaultAction
    user_action: UserAction = UserAction.none
    final_action: FinalAction
    final_weight: float = Field(..., ge=0, le=1)  # Peso que influirá en el reranking final
    source: Source
    notes: Optional[str] = None

    @model_validator(mode="after")
    def visibility_none_implies_not_determinable(self) -> AttributeDetail:
        """Asegura que visibilidad 'none' obligue a marcar el atributo como indeterminado."""
        if self.visibility == Visibility.none and self.usability != Usability.not_determinable:
            raise ValueError(
                "Si visibility = none, usability debe ser not_determinable"
            )
        return self

    @model_validator(mode="after")
    def validate_business_rules(self) -> AttributeDetail:
        """Valida reglas de negocio entre la acción del usuario y los pesos finales."""
        if self.user_action == UserAction.force and self.source != Source.user_override:
            raise ValueError("Si user_action=force, source debe ser user_override")
        if self.user_action == UserAction.ignore and self.final_weight != 0.0:
            raise ValueError("Si user_action=ignore, final_weight debe ser 0.0")
        return self


# --- Schema principal ---

class AttributesAssessment(BaseModel):
    """Agrupa la evaluación completa de atributos faciales para una cara."""
    beard: AttributeDetail
    mustache: AttributeDetail
    baldness: AttributeDetail
    hair_type: AttributeDetail
    eyebrows: AttributeDetail
    age: AttributeDetail
    gender: AttributeDetail
    face_shape: AttributeDetail