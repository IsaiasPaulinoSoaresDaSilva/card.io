"""Deterministic placeholder inference engine.

NOT A CLINICAL MODEL. Produces structured, reproducible pseudo-findings derived
from a hash of the study id so the full pipeline and UI can be exercised end to
end without a trained model or GPU. Every description uses non-definitive
language and the output is flagged as requiring physician confirmation.
"""
from __future__ import annotations

import hashlib

from app.ai.base import (
    InferenceEngine,
    InferenceInput,
    InferenceResult,
    VesselFinding,
)
from app.models.enums import CadRads, CoronaryVessel, PlaqueType, UrgencyLevel

_PLAQUE_BY_BUCKET = [
    PlaqueType.NONE,
    PlaqueType.CALCIFIED,
    PlaqueType.NON_CALCIFIED,
    PlaqueType.MIXED,
]


def _stenosis_to_cadrads(max_stenosis: int) -> CadRads:
    if max_stenosis == 0:
        return CadRads.RADS_0
    if max_stenosis < 25:
        return CadRads.RADS_1
    if max_stenosis < 50:
        return CadRads.RADS_2
    if max_stenosis < 70:
        return CadRads.RADS_3
    if max_stenosis < 90:
        return CadRads.RADS_4A
    if max_stenosis < 100:
        return CadRads.RADS_4B
    return CadRads.RADS_5


def _urgency(max_stenosis: int, high_risk: bool) -> UrgencyLevel:
    if max_stenosis >= 70 or high_risk:
        return UrgencyLevel.URGENT
    if max_stenosis >= 50:
        return UrgencyLevel.PRIORITY
    return UrgencyLevel.ROUTINE


def _describe(vessel: CoronaryVessel, stenosis: int, plaque: PlaqueType) -> str:
    name = vessel.value.upper()
    if stenosis == 0:
        return f"No significant findings suggested in the {name}. Requires physician confirmation."
    severity = (
        "minimal" if stenosis < 25
        else "mild" if stenosis < 50
        else "moderate" if stenosis < 70
        else "severe"
    )
    plaque_txt = {
        PlaqueType.CALCIFIED: "calcified plaque",
        PlaqueType.NON_CALCIFIED: "non-calcified plaque",
        PlaqueType.MIXED: "mixed plaque",
        PlaqueType.NONE: "no discrete plaque",
    }[plaque]
    return (
        f"Findings may suggest {severity} stenosis (~{stenosis}%) in the {name}, "
        f"possibly associated with {plaque_txt}. Requires physician confirmation."
    )


class PlaceholderEngine(InferenceEngine):
    name = "cardio-placeholder"
    version = "0.1.0"

    def predict(self, payload: InferenceInput) -> InferenceResult:
        digest = hashlib.sha256(payload.study_id.encode()).digest()

        vessels = [
            CoronaryVessel.LM,
            CoronaryVessel.LAD,
            CoronaryVessel.LCX,
            CoronaryVessel.RCA,
        ]
        findings: list[VesselFinding] = []
        max_stenosis = 0
        any_high_risk = False

        for i, vessel in enumerate(vessels):
            b = digest[i]
            stenosis = int((b / 255) * 95)  # 0..95
            plaque = (
                PlaqueType.NONE
                if stenosis == 0
                else _PLAQUE_BY_BUCKET[(b >> 2) % 4]
            )
            high_risk = stenosis >= 70 and (b % 3 == 0)
            calcium = round((digest[(i + 8) % len(digest)] / 255) * 400, 1)
            confidence = round(0.55 + (digest[(i + 16) % len(digest)] / 255) * 0.4, 2)

            max_stenosis = max(max_stenosis, stenosis)
            any_high_risk = any_high_risk or high_risk

            findings.append(
                VesselFinding(
                    vessel=vessel,
                    stenosis_percent=stenosis,
                    plaque_type=plaque,
                    calcium_score=calcium,
                    high_risk_features=high_risk,
                    confidence=confidence,
                    description=_describe(vessel, stenosis, plaque),
                )
            )

        cad_rads = _stenosis_to_cadrads(max_stenosis)
        overall_conf = round(
            sum(f.confidence for f in findings) / len(findings), 2
        )

        return InferenceResult(
            model_name=self.name,
            model_version=self.version,
            cad_rads=cad_rads,
            suggested_urgency=_urgency(max_stenosis, any_high_risk),
            overall_confidence=overall_conf,
            vessel_findings=findings,
            raw_output={
                "disclaimer": "AI-assisted, non-validated placeholder output. Not for diagnosis.",
                "max_stenosis_percent": max_stenosis,
                "instance_count": len(payload.instance_keys),
                "heatmaps": {
                    f.vessel.value: f"placeholder://heatmap/{payload.study_id}/{f.vessel.value}"
                    for f in findings
                },
            },
        )
