"""Inference engine interface.

This defines the contract every coronary analysis model must satisfy. The
placeholder engine implements it today; a real (GPU/ONNX/MONAI) engine can be
dropped in later without changing the pipeline, API, or frontend.

CLINICAL SAFETY: All outputs are AI-assisted *suggestions* requiring physician
validation. Descriptions must use non-definitive language.
"""
from __future__ import annotations

from abc import ABC, abstractmethod
from dataclasses import dataclass, field

from app.models.enums import CadRads, CoronaryVessel, PlaqueType, UrgencyLevel


@dataclass
class VesselFinding:
    vessel: CoronaryVessel
    stenosis_percent: int
    plaque_type: PlaqueType
    calcium_score: float
    high_risk_features: bool
    confidence: float
    description: str  # non-definitive wording


@dataclass
class InferenceResult:
    model_name: str
    model_version: str
    cad_rads: CadRads
    suggested_urgency: UrgencyLevel
    overall_confidence: float
    vessel_findings: list[VesselFinding] = field(default_factory=list)
    # Extra payload: heatmap refs, segmentation refs, raw scores, etc.
    raw_output: dict = field(default_factory=dict)


@dataclass
class InferenceInput:
    study_id: str
    # Object-storage keys for the DICOM instances to analyze.
    instance_keys: list[str]
    metadata: dict = field(default_factory=dict)


class InferenceEngine(ABC):
    name: str = "base"
    version: str = "0.0.0"

    @abstractmethod
    def predict(self, payload: InferenceInput) -> InferenceResult:
        """Run analysis on a study and return structured findings."""
        raise NotImplementedError
