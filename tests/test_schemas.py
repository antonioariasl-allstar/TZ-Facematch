"""Pruebas unitarias para validar los esquemas de TZ-Facematch."""

import pytest
from datetime import datetime, timezone
from tz_facematch.schemas import (
    QualityAssessment,
    AttributesAssessment,
    SearchRecord,
    AuditRecord,
)


# ─────────────────────────────────────────
# Helpers
# ─────────────────────────────────────────

def make_quality(processable=True, blocking_reason=None):
    """Construye el diccionario mínimo para instanciar QualityAssessment."""
    return {
        "quality_assessment_id": "qa_001",
        "image_id": "img_001",
        "face_id": "face_01",
        "processable": processable,
        "reliability_level": "high",
        "overall_quality_score": 0.82,
        "metrics": {
            "face_size_px": 132,
            "interocular_distance_px": 68,
            "sharpness_score": 114.5,
            "yaw_deg": 12.4,
            "pitch_deg": 4.1,
            "roll_deg": 2.8,
            "illumination_score": 0.71,
            "occlusion_score": 0.18,
            "face_detection_confidence": 0.97,
        },
        "quality_flags": {
            "low_resolution": False,
            "low_sharpness": False,
            "extreme_pose": False,
            "poor_illumination": False,
            "high_occlusion": False,
            "multiple_faces_detected": False,
            "face_not_detected": False,
        },
        "attribute_usability": {
            "beard": "usable",
            "mustache": "usable",
            "baldness": "usable",
            "hair_type": "usable",
            "eyebrows": "usable",
            "age": "usable",
            "gender": "usable",
            "face_shape": "usable",
        },
        "warnings": [],
        "blocking_reason": blocking_reason,
        "assessed_at": datetime.now(timezone.utc),
        "assessor_version": "quality_assessor_v1",
    }


# ─────────────────────────────────────────
# Schema 1 — Calidad
# ─────────────────────────────────────────

def test_quality_valid():
    """Valida que un payload completo se considere procesable."""
    q = QualityAssessment(**make_quality())
    assert q.processable is True
    assert q.blocking_reason is None


def test_quality_not_processable_requires_blocking_reason():
    """Si processable=False, blocking_reason es obligatorio."""
    with pytest.raises(Exception):
        QualityAssessment(**make_quality(processable=False, blocking_reason=None))


def test_quality_not_processable_with_reason():
    """Permite blockear el caso siempre que exista un motivo explícito."""
    q = QualityAssessment(**make_quality(processable=False, blocking_reason="face_not_detected"))
    assert q.processable is False
    assert q.blocking_reason == "face_not_detected"


# ─────────────────────────────────────────
# Schema 2 — Atributos
# ─────────────────────────────────────────

ATTR_BASE = {
    "detected_value": "present",
    "confidence": 0.91,
    "visibility": "high",
    "usability": "usable",
    "system_default_action": "use",
    "user_action": "none",
    "final_action": "use",
    "final_weight": 0.20,
    "source": "model",
    "notes": None,
}

def make_attributes(beard_override=None):
    """Devuelve el mapa de atributos simulando la respuesta del pipeline."""
    attrs = {attr: dict(ATTR_BASE) for attr in [
        "beard", "mustache", "baldness", "hair_type",
        "eyebrows", "age", "gender", "face_shape"
    ]}
    if beard_override:
        attrs["beard"].update(beard_override)
    return attrs


def test_attributes_valid():
    """Comprueba que el schema acepte la estructura base sin overrides."""
    a = AttributesAssessment(**make_attributes())
    assert a.beard.user_action == "none"


def test_force_requires_source_user_override():
    """Cuando user_action=force, source debe ser user_override."""
    data = make_attributes(beard_override={
        "user_action": "force",
        "source": "model",  # incorrecto
        "final_action": "use",
        "final_weight": 0.15,
    })
    with pytest.raises(Exception):
        AttributesAssessment(**data)


def test_force_with_user_override_valid():
    """Acepta un override forzado solo si la fuente es user_override."""
    data = make_attributes(beard_override={
        "user_action": "force",
        "source": "user_override",
        "final_action": "use",
        "final_weight": 0.15,
    })
    a = AttributesAssessment(**data)
    assert a.beard.source == "user_override"


def test_ignore_sets_weight_zero():
    """user_action=ignore debe resultar en final_weight=0."""
    data = make_attributes(beard_override={
        "user_action": "ignore",
        "final_action": "ignore",
        "final_weight": 0.20,  # incorrecto
        "source": "model",
    })
    with pytest.raises(Exception):
        AttributesAssessment(**data)


# ─────────────────────────────────────────
# Schema 4 — Trazabilidad (force sin reason)
# ─────────────────────────────────────────

def test_force_intervention_requires_reason():
    """Una intervención con action=force debe tener reason obligatorio."""
    intervention = {
        "attribute": "mustache",
        "action": "force",
        "previous_state": "ignore",
        "new_state": "force",
        "reason": None,  # incorrecto
        "timestamp": datetime.now(timezone.utc),
    }
    with pytest.raises(Exception):
        from tz_facematch.schemas.schema_audit import UserIntervention
        UserIntervention(**intervention)


def test_force_intervention_with_reason_valid():
    """Permite action=force cuando existe una justificación documentada."""
    from tz_facematch.schemas.schema_audit import UserIntervention
    intervention = {
        "attribute": "mustache",
        "action": "force",
        "previous_state": "ignore",
        "new_state": "force",
        "reason": "El sujeto tenía bigote según contexto del caso",
        "timestamp": datetime.now(timezone.utc),
    }
    ui = UserIntervention(**intervention)
    assert ui.reason is not None