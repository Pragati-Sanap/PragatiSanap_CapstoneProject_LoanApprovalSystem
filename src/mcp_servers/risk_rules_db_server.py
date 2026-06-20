"""
MCP Server: RiskRulesDB

Provides access to business rules and risk thresholds.
Exposes tools for:
  - Get income stability rules
  - Get employment risk rules
  - Get DTI thresholds
  - Get credit risk mapping
  - Get decision rules
"""

from typing import Any, Dict
from src.utils.constants import (
    INCOME_STABILITY_SCORES,
    EMPLOYMENT_RISK_SCORES,
    DTI_THRESHOLDS,
    CREDIT_RISK_MAPPING,
    LOAN_RISK_WEIGHTS,
    DECISION_RULES,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class RiskRulesDBServer:
    """
    MCP server for risk rules and business logic.

    Provides read-only access to all business rules and thresholds.
    This ensures agents use consistent rules across the system.
    """

    def __init__(self):
        """Initialize the rules database server."""
        self.logger = logger

    def get_income_stability_rules(self) -> Dict[str, Any]:
        """
        Get income stability scoring rules.

        Returns:
            Income stability rules by employment type
        """
        self.logger.info("Getting income stability rules")
        return {
            "name": "Income Stability Scores",
            "rules": INCOME_STABILITY_SCORES,
            "description": "Base scores by employment type, adjusted by income level"
        }

    def get_employment_risk_rules(self) -> Dict[str, Any]:
        """
        Get employment risk scoring rules.

        Returns:
            Employment risk rules
        """
        self.logger.info("Getting employment risk rules")
        return {
            "name": "Employment Risk Scores",
            "rules": EMPLOYMENT_RISK_SCORES,
            "description": "Risk scores by employment type, adjusted by age"
        }

    def get_dti_thresholds(self) -> Dict[str, Any]:
        """
        Get debt-to-income thresholds.

        Returns:
            DTI thresholds for decision logic
        """
        self.logger.info("Getting DTI thresholds")
        return {
            "name": "Debt-to-Income Thresholds",
            "thresholds": DTI_THRESHOLDS,
            "description": "DTI limits for different decision outcomes"
        }

    def get_credit_risk_mapping(self) -> Dict[str, Any]:
        """
        Get credit score to risk mapping.

        Returns:
            Mapping of credit scores to risk scores
        """
        self.logger.info("Getting credit risk mapping")
        return {
            "name": "Credit Risk Mapping",
            "mapping": CREDIT_RISK_MAPPING,
            "description": "Credit score ranges and corresponding risk scores"
        }

    def get_loan_risk_weights(self) -> Dict[str, Any]:
        """
        Get loan risk calculation weights.

        Returns:
            Weights for loan risk components
        """
        self.logger.info("Getting loan risk weights")
        return {
            "name": "Loan Risk Weights",
            "weights": LOAN_RISK_WEIGHTS,
            "description": "Weights for DTI, Credit Risk, and Tenure in loan risk calculation"
        }

    def get_decision_rules(self) -> Dict[str, Any]:
        """
        Get loan decision rules.

        Returns:
            Decision logic rules
        """
        self.logger.info("Getting decision rules")
        return {
            "name": "Loan Decision Rules",
            "rules": DECISION_RULES,
            "description": "Thresholds for APPROVE, REJECT, and REQUIRES_MANUAL_REVIEW decisions"
        }

    def get_all_rules(self) -> Dict[str, Any]:
        """
        Get all business rules at once.

        Returns:
            Complete rules reference
        """
        self.logger.info("Getting all business rules")
        return {
            "income_stability": INCOME_STABILITY_SCORES,
            "employment_risk": EMPLOYMENT_RISK_SCORES,
            "dti_thresholds": DTI_THRESHOLDS,
            "credit_risk_mapping": CREDIT_RISK_MAPPING,
            "loan_risk_weights": LOAN_RISK_WEIGHTS,
            "decision_rules": DECISION_RULES,
        }

    def validate_rule_request(self, rule_name: str) -> Dict[str, Any]:
        """
        Validate and retrieve a specific rule by name.

        Args:
            rule_name: Name of the rule to retrieve

        Returns:
            Rule data or error message
        """
        self.logger.info(f"Validating rule: {rule_name}")

        rule_map = {
            "income_stability": self.get_income_stability_rules,
            "employment_risk": self.get_employment_risk_rules,
            "dti_thresholds": self.get_dti_thresholds,
            "credit_risk_mapping": self.get_credit_risk_mapping,
            "loan_risk_weights": self.get_loan_risk_weights,
            "decision_rules": self.get_decision_rules,
            "all": self.get_all_rules,
        }

        if rule_name not in rule_map:
            return {
                "error": f"Rule not found: {rule_name}",
                "available_rules": list(rule_map.keys())
            }

        return rule_map[rule_name]()


def create_risk_rules_db_server() -> RiskRulesDBServer:
    """
    Factory function to create RiskRulesDBServer.

    Returns:
        RiskRulesDBServer instance
    """
    return RiskRulesDBServer()
