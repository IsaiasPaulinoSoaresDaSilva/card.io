"""Model registry. Resolves the active inference engine.

Swap the active engine here (or via env) when a real model is integrated.
Designed to support model versioning and A/B selection later.
"""
from __future__ import annotations

from app.ai.base import InferenceEngine
from app.ai.placeholder import PlaceholderEngine

_ENGINES: dict[str, InferenceEngine] = {
    PlaceholderEngine.name: PlaceholderEngine(),
}

_ACTIVE = PlaceholderEngine.name


def get_engine(name: str | None = None) -> InferenceEngine:
    return _ENGINES[name or _ACTIVE]
