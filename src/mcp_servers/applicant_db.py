"""
MCP Server: ApplicantDB
Purpose: Provides applicant profile data and analysis tools.

This server acts as a data interface for the Applicant Profile Agent.
Agents call this server to:
1. Fetch applicant basic information
2. Calculate income stability score
3. Assess employment risk
4. Summarize credit history
5. Check application completeness
"""

from typing import Any, Dict
from src.utils.logger import get_logger
from src.utils.data_loader import get_applicant_by_id

logger = get_logger(__name__)

class ApplicantDBServer:
    """
    MCP Server providing applicant profile analysis.
    """

    @staticmethod
    def get_applicant_profile(applicant_id: str) -> Dict[str, Any]:
        """
        Retrieve basic applicant profile.

        Args:
            applicant_id: Unique applicant ID

        Returns:
            Applicant profile data
        """
        applicant = get_applicant_by_id(applicant_id)
        if not applicant:
            return {"error": f"Applicant {applicant_id} not found"}

        logger.info(f"Retrieved profile for {applicant_id}")
        return applicant

    @staticmethod
    def calculate_income_stability_score(applicant: Dict[str, Any]) -> float:
        """
        Calculate income stability score (0-100).

        Rules:
        - Employed: 80-90 points (stable)
        - Self-employed: 60-70 points (less stable)
        - Unemployed: 0-20 points (unstable)
        - Plus adjustment based on income level

        Args:
            applicant: Applicant data dictionary

        Returns:
            Income stability score (0-100)
        """
        employment_type = applicant.get("employment_type", "").lower()
        income = applicant.get("income", 0)

        # Base score by employment type
        if employment_type == "employed":
            base_score = 85
        elif employment_type == "self_employed":
            base_score = 65
        elif employment_type == "unemployed":
            base_score = 10
        else:
            base_score = 50

        # Adjust based on income threshold (minimum viable income)
        min_income_threshold = 30000
        if income < min_income_threshold:
            base_score -= 20
        elif income > 100000:
            base_score += 5

        # Clamp to 0-100
        score = max(0, min(100, base_score))
        logger.info(f"Income stability score: {score} (type: {employment_type}, income: {income})")
        return score

    @staticmethod
    def calculate_employment_risk(applicant: Dict[str, Any]) -> float:
        """
        Calculate employment risk score (0-100, where 100 is highest risk).

        Rules:
        - Employed: Low risk (20-30)
        - Self-employed: Medium risk (40-50)
        - Unemployed: High risk (80-90)
        - Adjust based on age (older = slightly more risk)

        Args:
            applicant: Applicant data dictionary

        Returns:
            Employment risk score (0-100)
        """
        employment_type = applicant.get("employment_type", "").lower()
        age = applicant.get("age", 35)

        # Base risk by employment type
        if employment_type == "employed":
            base_risk = 25
        elif employment_type == "self_employed":
            base_risk = 45
        elif employment_type == "unemployed":
            base_risk = 85
        else:
            base_risk = 50

        # Age adjustment: very young or very old = more risk
        if age < 25:
            base_risk += 10
        elif age > 60:
            base_risk += 15

        risk = max(0, min(100, base_risk))
        logger.info(f"Employment risk: {risk} (type: {employment_type}, age: {age})")
        return risk

    @staticmethod
    def get_credit_history_summary(applicant: Dict[str, Any]) -> str:
        """
        Generate credit history summary based on credit score.

        Rules:
        - 750+: Excellent credit
        - 700-749: Good credit
        - 650-699: Fair credit
        - < 650: Poor credit

        Args:
            applicant: Applicant data dictionary

        Returns:
            Credit history summary text
        """
        credit_score = applicant.get("credit_score", 0)

        if credit_score >= 750:
            summary = f"Excellent credit history ({credit_score}/850). Minimal default risk."
        elif credit_score >= 700:
            summary = f"Good credit history ({credit_score}/850). Low default risk."
        elif credit_score >= 650:
            summary = f"Fair credit history ({credit_score}/850). Moderate default risk."
        else:
            summary = f"Poor credit history ({credit_score}/850). High default risk."

        logger.info(f"Credit summary: {summary}")
        return summary

    @staticmethod
    def check_completeness(applicant: Dict[str, Any]) -> Dict[str, Any]:
        """
        Check if all required fields are present.

        Args:
            applicant: Applicant data dictionary

        Returns:
            Completeness check result with missing fields
        """
        required_fields = [
            "applicant_id", "age", "income", "employment_type",
            "credit_score", "loan_amount", "loan_tenure",
            "existing_liabilities", "location", "timestamp"
        ]

        missing_fields = [field for field in required_fields if field not in applicant]
        is_complete = len(missing_fields) == 0

        result = {
            "is_complete": is_complete,
            "missing_fields": missing_fields,
            "completeness_score": ((len(required_fields) - len(missing_fields)) / len(required_fields)) * 100
        }

        logger.info(f"Completeness check: {result}")
        return result


def create_applicant_db_server() -> ApplicantDBServer:
    """Factory function to create ApplicantDBServer instance."""
    return ApplicantDBServer()
