"""
MCP Server: RiskRulesDB
Purpose: Financial risk analysis and calculation tools.

This server provides risk assessment methods for the Financial Risk Analysis Agent.
It calculates:
1. Debt-to-Income ratio
2. Credit score risk level
3. Loan amount risk
4. Anomaly detection
5. Detailed reasoning for each calculation
"""

from typing import Any, Dict, List
from src.utils.logger import get_logger

logger = get_logger(__name__)

class RiskRulesDBServer:
    """
    MCP Server providing financial risk analysis.
    """

    # Configuration thresholds (can be modified for live testing)
    DTI_THRESHOLD_SAFE = 0.35
    DTI_THRESHOLD_CAUTION = 0.50
    CREDIT_SCORE_EXCELLENT = 750
    CREDIT_SCORE_GOOD = 700
    CREDIT_SCORE_FAIR = 650
    LOAN_TO_INCOME_RATIO_MAX = 5.0

    @staticmethod
    def calculate_debt_to_income_ratio(applicant: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate Debt-to-Income (DTI) ratio.

        Formula: (Total Monthly Liabilities) / (Gross Monthly Income)

        Args:
            applicant: Applicant data dictionary

        Returns:
            DTI calculation with risk assessment
        """
        annual_income = applicant.get("income", 0)
        existing_liabilities = applicant.get("existing_liabilities", 0)
        loan_amount = applicant.get("loan_amount", 0)
        loan_tenure_years = applicant.get("loan_tenure", 1)

        # Convert to monthly
        monthly_income = annual_income / 12
        monthly_liability_existing = existing_liabilities / 12  # Simplified
        monthly_loan_payment = (loan_amount / loan_tenure_years) / 12

        total_monthly_liabilities = monthly_liability_existing + monthly_loan_payment

        if monthly_income == 0:
            dti_ratio = 999  # Invalid
            risk_level = "CRITICAL"
        else:
            dti_ratio = total_monthly_liabilities / monthly_income

        # Assess risk based on DTI
        if dti_ratio <= RiskRulesDBServer.DTI_THRESHOLD_SAFE:
            risk_level = "LOW"
            risk_score = 20
        elif dti_ratio <= RiskRulesDBServer.DTI_THRESHOLD_CAUTION:
            risk_level = "MEDIUM"
            risk_score = 50
        else:
            risk_level = "HIGH"
            risk_score = 80

        result = {
            "dti_ratio": round(dti_ratio, 3),
            "monthly_income": round(monthly_income, 2),
            "monthly_liabilities": round(total_monthly_liabilities, 2),
            "risk_level": risk_level,
            "risk_score": risk_score,
            "reasoning": f"DTI of {dti_ratio:.2%} is {risk_level}. (Liabilities: ${total_monthly_liabilities:.2f}/month, Income: ${monthly_income:.2f}/month)"
        }

        logger.info(f"DTI calculation: {result}")
        return result

    @staticmethod
    def calculate_credit_score_risk(applicant: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate credit score risk level.

        Risk mapping:
        - 750+: Excellent (5% risk)
        - 700-749: Good (15% risk)
        - 650-699: Fair (40% risk)
        - < 650: Poor (75% risk)

        Args:
            applicant: Applicant data dictionary

        Returns:
            Credit score risk assessment
        """
        credit_score = applicant.get("credit_score", 0)

        if credit_score >= RiskRulesDBServer.CREDIT_SCORE_EXCELLENT:
            risk_level = "LOW"
            risk_score = 10
            reasoning = f"Score of {credit_score} is excellent. Very low default risk."
        elif credit_score >= RiskRulesDBServer.CREDIT_SCORE_GOOD:
            risk_level = "LOW_MEDIUM"
            risk_score = 25
            reasoning = f"Score of {credit_score} is good. Low default risk."
        elif credit_score >= RiskRulesDBServer.CREDIT_SCORE_FAIR:
            risk_level = "MEDIUM"
            risk_score = 50
            reasoning = f"Score of {credit_score} is fair. Moderate default risk."
        else:
            risk_level = "HIGH"
            risk_score = 75
            reasoning = f"Score of {credit_score} is poor. High default risk."

        result = {
            "credit_score": credit_score,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "reasoning": reasoning
        }

        logger.info(f"Credit risk: {result}")
        return result

    @staticmethod
    def calculate_loan_amount_risk(applicant: Dict[str, Any]) -> Dict[str, Any]:
        """
        Calculate risk based on loan amount vs income.

        Rules:
        - Loan < 3x annual income: LOW
        - Loan 3-5x annual income: MEDIUM
        - Loan > 5x annual income: HIGH

        Args:
            applicant: Applicant data dictionary

        Returns:
            Loan amount risk assessment
        """
        loan_amount = applicant.get("loan_amount", 0)
        annual_income = applicant.get("income", 1)

        if annual_income == 0:
            ratio = 999
            risk_level = "CRITICAL"
            risk_score = 99
        else:
            ratio = loan_amount / annual_income

            if ratio < 3:
                risk_level = "LOW"
                risk_score = 20
            elif ratio < 5:
                risk_level = "MEDIUM"
                risk_score = 50
            else:
                risk_level = "HIGH"
                risk_score = 80

        result = {
            "loan_to_income_ratio": round(ratio, 2),
            "loan_amount": loan_amount,
            "annual_income": annual_income,
            "risk_level": risk_level,
            "risk_score": risk_score,
            "reasoning": f"Loan amount is {ratio:.1f}x annual income ({risk_level} risk)."
        }

        logger.info(f"Loan amount risk: {result}")
        return result

    @staticmethod
    def detect_anomalies(applicant: Dict[str, Any]) -> Dict[str, Any]:
        """
        Detect unusual patterns or red flags.

        Anomalies checked:
        1. Very high DTI
        2. Very young applicant with large loan
        3. Unemployed with large loan request
        4. Multiple red flag combinations

        Args:
            applicant: Applicant data dictionary

        Returns:
            Anomaly detection result
        """
        anomalies: List[str] = []
        anomaly_score = 0

        # Check 1: Age-based anomalies
        age = applicant.get("age", 35)
        if age < 22:
            anomalies.append("Very young applicant")
            anomaly_score += 10

        # Check 2: Employment-based anomalies
        employment_type = applicant.get("employment_type", "").lower()
        if employment_type == "unemployed":
            anomalies.append("Unemployed applicant requesting loan")
            anomaly_score += 30

        # Check 3: Loan-to-income anomaly
        loan_amount = applicant.get("loan_amount", 0)
        income = applicant.get("income", 1)
        if income > 0 and (loan_amount / income) > 7:
            anomalies.append("Loan amount extremely high relative to income")
            anomaly_score += 25

        # Check 4: Credit-DTI combination
        credit_score = applicant.get("credit_score", 700)
        existing_liab = applicant.get("existing_liabilities", 0)
        if credit_score < 600 and existing_liab > income:
            anomalies.append("Poor credit combined with high existing debt")
            anomaly_score += 20

        result = {
            "anomalies_detected": anomalies,
            "anomaly_count": len(anomalies),
            "anomaly_risk_score": min(anomaly_score, 100),
            "has_anomalies": len(anomalies) > 0,
            "reasoning": f"Found {len(anomalies)} anomalies: {', '.join(anomalies) if anomalies else 'None detected'}"
        }

        logger.info(f"Anomaly detection: {result}")
        return result

    @staticmethod
    def generate_risk_summary(applicant: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate comprehensive risk analysis summary.

        Combines all risk factors into one report.

        Args:
            applicant: Applicant data dictionary

        Returns:
            Complete risk analysis
        """
        dti = RiskRulesDBServer.calculate_debt_to_income_ratio(applicant)
        credit_risk = RiskRulesDBServer.calculate_credit_score_risk(applicant)
        loan_risk = RiskRulesDBServer.calculate_loan_amount_risk(applicant)
        anomalies = RiskRulesDBServer.detect_anomalies(applicant)

        # Weighted composite risk score
        composite_risk = (
            dti["risk_score"] * 0.35 +
            credit_risk["risk_score"] * 0.25 +
            loan_risk["risk_score"] * 0.25 +
            anomalies["anomaly_risk_score"] * 0.15
        )

        result = {
            "dti_analysis": dti,
            "credit_risk": credit_risk,
            "loan_risk": loan_risk,
            "anomalies": anomalies,
            "overall_risk_score": round(composite_risk, 2),
            "overall_risk_level": "HIGH" if composite_risk > 65 else "MEDIUM" if composite_risk > 40 else "LOW",
            "recommendation": "REJECT" if composite_risk > 75 else "REVIEW" if composite_risk > 50 else "APPROVE"
        }

        logger.info(f"Risk summary - Overall score: {composite_risk:.2f}, Level: {result['overall_risk_level']}")
        return result


def create_risk_rules_server() -> RiskRulesDBServer:
    """Factory function to create RiskRulesDBServer instance."""
    return RiskRulesDBServer()
