"""SQLAlchemy models. Import all here so Alembic autogenerate sees them."""
from app.models.user import User
from app.models.patient import Patient
from app.models.study import Study
from app.models.dicom_series import DicomSeries
from app.models.finding import Finding
from app.models.ai_prediction import AiPrediction
from app.models.annotation import Annotation
from app.models.report import Report
from app.models.audit_log import AuditLog

__all__ = [
    "User",
    "Patient",
    "Study",
    "DicomSeries",
    "Finding",
    "AiPrediction",
    "Annotation",
    "Report",
    "AuditLog",
]
