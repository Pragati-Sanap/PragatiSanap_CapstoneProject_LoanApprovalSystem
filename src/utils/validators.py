"""
Validation utilities for the loan approval system.

Validates applicant data and ensures all required fields are present with valid values.
"""

from typing import Dict, Any, List, Tuple
from src.utils.constants import (
    REQUIRED_APPLICANT_FIELDS,
    VALID_EMPLOYMENT_TYPES,
    VALID_LOCATIONS,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


def validate_applicant_data(applicant: Dict[str, Any]) -> Tuple[bool, List[str]]:
    """
    Validate applicant data for completeness and correctness.

    Args:
        applicant: Applicant data dictionary

    Returns:
        Tuple of (is_valid, error_list)
    """
    errors = []

    # Check required fields
    for field in REQUIRED_APPLICANT_FIELDS:
        if field not in applicant:
            errors.append(f"Missing required field: {field}")

    if errors:
        logger.warning(f"Applicant validation failed: {errors}")
        return False, errors

    # Validate data types and values
    try:
        # Age validation
        age = applicant.get("age")
        if not isinstance(age, int) or age < 18 or age > 100:
            errors.append(f"Invalid age: {age}. Must be between 18 and 100.")

        # Income validation
        income = applicant.get("income")
        if not isinstance(income, (int, float)) or income < 0:
            errors.append(f"Invalid income: {income}. Must be non-negative.")

        # Employment type validation
        employment_type = applicant.get("employment_type", "").lower()
        if employment_type not in VALID_EMPLOYMENT_TYPES:
            errors.append(
                f"Invalid employment type: {employment_type}. "
                f"Must be one of: {VALID_EMPLOYMENT_TYPES}"
            )

        # Credit score validation (US standard: 300-850)
        credit_score = applicant.get("credit_score")
        if not isinstance(credit_score, int) or credit_score < 300 or credit_score > 850:
            errors.append(f"Invalid credit score: {credit_score}. Must be between 300 and 850.")

        # Loan amount validation
        loan_amount = applicant.get("loan_amount")
        if not isinstance(loan_amount, (int, float)) or loan_amount <= 0:
            errors.append(f"Invalid loan amount: {loan_amount}. Must be positive.")

        # Loan tenure validation
        loan_tenure = applicant.get("loan_tenure")
        if not isinstance(loan_tenure, int) or loan_tenure < 1 or loan_tenure > 30:
            errors.append(f"Invalid loan tenure: {loan_tenure}. Must be between 1 and 30 years.")

        # Existing liabilities validation
        liabilities = applicant.get("existing_liabilities")
        if not isinstance(liabilities, (int, float)) or liabilities < 0:
            errors.append(f"Invalid existing liabilities: {liabilities}. Must be non-negative.")

        # Location validation
        location = applicant.get("location", "").lower()
        if location not in VALID_LOCATIONS:
            errors.append(
                f"Invalid location: {location}. "
                f"Must be one of: {VALID_LOCATIONS}"
            )

    except (TypeError, ValueError) as e:
        errors.append(f"Data type error: {str(e)}")

    if errors:
        logger.warning(f"Applicant validation failed: {errors}")
        return False, errors

    logger.info(f"Applicant {applicant.get('applicant_id')} validated successfully")
    return True, []


def get_missing_fields(applicant: Dict[str, Any]) -> List[str]:
    """
    Get list of missing required fields.

    Args:
        applicant: Applicant data dictionary

    Returns:
        List of missing field names
    """
    return [field for field in REQUIRED_APPLICANT_FIELDS if field not in applicant]


def validate_score_range(score: float, min_val: float = 0, max_val: float = 100) -> bool:
    """
    Validate that a score is within the expected range.

    Args:
        score: Score value
        min_val: Minimum acceptable value
        max_val: Maximum acceptable value

    Returns:
        True if score is in range, False otherwise
    """
    return min_val <= score <= max_val


def validate_percentage(value: float) -> bool:
    """
    Validate that a value is a valid percentage (0-100 or 0-1).

    Args:
        value: Value to validate

    Returns:
        True if value is valid percentage, False otherwise
    """
    return 0 <= value <= 100 or 0 <= value <= 1
