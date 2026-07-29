"""DICOM parsing and thumbnail generation utilities."""
from __future__ import annotations

import io
from dataclasses import dataclass, field

import numpy as np
import pydicom
from PIL import Image
from pydicom.errors import InvalidDicomError


@dataclass
class DicomMeta:
    sop_instance_uid: str
    series_instance_uid: str
    study_instance_uid: str
    modality: str | None = None
    series_number: int | None = None
    series_description: str | None = None
    study_description: str | None = None
    patient_id: str | None = None
    patient_name: str | None = None
    patient_birth_date: str | None = None
    patient_sex: str | None = None
    rows: int | None = None
    columns: int | None = None
    raw: dict = field(default_factory=dict)


def is_dicom(data: bytes) -> bool:
    try:
        pydicom.dcmread(io.BytesIO(data), stop_before_pixels=True, force=False)
        return True
    except (InvalidDicomError, Exception):  # noqa: BLE001
        return False


def parse_metadata(data: bytes) -> DicomMeta:
    ds = pydicom.dcmread(io.BytesIO(data), stop_before_pixels=True, force=True)

    def g(attr: str):
        return getattr(ds, attr, None)

    return DicomMeta(
        sop_instance_uid=str(g("SOPInstanceUID") or ""),
        series_instance_uid=str(g("SeriesInstanceUID") or ""),
        study_instance_uid=str(g("StudyInstanceUID") or ""),
        modality=_s(g("Modality")),
        series_number=_to_int(g("SeriesNumber")),
        series_description=_s(g("SeriesDescription")),
        study_description=_s(g("StudyDescription")),
        patient_id=_s(g("PatientID")),
        patient_name=_s(g("PatientName")),
        patient_birth_date=_s(g("PatientBirthDate")),
        patient_sex=_s(g("PatientSex")),
        rows=_to_int(g("Rows")),
        columns=_to_int(g("Columns")),
    )


def render_thumbnail(data: bytes, size: int = 256) -> bytes | None:
    """Render a normalized PNG thumbnail from a DICOM frame. Returns None if no pixels."""
    try:
        ds = pydicom.dcmread(io.BytesIO(data), force=True)
        arr = ds.pixel_array.astype(np.float32)
    except Exception:  # noqa: BLE001
        return None

    if arr.ndim == 3:
        arr = arr[arr.shape[0] // 2]  # middle frame for multiframe

    # Apply rescale slope/intercept to get HU when present.
    slope = float(getattr(ds, "RescaleSlope", 1) or 1)
    intercept = float(getattr(ds, "RescaleIntercept", 0) or 0)
    arr = arr * slope + intercept

    lo, hi = np.percentile(arr, [1, 99])
    if hi <= lo:
        hi = lo + 1
    arr = np.clip((arr - lo) / (hi - lo), 0, 1) * 255.0
    img = Image.fromarray(arr.astype(np.uint8))
    img.thumbnail((size, size))

    buf = io.BytesIO()
    img.convert("L").save(buf, format="PNG")
    return buf.getvalue()


def _s(value) -> str | None:
    if value is None:
        return None
    return str(value).strip() or None


def _to_int(value) -> int | None:
    try:
        return int(value)
    except (TypeError, ValueError):
        return None
