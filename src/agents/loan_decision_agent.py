"""
Loan Decision Agent - Phase 7

Responsibility:
  Make the final approval/rejection/review decision.
  Synthesize outputs from Agent 1 (Profile) and Agent 2 (Financial Risk).
  Apply decision rules and generate reasoning.

Inputs:
  - Profile analysis from Agent 1
  - Financial analysis from Agent 2

Outputs:
  - Decision (APPROVE / REJECT / REQUIRES_MANUAL_REVIEW)
  - Risk Score (0-100)
  - Confidence (0-1)
  - Decision Factors (list of contributing factors)
  - Explanation (human-readable reasoning)
"""

from typing import Any, Dict, List
from src.utils.constants import DECISION_RULES
from src.utils.logger import get_logger

logger = get_logger(__name__)


class LoanDecisionAgent:
    """
    Makes the final loan decision.

    This is Agent 3 in the system. It takes outputs from Agents 1-2 and decides:
      - APPROVE: Application qualifies for approval
      - REJECT: Application should be rejected
      - REQUIRES_MANUAL_REVIEW: Ambiguous case requiring human judgment
    """

    def __init__(self):
        """Initialize the agent with logger."""
        self.logger = logger

    def process(
        self,
        profile_analysis: Dict[str, Any],
        financial_analysis: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Main processing method - makes the final decision.

        Args:
            profile_analysis: Output from Agent 1 (Applicant Profile Agent)
            financial_analysis: Output from Agent 2 (Financial Risk Agent)

        Returns:
            Dictionary with decision and reasoning
        """
        self.logger.info("Making loan decision")

        try:
            # Extract key metrics
            income_stability = profile_analysis.get("income_stability_score", 0)
            employment_risk = profile_analysis.get("employment_risk", 0)
            completeness = profile_analysis.get("completeness", {})

            dti_ratio = financial_analysis.get("debt_to_income_ratio", 0)
            credit_risk = financial_analysis.get("credit_risk_score", 0)
            loan_risk = financial_analysis.get("loan_risk_score", 0)
            anomalies = financial_analysis.get("anomalies", [])

            # Calculate overall risk score
            risk_score = self.calculate_risk_score(
                income_stability, employment_risk, credit_risk, loan_risk
            )

            # Make decision
            decision, confidence = self.make_decision(
                income_stability,
                employment_risk,
                dti_ratio,
                credit_risk,
                loan_risk,
                completeness,
                anomalies
            )

            # Generate decision factors
            factors = self.generate_decision_factors(
                income_stability,
                employment_risk,
                dti_ratio,
                credit_risk,
                loan_risk,
                anomalies
            )

            # Generate explanation
            explanation = self.generate_explanation(
                decision, risk_score, factors, anomalies
            )

            result = {
                "decision": decision,
                "risk_score": risk_score,
                "confidence": confidence,
                "decision_factors": factors,
                "explanation": explanation,
            }

            self.logger.info(f"Decision made: {decision} (risk: {risk_score:.0f}, confidence: {confidence:.0%})")
            return result

        except Exception as e:
            self.logger.error(f"Error in loan decision: {str(e)}")
            raise

    @staticmethod
    def calculate_risk_score(
        income_stability: float,
        employment_risk: float,
        credit_risk: float,
        loan_risk: float
    ) -> float:
        """
        Calculate overall risk score (0-100).

        Combines four factors equally:
          1. Inverse of Income Stability (100 - score)
          2. Employment Risk
          3. Credit Risk
          4. Loan Risk

        Args:
            income_stability: Income stability score (0-100)
            employment_risk: Employment risk score (0-100)
            credit_risk: Credit risk score (0-100)
            loan_risk: Loan risk score (0-100)

        Returns:
            Combined risk score (0-100)
        """
        # Invert income stability (stable = low risk)
        stability_risk = 100 - income_stability

        # Average all four factors
        risk_score = (
            stability_risk
            + employment_risk
            + credit_risk
            + loan_risk
        ) / 4

        # Clamp to 0-100
        risk_score = max(0, min(100, risk_score))

        logger.debug(f"Overall risk score: {risk_score:.1f}")
        return float(risk_score)

    @staticmethod
    def make_decision(
        income_stability: float,
        employment_risk: float,
        dti_ratio: float,
        credit_risk: float,
        loan_risk: float,
        completeness: Dict[str, Any],
        anomalies: List[str]
    ) -> tuple:
        """
        Apply decision rules to make final decision.

        Decision Logic:
          1. If data incomplete: REQUIRES_MANUAL_REVIEW
          2. If strong profile (all metrics good): APPROVE
          3. If borderline profile (mixed metrics): REQUIRES_MANUAL_REVIEW
          4. If weak profile (bad metrics): REJECT
          5. If anomalies detected: REQUIRES_MANUAL_REVIEW

        Args:
            income_stability: Income stability score (0-100)
            employment_risk: Employment risk (0-100)
            dti_ratio: Debt-to-income ratio
            credit_risk: Credit risk (0-100)
            loan_risk: Loan risk (0-100)
            completeness: Completeness check result
            anomalies: List of anomalies detected

        Returns:
            Tuple of (decision, confidence)
        """
        # Check if data complete
        if not completeness.get("is_complete", False):
            return "REQUIRES_MANUAL_REVIEW", 0.5

        # Check for anomalies (always flag for review)
        if anomalies:
            return "REQUIRES_MANUAL_REVIEW", 0.6

        # Apply approval rules (strongest profile)
        if (income_stability > 80 and
            employment_risk < 30 and
            dti_ratio < 0.40 and
            credit_risk < 30 and
            loan_risk < 30):
            return "APPROVE", 0.95

        # Apply rejection rules (weakest profile)
        if (credit_risk > 75 or
            employment_risk > 75 or
            dti_ratio > 0.60 or
            loan_risk > 70):
            return "REJECT", 0.90

        # Apply borderline rules (mixed profile)
        if (income_stability > 60 and
            employment_risk < 60 and
            dti_ratio < 0.50 and
            credit_risk < 60 and
            loan_risk < 60):
            return "REQUIRES_MANUAL_REVIEW", 0.75

        # Default: ambiguous case
        return "REQUIRES_MANUAL_REVIEW", 0.65

    @staticmethod
    def generate_decision_factors(
        income_stability: float,
        employment_risk: float,
        dti_ratio: float,
        credit_risk: float,
        loan_risk: float,
        anomalies: List[str]
    ) -> List[str]:
        """
        Generate list of factors that influenced the decision.

        Identifies top 3-5 factors that had the most impact.

        Args:
            income_stability: Income stability score (0-100)
            employment_risk: Employment risk (0-100)
            dti_ratio: Debt-to-income ratio
            credit_risk: Credit risk (0-100)
            loan_risk: Loan risk (0-100)
            anomalies: Detected anomalies

        Returns:
            List of decision factors (strings)
        """
        factors = []

        # Score each factor's impact (0-100, where 100 = strong impact)
        factor_impacts = []

        # Income stability impact
        if income_stability > 85:
            factor_impacts.append((100 - income_stability, f"Strong income stability ({income_stability:.0f}/100)"))
        elif income_stability > 70:
            factor_impacts.append((70 - income_stability, f"Good income stability ({income_stability:.0f}/100)"))
        else:
            factor_impacts.append((income_stability, f"Weak income stability ({income_stability:.0f}/100)"))

        # Employment risk impact
        if employment_risk < 30:
            factor_impacts.append((30 - employment_risk, f"Low employment risk ({employment_risk:.0f}/100)"))
        elif employment_risk > 60:
            factor_impacts.append((employment_risk - 60, f"High employment risk ({employment_risk:.0f}/100)"))

        # DTI impact
        if dti_ratio < 0.30:
            factor_impacts.append(((0.30 - dti_ratio) * 100, f"Low debt-to-income ({dti_ratio:.1%})"))
        elif dti_ratio > 0.50:
            factor_impacts.append((min(100, (dti_ratio - 0.50) * 100), f"High debt-to-income ({dti_ratio:.1%})"))

        # Credit risk impact
        if credit_risk < 30:
            factor_impacts.append((30 - credit_risk, f"Good credit profile ({credit_risk:.0f}/100 risk)"))
        elif credit_risk > 70:
            factor_impacts.append((credit_risk - 70, f"Poor credit profile ({credit_risk:.0f}/100 risk)"))

        # Loan risk impact
        if loan_risk < 30:
            factor_impacts.append((30 - loan_risk, f"Low overall loan risk ({loan_risk:.0f}/100)"))
        elif loan_risk > 60:
            factor_impacts.append((loan_risk - 60, f"High overall loan risk ({loan_risk:.0f}/100)"))

        # Add anomalies if present
        for anomaly in anomalies:
            factors.append(f"ANOMALY: {anomaly[:80]}")

        # Sort by impact and take top factors
        factor_impacts.sort(reverse=True, key=lambda x: x[0])
        for _, factor_text in factor_impacts[:3]:
            if factor_text not in factors:
                factors.append(factor_text)

        return factors

    @staticmethod
    def generate_explanation(
        decision: str,
        risk_score: float,
        factors: List[str],
        anomalies: List[str]
    ) -> str:
        """
        Generate human-readable explanation of the decision.

        Args:
            decision: APPROVE / REJECT / REQUIRES_MANUAL_REVIEW
            risk_score: Overall risk score (0-100)
            factors: List of decision factors
            anomalies: Detected anomalies

        Returns:
            Natural language explanation
        """
        if decision == "APPROVE":
            explanation = (
                f"Application qualifies for approval. Risk score is low ({risk_score:.0f}/100). "
                f"Applicant demonstrates strong financial profile with stable income, good credit, "
                f"and manageable debt obligations."
            )
        elif decision == "REJECT":
            explanation = (
                f"Application should be rejected. Risk score is high ({risk_score:.0f}/100). "
                f"One or more critical risk factors exceed acceptable thresholds."
            )
        else:  # REQUIRES_MANUAL_REVIEW
            explanation = (
                f"Application requires manual review. Risk score is moderate ({risk_score:.0f}/100). "
                f"Application presents mixed signals that warrant human judgment."
            )

        # Add anomaly warning if present
        if anomalies:
            explanation += " " + f"WARNING: {len(anomalies)} financial anomaly/anomalies detected requiring review."

        logger.debug(f"Explanation: {explanation}")
        return explanation


def create_loan_decision_agent() -> LoanDecisionAgent:
    """
    Factory function to create a LoanDecisionAgent instance.

    Returns:
        LoanDecisionAgent instance
    """
    return LoanDecisionAgent()
