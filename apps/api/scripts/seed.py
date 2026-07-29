"""Generate synthetic CCTA-style studies and run them through the pipeline.

Produces SYNTHETIC, non-clinical DICOM (random noise volumes with valid headers)
so the full upload -> process -> view -> report flow is demoable without real
patient data. Run inside the api container:

    python -m scripts.seed
"""
from __future__ import annotations

import datetime as dt
import io
import random

import numpy as np
import pydicom
from pydicom.dataset import Dataset, FileDataset
from pydicom.uid import (
    CTImageStorage,
    ExplicitVRLittleEndian,
    generate_uid,
)

from app.bootstrap import run_bootstrap
from app.core.security import hash_password
from app.db.session import SessionLocal
from app.models.enums import UserRole
from app.models.user import User
from app.services.ingest import ingest_upload
from app.worker.tasks import process_study

DEMO_USERS = [
    ("cardiologist@cardio.local", "Cardiologista Demo", UserRole.CARDIOLOGIST),
    ("radiologist@cardio.local", "Radiologista Demo", UserRole.RADIOLOGIST),
    ("technician@cardio.local", "Tecnico Demo", UserRole.TECHNICIAN),
]

PATIENTS = [
    ("MRN-1001", "Joao da Silva", "M"),
    ("MRN-1002", "Maria Oliveira", "F"),
    ("MRN-1003", "Carlos Souza", "M"),
]


def _make_instance(study_uid, series_uid, patient, idx) -> bytes:
    file_meta = Dataset()
    file_meta.MediaStorageSOPClassUID = CTImageStorage
    file_meta.MediaStorageSOPInstanceUID = generate_uid()
    file_meta.TransferSyntaxUID = ExplicitVRLittleEndian

    ds = FileDataset(None, {}, file_meta=file_meta, preamble=b"\0" * 128)
    ds.SOPClassUID = CTImageStorage
    ds.SOPInstanceUID = file_meta.MediaStorageSOPInstanceUID
    ds.StudyInstanceUID = study_uid
    ds.SeriesInstanceUID = series_uid
    ds.Modality = "CT"
    ds.SeriesNumber = 1
    ds.SeriesDescription = "CCTA Coronary (synthetic)"
    ds.StudyDescription = "Angio TC de Coronarias (synthetic)"
    ds.PatientID = patient[0]
    ds.PatientName = patient[1]
    ds.PatientSex = patient[2]
    ds.PatientBirthDate = "19700101"
    ds.InstanceNumber = idx
    ds.ContentDate = dt.date.today().strftime("%Y%m%d")

    arr = (np.random.rand(128, 128) * 1500).astype(np.int16)
    ds.Rows, ds.Columns = arr.shape
    ds.SamplesPerPixel = 1
    ds.PhotometricInterpretation = "MONOCHROME2"
    ds.BitsAllocated = 16
    ds.BitsStored = 16
    ds.HighBit = 15
    ds.PixelRepresentation = 1
    ds.RescaleSlope = 1
    ds.RescaleIntercept = -1024
    ds.PixelData = arr.tobytes()

    buf = io.BytesIO()
    pydicom.dcmwrite(buf, ds, write_like_original=False)
    return buf.getvalue()


def _zip_study(patient) -> bytes:
    import zipfile

    study_uid = generate_uid()
    series_uid = generate_uid()
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as zf:
        for i in range(1, 9):
            zf.writestr(f"{i:03d}.dcm", _make_instance(study_uid, series_uid, patient, i))
    return buf.getvalue()


def main() -> None:
    random.seed(42)
    np.random.seed(42)
    run_bootstrap()

    db = SessionLocal()
    try:
        for email, name, role in DEMO_USERS:
            if not db.query(User).filter(User.email == email).first():
                db.add(User(
                    email=email,
                    hashed_password=hash_password("ChangeMe123!"),
                    full_name=name,
                    role=role,
                ))
        db.commit()

        for patient in PATIENTS:
            zip_bytes = _zip_study(patient)
            study = ingest_upload(
                db, raw=zip_bytes, filename=f"{patient[0]}.zip", uploaded_by_id=None
            )
            print(f"Ingested study {study.id} for {patient[1]}")
            process_study.delay(str(study.id))
        print("Seed complete. Processing enqueued (ensure the worker is running).")
    finally:
        db.close()


if __name__ == "__main__":
    main()
