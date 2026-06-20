"""
Compliance & Action Agent - Phase 8

Responsibility:
  Log the decision and prepare actions.
  Generate case ID, notification, and audit trail.

Inputs:
  - Decision from Agent 3 (Loan Decision Agent)
  - Applicant data

Outputs:
  - Case ID (unique identifier)
  - Action Taken (description)
  - Notification (message for applicant)
  - Timestamp (when decision was made)
  - Summary (brief overview)
"""

from typing import Any, Dict
from datetime import datetime
from src.utils.logger import get_logger

logger = get_logger(__name__)


class ComplianceAgent:
    """
    Logs decisions and prepares actions.

    This is Agent 4 in the system. It:
      - Generates unique case IDs
      - Creates audit trail entries
      - Prepares customer notifications
      - Records action summaries
    """

    def __init__(self):
        """Initialize the agent with logger."""
        self.logger = logger
        self.case_counter = 0  # Counter for generating case IDs

    def process(
        self,
        applicant_data: Dict[str, Any],
        decision_result: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Main processing method - logs decision and prepares actions.

        Args:
            applicant_data: Original applicant information
            decision_result: Output from Agent 3 (Decision Agent)

        Returns:
            Dictionary with compliance and action information
        """
        applicant_id = applicant_data.get("applicant_id", "UNKNOWN")
        self.logger.info(f"Processing compliance for applicant: {applicant_id}")

        try:
            # Generate case ID
            self.case_counter += 1
            case_id = self.generate_case_id(applicant_id, self.case_counter)

            # Get timestamp
            timestamp = self.get_timestamp()

            # Determine action based on decision
            decision = decision_result.get("decision", "UNKNOWN")
            action_taken = self.determine_action(decision, applicant_data)

            # Generate notification for applicant
            notification = self.generate_notification(decision, applicant_id)

            # Generate summary
            summary = self.generate_summary(
                applicant_id,
                decision,
                decision_result.get("risk_score", 0),
                applicant_data.get("loan_amount", 0)
            )

            result = {
                "case_id": case_id,
                "timestamp": timestamp,
                "action_taken": action_taken,
                "notification": notification,
                "summary": summary,
            }

            self.logger.info(f"Compliance logged for {applicant_id}: {case_id}")
            return result

        except Exception as e:
            self.logger.error(f"Error in compliance processing for {applicant_id}: {str(e)}")
            raise

    @staticmethod
    def generate_case_id(applicant_id: str, counter: int) -> str:
        """
        Generate unique case ID.

        Format: CASE-YYYY-MM-DD-APPID-SEQ
        Example: CASE-2026-06-20-APP001-001

        Args:
            applicant_id: Applicant ID
            counter: Sequential counter for uniqueness

        Returns:
            Unique case ID
        """
        now = datetime.now()
        date_str = now.strftime("%Y-%m-%d")
        case_id = f"CASE-{date_str}-{applicant_id}-{counter:03d}"

        logger.debug(f"Generated case ID: {case_id}")
        return case_id

    @staticmethod
    def get_timestamp() -> str:
        """
        Get current timestamp in ISO format.

        Returns:
            ISO format timestamp string
        """
        timestamp = datetime.now().isoformat()
        logger.debug(f"Timestamp: {timestamp}")
        return timestamp

    @staticmethod
    def determine_action(decision: str, applicant_data: Dict[str, Any]) -> str:
        """
        Determine action to take based on decision.

        Args:
            decision: APPROVE / REJECT / REQUIRES_MANUAL_REVIEW
            applicant_data: Applicant information

        Returns:
            Action description
        """
        applicant_id = applicant_data.get("applicant_id", "UNKNOWN")

        if decision == "APPROVE":
            action = (
                f"Application {applicant_id} approved. Documents prepared for signing. "
                f"Customer to be contacted with approval details and loan terms. "
                f"Funds transfer to be scheduled upon document execution."
            )
        elif decision == "REJECT":
            action = (
                f"Application {applicant_id} rejected. Rejection letter prepared. "
                f"Customer to be notified of rejection with reasons. "
                f"Appeal process information to be provided."
            )
        else:  # REQUIRES_MANUAL_REVIEW
            action = (
                f"Application {applicant_id} flagged for manual review. "
                f"Case assigned to loan officer for detailed evaluation. "
                f"Additional documentation may be requested from applicant."
            )

        logger.debug(f"Action determined: {action[:80]}...")
        return action

    @staticmethod
    def generate_notification(decision: str, applicant_id: str) -> str:
        """
        Generate notification message for applicant.

        Args:
            decision: APPROVE / REJECT / REQUIRES_MANUAL_REVIEW
            applicant_id: Applicant ID

        Returns:
            Notification message
        """
        if decision == "APPROVE":
            notification = (
                f"Congratulations! Your loan application (Case: {applicant_id}) has been APPROVED. "
                f"Our team will contact you shortly with the loan terms and next steps. "
                f"Please check your email for the approval letter and required documents."
            )
        elif decision == "REJECT":
            notification = (
                f"We regret to inform you that your loan application (Case: {applicant_id}) "
                f"has been REJECTED. A detailed rejection letter explaining the reasons has been sent to you. "
                f"For more information, please contact our customer service team."
            )
        else:  # REQUIRES_MANUAL_REVIEW
            notification = (
                f"Thank you for submitting your loan application (Case: {applicant_id}). "
                f"Your application is currently under REVIEW by our loan specialists. "
                f"You may be contacted for additional information. We will notify you of the decision shortly."
            )

        logger.debug(f"Notification generated for {applicant_id}")
        return notification

    @staticmethod
    def generate_summary(
        applicant_id: str,
        decision: str,
        risk_score: float,
        loan_amount: float
    ) -> str:
        """
        Generate brief summary of the decision.

        Args:
            applicant_id: Applicant ID
            decision: Decision made
            risk_score: Risk score (0-100)
            loan_amount: Requested loan amount

        Returns:
            Summary text
        """
        summary = (
            f"Applicant {applicant_id} | Decision: {decision} | "
            f"Risk Score: {risk_score:.0f}/100 | Loan Amount: ${loan_amount:,.0f}"
        )

        logger.debug(f"Summary: {summary}")
        return summary


def create_compliance_agent() -> ComplianceAgent:
    """
    Factory function to create a ComplianceAgent instance.

    Returns:
        ComplianceAgent instance
    """
    return ComplianceAgent()
