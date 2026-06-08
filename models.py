from pydantic import BaseModel
from typing import Optional
from enum import Enum

# --- Enums (fixed choice values) ---

class EntityType(str, Enum):
    INDIVIDUAL = "INDIVIDUAL"
    BUSINESS = "BUSINESS"

class RiskBand(str, Enum):
    LOW = "LOW"
    MEDIUM = "MEDIUM"
    HIGH = "HIGH"

class Disposition(str, Enum):
    AUTO_APPROVE = "AUTO_APPROVE"
    ESCALATE_EDD = "ESCALATE_EDD"
    BLOCK_PENDING_REVIEW = "BLOCK_PENDING_REVIEW"

class CaseStatus(str, Enum):
    CREATED = "CREATED"
    SCREENING = "SCREENING"
    PENDING_HUMAN_REVIEW = "PENDING_HUMAN_REVIEW"
    APPROVED = "APPROVED"
    BLOCKED = "BLOCKED"

class HitVerdict(str, Enum):
    TRUE_MATCH = "TRUE_MATCH"
    FALSE_POSITIVE = "FALSE_POSITIVE"
    UNCERTAIN = "UNCERTAIN"

class HumanDecision(str, Enum):
    CONFIRM = "CONFIRM"
    OVERRIDE = "OVERRIDE"
    REQUEST_INFO = "REQUEST_INFO"

# --- Core Data Models ---

class Application(BaseModel):
    application_id: str
    full_name: str
    date_of_birth: Optional[str] = None
    nationality: str
    country_of_residence: str
    entity_type: EntityType
    occupation: Optional[str] = None
    expected_monthly_activity: Optional[str] = None
    id_number: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None

class ScreeningHit(BaseModel):
    list_type: str
    matched_name: str
    match_score: float
    record_id: str
    attributes: dict

class HitVerdictResult(BaseModel):
    hit: ScreeningHit
    verdict: HitVerdict
    rationale: str
    cited_fields: list[str]

class RiskAssessment(BaseModel):
    score: float
    band: RiskBand
    contributing_factors: list[str]

class CaseCreateRequest(BaseModel):
    application_id: str

class HumanDecisionRequest(BaseModel):
    decision: HumanDecision
    override_disposition: Optional[Disposition] = None
    notes: Optional[str] = None