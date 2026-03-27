"""Pydantic data models for NHS referral triage and routing."""

from enum import Enum
from pydantic import BaseModel, Field


class UrgencyClassification(str, Enum):
    ROUTINE = "Routine"
    URGENT = "Urgent"
    TWO_WEEK_WAIT = "2-Week Wait"


class ExtractedReferralData(BaseModel):
    """Structured data extracted from a GP referral letter."""

    patient_age: str = Field(description="Patient age or age range")
    patient_gender: str = Field(description="Patient gender if stated")
    presenting_symptoms: list[str] = Field(description="List of presenting symptoms")
    symptom_duration: str = Field(description="Duration of symptoms")
    past_medical_history: list[str] = Field(
        default_factory=list, description="Relevant past medical history"
    )
    current_medications: list[str] = Field(
        default_factory=list, description="Current medications"
    )
    red_flags: list[str] = Field(
        default_factory=list,
        description="Clinical red flags identified (e.g., unexplained weight loss, rectal bleeding)",
    )
    investigation_results: list[str] = Field(
        default_factory=list, description="Any investigations already performed and results"
    )
    gp_concerns: str = Field(
        default="", description="GP's specific concerns or reason for referral"
    )


class TriageResult(BaseModel):
    """Output from the Triage Agent."""

    extracted_data: ExtractedReferralData = Field(
        description="Structured data extracted from the referral"
    )
    urgency: UrgencyClassification = Field(
        description="Urgency classification: Routine, Urgent, or 2-Week Wait"
    )
    urgency_reasoning: str = Field(
        description="Clinical reasoning for the urgency classification"
    )
    confidence: float = Field(
        ge=0.0, le=1.0,
        description="Confidence score for the classification (0.0 to 1.0)",
    )
    key_factors: list[str] = Field(
        description="Key clinical factors that influenced the triage decision"
    )


class RoutingResult(BaseModel):
    """Output from the Routing Agent."""

    target_specialty: str = Field(
        description="Recommended specialty department (e.g., Cardiology, Gastroenterology)"
    )
    recommended_pathway: str = Field(
        description="Recommended referral pathway (e.g., Routine Outpatient, Urgent Referral, 2WW Cancer Pathway)"
    )
    priority_level: str = Field(
        description="Priority within the pathway (e.g., High, Medium, Low)"
    )
    triage_summary: str = Field(
        description="Human-readable triage summary suitable for clinical documentation"
    )
    recommended_timeframe: str = Field(
        description="Recommended timeframe for appointment (e.g., Within 14 days, Within 6 weeks)"
    )
    safety_disclaimer: str = Field(
        default=(
            "DISCLAIMER: This is an AI-generated triage suggestion for administrative "
            "routing purposes only. It does NOT constitute a medical diagnosis or clinical "
            "decision. All referral triage decisions must be reviewed and confirmed by a "
            "qualified healthcare professional before any clinical action is taken."
        ),
        description="Mandatory safety disclaimer",
    )
