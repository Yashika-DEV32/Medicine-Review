
import re
from typing import Optional

from pydantic import BaseModel, Field, field_validator


# ==========================================
# SIMPLE STRING VALIDATION
# ==========================================

def validate_text(value, min_length=10, max_length=10000):

    if not isinstance(value, str):
        raise ValueError("Input must be text.")

    value = value.strip()

    if not value:
        raise ValueError("Input cannot be empty.")

    if len(value) < min_length:
        raise ValueError(
            f"Please enter at least {min_length} characters."
        )

    if len(value) > max_length:
        raise ValueError(
            f"Text cannot exceed {max_length} characters."
        )

    if not re.search(r"[A-Za-z]", value):
        raise ValueError(
            "Input must contain alphabetic characters."
        )

    return value


# ==========================================
# OPTIONAL MEDICAL FIELD VALIDATION
# ==========================================

def validate_optional_medical_field(value, field_name):

    if value is None:
        return None

    value = value.strip()

    if not value:
        return None

    if not re.search(r"[A-Za-z]", value):
        raise ValueError(
            f"{field_name} must contain letters."
        )

    if len(value) > 255:
        raise ValueError(
            f"{field_name} cannot exceed 255 characters."
        )

    return value


# ==========================================
# REVIEW TEXT VALIDATION
# ==========================================

def validate_review_text(value):

    return validate_text(
        value,
        min_length=10,
        max_length=10000
    )


# ==========================================
# PDF TEXT VALIDATION
# ==========================================

def validate_pdf_text(value):

    return validate_text(
        value,
        min_length=30,
        max_length=50000
    )


# ==========================================
# ASSESSMENT NOTES VALIDATION
# ==========================================

def validate_assessment_notes(value):

    if value is None:
        return None

    value = value.strip()

    if not value:
        return None

    if len(value) < 5:
        raise ValueError(
            "Assessment notes must contain at least 5 characters."
        )

    if len(value) > 2000:
        raise ValueError(
            "Assessment notes cannot exceed 2000 characters."
        )

    if not re.search(r"[A-Za-z]", value):
        raise ValueError(
            "Assessment notes must contain alphabetic characters."
        )

    return value


# ==========================================
# CREATE REVIEW INPUT
# ==========================================

class ReviewInput(BaseModel):

    disease: Optional[str] = Field(
        default=None,
        max_length=255
    )

    medicine: Optional[str] = Field(
        default=None,
        max_length=255
    )

    review: str = Field(
        min_length=10,
        max_length=10000
    )

    @field_validator("disease")
    @classmethod
    def validate_disease(cls, value):

        return validate_optional_medical_field(
            value, "Condition"
        )

    @field_validator("medicine")
    @classmethod
    def validate_medicine(cls, value):

        return validate_optional_medical_field(
            value, "Medicine"
        )

    @field_validator("review")
    @classmethod
    def validate_review(cls, value):

        return validate_review_text(value)


# ==========================================
# FULL UPDATE REVIEW INPUT
# ==========================================

class UpdateReview(BaseModel):

    disease: Optional[str] = Field(
        default=None,
        max_length=255
    )

    medicine: Optional[str] = Field(
        default=None,
        max_length=255
    )

    review: str = Field(
        min_length=10,
        max_length=10000
    )

    @field_validator("disease")
    @classmethod
    def validate_disease(cls, value):

        return validate_optional_medical_field(
            value, "Condition"
        )

    @field_validator("medicine")
    @classmethod
    def validate_medicine(cls, value):

        return validate_optional_medical_field(
            value, "Medicine"
        )

    @field_validator("review")
    @classmethod
    def validate_review(cls, value):

        return validate_review_text(value)


# ==========================================
# PARTIAL UPDATE REVIEW INPUT
# ==========================================

class UpdatePatchReview(BaseModel):

    disease: Optional[str] = Field(
        default=None,
        max_length=255
    )

    medicine: Optional[str] = Field(
        default=None,
        max_length=255
    )

    review: Optional[str] = Field(
        default=None,
        min_length=10,
        max_length=10000
    )

    @field_validator("disease")
    @classmethod
    def validate_disease(cls, value):

        return validate_optional_medical_field(
            value, "Condition"
        )

    @field_validator("medicine")
    @classmethod
    def validate_medicine(cls, value):

        return validate_optional_medical_field(
            value, "Medicine"
        )

    @field_validator("review")
    @classmethod
    def validate_review(cls, value):

        if value is None:
            return None

        return validate_review_text(value)


# ==========================================
# PREDICTION RESPONSE
# ==========================================

class PredictionResponse(BaseModel):

    review_id: int
    disease: Optional[str] = None
    medicine: Optional[str] = None
    cleaned_review: str
    prediction: str
    status: str


# ==========================================
# HUMAN SAFETY REVIEWER ASSESSMENT
# ==========================================

class HumanAssessmentInput(BaseModel):

    human_assessment: str = Field(
        min_length=1,
        max_length=100
    )

    assessment_notes: Optional[str] = Field(
        default=None,
        max_length=2000
    )

    @field_validator("human_assessment")
    @classmethod
    def validate_human_assessment(cls, value):

        value = value.strip()

        if not value:
            raise ValueError(
                "Human assessment cannot be empty."
            )

        return value

    @field_validator("assessment_notes")
    @classmethod
    def validate_notes(cls, value):

        return validate_assessment_notes(value)
