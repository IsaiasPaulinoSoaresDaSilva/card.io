"""Domain enumerations shared across models and schemas."""
from __future__ import annotations

import enum


class UserRole(str, enum.Enum):
    ADMIN = "admin"
    CARDIOLOGIST = "cardiologist"
    RADIOLOGIST = "radiologist"
    TECHNICIAN = "technician"


class StudyStatus(str, enum.Enum):
    UPLOADED = "uploaded"
    QUEUED = "queued"
    PROCESSING = "processing"
    ANALYZED = "analyzed"
    FAILED = "failed"


class UrgencyLevel(str, enum.Enum):
    ROUTINE = "routine"
    PRIORITY = "priority"
    URGENT = "urgent"


class CoronaryVessel(str, enum.Enum):
    """Standard coronary segments analyzed by the pipeline."""
    LM = "lm"      # Left main
    LAD = "lad"    # Left anterior descending
    LCX = "lcx"    # Left circumflex
    RCA = "rca"    # Right coronary artery


class PlaqueType(str, enum.Enum):
    CALCIFIED = "calcified"
    NON_CALCIFIED = "non_calcified"
    MIXED = "mixed"
    NONE = "none"


class CadRads(str, enum.Enum):
    """CAD-RADS 2.0 categories. Placeholder values produced by non-validated AI."""
    RADS_0 = "0"
    RADS_1 = "1"
    RADS_2 = "2"
    RADS_3 = "3"
    RADS_4A = "4A"
    RADS_4B = "4B"
    RADS_5 = "5"
    RADS_N = "N"  # Non-diagnostic


class ReportStatus(str, enum.Enum):
    DRAFT = "draft"
    FINALIZED = "finalized"
    AMENDED = "amended"


class AuditAction(str, enum.Enum):
    LOGIN = "login"
    LOGOUT = "logout"
    CREATE = "create"
    READ = "read"
    UPDATE = "update"
    DELETE = "delete"
    UPLOAD = "upload"
    EXPORT = "export"
