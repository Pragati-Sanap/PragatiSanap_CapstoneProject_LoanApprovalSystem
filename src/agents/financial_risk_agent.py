"""
Financial Risk Analysis Agent - Phase 6

Responsibility:
  Analyze applicant's financial risk based on debt, credit, and loan metrics.
  Detect financial anomalies and red flags.
  Provide financial reasoning for decision-making.

Inputs:
  - Applicant data (income, liabilities, loan details, credit score)
  - Profile analysis from Agent 1 (optional, for context)

Outputs:
  - Debt-to-Income Ratio (decimal, 0.0-1.0+)
  - Credit Risk Score (0-100)
  - Loan Risk Score (0-100)
  - Anomalies (list of red flags detected)
  - Reasoning (explanation of findings)
"""

from typing import Any, Dict, List
from src.utils.constants import (
    DTI_THRESHOLDS,
    DTI_RISK_MAPPING,
    CREDIT_RISK_MAPPING,
    LOAN_RISK_WEIGHTS,
    TENURE_RISK_FACTORS,
    ANOMALY_RULES,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class FinancialRiskAgent:
    """
    Analyzes financial risk and detects anomalies.

    This is Agent 2 in the system. It processes applicant data to produce:
      - Debt-to-Income Ratio: Percentage of income going to debt
      - Credit Risk Score: Risk based on credit history
      - Loan Risk Score: Combined financial risk metric
      - Anomalies: Red flags or unusual patterns
      - Reasoning: Explanation of findings
    """

    def __init__(self):
        """Initialize the agent with logger."""
        self.logger = logger

    def process(
        self,
        applicant: Dict[str, Any],
        profile_analysis: Dict[str, Any] = None
    ) -> Dict[str, Any]:
        """
        Main processing method - orchestrates all financial analysis.

        Args:
            applicant: Applicant data dictionary with fields:
              - income: float (annual USD)
              - existing_liabilities: float (outstanding debt)
              - loan_amount: float (requested loan amount)
              - loan_tenure: int (years)
              - credit_score: int (300-850)

            profile_analysis: Optional output from Agent 1 for context

        Returns:
            Dictionary with financial risk analysis results:
              {
                "debt_to_income_ratio": float,
                "credit_risk_score": float (0-100),
                "loan_risk_score": float (0-100),
                "anomalies": list of strings,
                "reasoning": str
              }
        """
        applicant_id = applicant.get("applicant_id", "UNKNOWN")
        self.logger.info(f"Financial analysis for applicant: {applicant_id}")

        try:
            # Calculate all financial metrics
            dti_ratio = self.calculate_debt_to_income(applicant)
            credit_risk_score = self.calculate_credit_risk_score(applicant)
            loan_risk_score = self.calculate_loan_risk_score(
                applicant, dti_ratio, credit_risk_score
            )
            anomalies = self.detect_anomalies(
                applicant, dti_ratio, credit_risk_score
            )
            reasoning = self.generate_reasoning(
                dti_ratio, credit_risk_score, loan_risk_score, anomalies
            )

            # Assemble result
            result = {
                "debt_to_income_ratio": dti_ratio,
                "credit_risk_score": credit_risk_score,
                "loan_risk_score": loan_risk_score,
                "anomalies": anomalies,
                "reasoning": reasoning,
            }

            self.logger.info(f"Financial analysis complete for {applicant_id}")
            return result

        except Exception as e:
            self.logger.error(f"Error in financial analysis for {applicant_id}: {str(e)}")
            raise

    @staticmethod
    def calculate_debt_to_income(applicant: Dict[str, Any]) -> float:
        """
        Calculate Debt-to-Income (DTI) ratio.

        Formula:
          DTI = Existing Liabilities / Annual Income

        Returns:
          Decimal ratio (0.33 = 33%)

        Example:
          - $25,000 liabilities / $75,000 income = 0.33 (33% DTI)
          - Means 33% of annual income goes to existing debt

        Args:
            applicant: Applicant data dictionary

        Returns:
            DTI as decimal ratio
        """
        income = applicant.get("income", 1)  # Avoid division by zero
        existing_liabilities = applicant.get("existing_liabilities", 0)

        if income <= 0:
            logger.warning(f"Invalid income: {income}, using 1 to avoid division by zero")
            income = 1

        dti = existing_liabilities / income

        logger.debug(
            f"DTI: liabilities={existing_liabilities}, income={income}, ratio={dti:.2f}"
        )
        return float(dti)

    @staticmethod
    def calculate_credit_risk_score(applicant: Dict[str, Any]) -> float:
        """
        Calculate credit risk score (0-100).

        Maps credit score to risk (inverse relationship):
          - Higher credit score = Lower risk
          - Lower credit score = Higher risk

        Mapping:
          - 750+: 10 risk (excellent)
          - 700-749: 25 risk (good)
          - 650-699: 50 risk (fair)
          - < 650: 80 risk (poor)

        Args:
            applicant: Applicant data dictionary

        Returns:
            Risk score 0-100 (higher = more risky)
        """
        credit_score = applicant.get("credit_score", 0)

        # Find appropriate risk mapping
        risk_score = 80  # Default to high risk
        for threshold in sorted(CREDIT_RISK_MAPPING.keys(), reverse=True):
            if credit_score >= threshold:
                risk_score = CREDIT_RISK_MAPPING[threshold]
                break

        logger.debug(f"Credit risk: score={credit_score}, risk={risk_score}")
        return float(risk_score)

    @staticmethod
    def calculate_loan_risk_score(
        applicant: Dict[str, Any],
        dti_ratio: float,
        credit_risk_score: float
    ) -> float:
        """
        Calculate overall loan risk score (0-100).

        Combines three weighted factors:
          1. DTI Risk (40% weight): How leveraged is the applicant?
          2. Credit Risk (35% weight): What's their payment history?
          3. Tenure Risk (25% weight): How long is the loan?

        Formula:
          Loan Risk = (DTI Risk × 0.40) + (Credit Risk × 0.35) + (Tenure Risk × 0.25)

        Args:
            applicant: Applicant data dictionary
            dti_ratio: Debt-to-Income ratio (from calculate_debt_to_income)
            credit_risk_score: Credit risk (from calculate_credit_risk_score)

        Returns:
            Combined loan risk score 0-100
        """
        # Calculate DTI Risk component (classified by thresholds)
        dti_risk = DTI_RISK_MAPPING["high"]  # Default to high
        if dti_ratio < DTI_THRESHOLDS["low"]:
            dti_risk = DTI_RISK_MAPPING["low"]
        elif dti_ratio < DTI_THRESHOLDS["medium"]:
            dti_risk = DTI_RISK_MAPPING["medium"]

        # Credit risk already calculated
        credit_risk = credit_risk_score

        # Calculate Tenure Risk component
        tenure = applicant.get("loan_tenure", 5)
        tenure_multiplier = TENURE_RISK_FACTORS.get(tenure, 1.0)

        # Base tenure risk
        base_tenure_risk = 50  # Medium baseline
        tenure_risk = base_tenure_risk * tenure_multiplier
        tenure_risk = max(0, min(100, tenure_risk))  # Clamp to 0-100

        # Weighted combination
        loan_risk = (
            dti_risk * LOAN_RISK_WEIGHTS["dti_risk"]
            + credit_risk * LOAN_RISK_WEIGHTS["credit_risk"]
            + tenure_risk * LOAN_RISK_WEIGHTS["tenure_risk"]
        )

        # Clamp to 0-100
        loan_risk = max(0, min(100, loan_risk))

        logger.debug(
            f"Loan risk: dti_risk={dti_risk:.0f}, credit_risk={credit_risk:.0f}, "
            f"tenure_risk={tenure_risk:.0f}, final={loan_risk:.0f}"
        )
        return float(loan_risk)

    @staticmethod
    def detect_anomalies(
        applicant: Dict[str, Any],
        dti_ratio: float,
        credit_risk_score: float
    ) -> List[str]:
        """
        Detect financial anomalies and red flags.

        Looks for unusual patterns that warrant attention.

        Red Flags:
          - Loan > 5x annual income (over-borrowing)
          - DTI > 0.60 (already over-leveraged)
          - Credit score < 600 (poor credit)

        Args:
            applicant: Applicant data dictionary
            dti_ratio: Debt-to-Income ratio
            credit_risk_score: Credit risk score

        Returns:
            List of anomaly strings detected
        """
        anomalies = []

        income = applicant.get("income", 1)
        loan_amount = applicant.get("loan_amount", 0)
        credit_score = applicant.get("credit_score", 0)

        # Check loan-to-income ratio
        if income > 0:
            loan_to_income = loan_amount / income
            if loan_to_income > ANOMALY_RULES["loan_to_income_ratio"]:
                anomalies.append(
                    f"ANOMALY: Loan amount (${loan_amount:,}) is {loan_to_income:.1f}x annual income "
                    f"(${income:,}). Exceeds 5x threshold."
                )

        # Check if already over-leveraged
        if dti_ratio > ANOMALY_RULES["dti_threshold"]:
            anomalies.append(
                f"ANOMALY: Debt-to-Income ratio ({dti_ratio:.1%}) exceeds 60% threshold. "
                f"Applicant is already heavily leveraged."
            )

        # Check for poor credit
        if credit_score < ANOMALY_RULES["low_credit_score"]:
            anomalies.append(
                f"ANOMALY: Credit score ({credit_score}) is below 600. "
                f"Poor credit history with high default risk."
            )

        logger.debug(f"Anomalies detected: {len(anomalies)} flags")
        return anomalies

    @staticmethod
    def generate_reasoning(
        dti_ratio: float,
        credit_risk_score: float,
        loan_risk_score: float,
        anomalies: List[str]
    ) -> str:
        """
        Generate natural language reasoning for the analysis.

        Produces human-readable explanation of financial findings.

        Args:
            dti_ratio: Debt-to-Income ratio
            credit_risk_score: Credit risk score (0-100)
            loan_risk_score: Loan risk score (0-100)
            anomalies: List of detected anomalies

        Returns:
            Natural language explanation of findings
        """
        # Classify DTI
        if dti_ratio < 0.30:
            dti_text = "low"
            dti_detail = f"at {dti_ratio:.1%} (excellent, under 30% threshold)"
        elif dti_ratio < 0.50:
            dti_text = "moderate"
            dti_detail = f"at {dti_ratio:.1%} (acceptable, 30-50% range)"
        else:
            dti_text = "high"
            dti_detail = f"at {dti_ratio:.1%} (concerning, over 50% threshold)"

        # Classify credit risk
        if credit_risk_score < 25:
            credit_text = "low"
        elif credit_risk_score < 50:
            credit_text = "moderate"
        else:
            credit_text = "high"

        # Classify loan risk
        if loan_risk_score < 30:
            loan_text = "low"
        elif loan_risk_score < 60:
            loan_text = "moderate"
        else:
            loan_text = "high"

        # Build reasoning
        reasoning = (
            f"DTI is {dti_text} {dti_detail}. "
            f"Credit risk is {credit_text} ({credit_risk_score:.0f}/100). "
            f"Overall loan risk is {loan_text} ({loan_risk_score:.0f}/100)."
        )

        # Add anomaly note if present
        if anomalies:
            reasoning += f" WARNING: {len(anomalies)} financial anomaly/anomalies detected."

        logger.debug(f"Reasoning: {reasoning}")
        return reasoning


def create_financial_risk_agent() -> FinancialRiskAgent:
    """
    Factory function to create a FinancialRiskAgent instance.

    Returns:
        FinancialRiskAgent instance
    """
    return FinancialRiskAgent()
