"""
Applicant Profile Agent - Phase 5

Responsibility:
  Analyze applicant's personal and financial profile.
  Calculate income stability, employment risk, and credit assessment.
  Validate data completeness.

Outputs:
  - Income Stability Score (0-100)
  - Employment Risk Score (0-100)
  - Credit History Summary (text)
  - Completeness Check (validation report)

This is Agent 1 in the system. It processes applicant data and produces the
foundation analysis that downstream agents depend on.
"""

from typing import Any, Dict
from src.utils.constants import (
    INCOME_STABILITY_SCORES,
    INCOME_STABILITY_ADJUSTMENTS,
    EMPLOYMENT_RISK_SCORES,
    EMPLOYMENT_RISK_ADJUSTMENTS,
    REQUIRED_APPLICANT_FIELDS,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ApplicantProfileAgent:
    """
    Analyzes applicant profile and generates assessment metrics.

    This is Agent 1 in the system. It processes applicant data and produces:
      - Income Stability Score: How stable is the applicant's income? (0-100)
      - Employment Risk: How risky is their employment situation? (0-100)
      - Credit History Summary: Text assessment of credit quality
      - Completeness Check: Are all required fields present?

    All calculations use rule-based logic defined in constants.py.
    """

    def __init__(self):
        """Initialize the agent with logger."""
        self.logger = logger

    def process(self, applicant: Dict[str, Any]) -> Dict[str, Any]:
        """
        Main processing method - orchestrates all analysis.

        Receives applicant data and produces comprehensive profile analysis
        by calling individual analysis methods.

        Args:
            applicant: Applicant data dictionary with fields:
              - applicant_id: str (unique identifier)
              - age: int (18-100)
              - income: float (annual USD)
              - employment_type: str (employed/self_employed/unemployed)
              - credit_score: int (300-850)
              - loan_amount: float
              - loan_tenure: int (years)
              - existing_liabilities: float
              - location: str (urban/suburban/rural)

        Returns:
            Dictionary with profile analysis results:
              {
                "income_stability_score": float (0-100),
                "employment_risk": float (0-100),
                "credit_history_summary": str,
                "completeness": {
                  "is_complete": bool,
                  "missing_fields": list,
                  "completeness_score": float (0-100)
                }
              }

        Raises:
            Exception: If processing fails (caught and logged)
        """
        applicant_id = applicant.get("applicant_id", "UNKNOWN")
        self.logger.info(f"Processing applicant: {applicant_id}")

        try:
            # Calculate all metrics
            income_stability_score = self.calculate_income_stability_score(applicant)
            employment_risk = self.calculate_employment_risk(applicant)
            credit_history_summary = self.get_credit_history_summary(applicant)
            completeness = self.check_completeness(applicant)

            # Assemble result
            result = {
                "income_stability_score": income_stability_score,
                "employment_risk": employment_risk,
                "credit_history_summary": credit_history_summary,
                "completeness": completeness,
            }

            self.logger.info(f"Profile analysis complete for {applicant_id}")
            return result

        except Exception as e:
            self.logger.error(f"Error processing applicant {applicant_id}: {str(e)}")
            raise

    @staticmethod
    def calculate_income_stability_score(applicant: Dict[str, Any]) -> float:
        """
        Calculate income stability score (0-100).

        Measures how stable the applicant's income is based on employment type
        and income level.

        Formula:
          1. Base score from employment type (employed: 85, self: 65, unemployed: 10)
          2. Adjust for income level:
             - Income < $30k: -20 points
             - Income > $100k: +5 points
          3. Clamp to 0-100 range

        Args:
            applicant: Applicant data dictionary

        Returns:
            Score between 0 and 100 (higher = more stable)
        """
        employment_type = applicant.get("employment_type", "").lower()
        income = applicant.get("income", 0)

        # Get base score from employment type
        base_score = INCOME_STABILITY_SCORES.get(employment_type, 50)

        # Adjust for income level
        if income < INCOME_STABILITY_ADJUSTMENTS["low_income_threshold"]:
            base_score += INCOME_STABILITY_ADJUSTMENTS["low_income_penalty"]
        elif income > INCOME_STABILITY_ADJUSTMENTS["high_income_threshold"]:
            base_score += INCOME_STABILITY_ADJUSTMENTS["high_income_bonus"]

        # Clamp to 0-100
        score = max(0, min(100, base_score))
        logger.debug(
            f"Income stability: type={employment_type}, income={income}, score={score}"
        )
        return float(score)

    @staticmethod
    def calculate_employment_risk(applicant: Dict[str, Any]) -> float:
        """
        Calculate employment risk score (0-100).

        Measures how risky the applicant's employment situation is.
        Higher score = higher risk.

        Formula:
          1. Base risk from employment type (employed: 25, self: 45, unemployed: 85)
          2. Adjust for age:
             - Age < 25: +10 points (young workers = job hopping risk)
             - Age > 60: +15 points (senior workers = retirement risk)
          3. Clamp to 0-100 range

        Args:
            applicant: Applicant data dictionary

        Returns:
            Score between 0 and 100 (higher = more risky)
        """
        employment_type = applicant.get("employment_type", "").lower()
        age = applicant.get("age", 35)

        # Get base risk from employment type
        base_risk = EMPLOYMENT_RISK_SCORES.get(employment_type, 50)

        # Adjust for age
        if age < EMPLOYMENT_RISK_ADJUSTMENTS["young_age_threshold"]:
            base_risk += EMPLOYMENT_RISK_ADJUSTMENTS["young_age_penalty"]
        elif age > EMPLOYMENT_RISK_ADJUSTMENTS["senior_age_threshold"]:
            base_risk += EMPLOYMENT_RISK_ADJUSTMENTS["senior_age_penalty"]

        # Clamp to 0-100
        risk = max(0, min(100, base_risk))
        logger.debug(
            f"Employment risk: type={employment_type}, age={age}, risk={risk}"
        )
        return float(risk)

    @staticmethod
    def get_credit_history_summary(applicant: Dict[str, Any]) -> str:
        """
        Generate credit history summary based on credit score.

        Maps credit score to human-readable assessment of credit quality.

        Classification:
          - 750+: "Excellent credit history. Minimal default risk."
          - 700-749: "Good credit history. Low default risk."
          - 650-699: "Fair credit history. Moderate default risk."
          - < 650: "Poor credit history. High default risk."

        Args:
            applicant: Applicant data dictionary

        Returns:
            Text summary of credit history with score and risk assessment
        """
        credit_score = applicant.get("credit_score", 0)

        # Determine classification
        if credit_score >= 750:
            summary = f"Excellent credit history ({credit_score}/850). Minimal default risk."
        elif credit_score >= 700:
            summary = f"Good credit history ({credit_score}/850). Low default risk."
        elif credit_score >= 650:
            summary = f"Fair credit history ({credit_score}/850). Moderate default risk."
        else:
            summary = f"Poor credit history ({credit_score}/850). High default risk."

        logger.debug(f"Credit summary: score={credit_score}, summary={summary}")
        return summary

    @staticmethod
    def check_completeness(applicant: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if all required fields are present in applicant data.

        Validates that the applicant data has all necessary information
        for downstream processing.

        Required fields (from constants.py):
          - applicant_id, age, income, employment_type, credit_score
          - loan_amount, loan_tenure, existing_liabilities, location

        Args:
            applicant: Applicant data dictionary

        Returns:
            Dictionary with:
              - is_complete: bool (True if all fields present)
              - missing_fields: list of missing field names
              - completeness_score: 0-100 percentage (100 means complete)
        """
        # Find missing fields
        missing_fields = [f for f in REQUIRED_APPLICANT_FIELDS if f not in applicant]
        is_complete = len(missing_fields) == 0

        # Calculate completeness percentage
        completeness_score = (
            (len(REQUIRED_APPLICANT_FIELDS) - len(missing_fields))
            / len(REQUIRED_APPLICANT_FIELDS)
        ) * 100

        result = {
            "is_complete": is_complete,
            "missing_fields": missing_fields,
            "completeness_score": completeness_score,
        }

        logger.debug(f"Completeness check: {result}")
        return result


def create_applicant_profile_agent() -> ApplicantProfileAgent:
    """
    Factory function to create an ApplicantProfileAgent instance.

    This pattern allows for future dependency injection if needed.

    Returns:
        ApplicantProfileAgent instance
    """
    return ApplicantProfileAgent()
