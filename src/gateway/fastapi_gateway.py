"""
FastAPI Gateway - REST API for Loan Approval System

Exposes the LangGraph workflow as HTTP endpoints.
Handles request validation, response formatting, and error handling.

Endpoints:
  POST /analyze-loan - Analyze a loan application
  GET /health - Health check
"""

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from typing import Dict, Any, List, Optional
from src.orchestration.langgraph_workflow import LoanApprovalWorkflow
from src.utils.validators import validate_applicant_data, get_missing_fields
from src.utils.logger import get_logger

logger = get_logger(__name__)


# Request/Response Models
class ApplicantRequest(BaseModel):
    """Request model for loan application analysis."""

    applicant_id: str = Field(..., description="Unique applicant identifier")
    age: int = Field(..., ge=18, le=100, description="Applicant age (18-100)")
    income: float = Field(..., gt=0, description="Annual income in dollars")
    employment_type: str = Field(
        ...,
        description="Employment type (employed, self_employed, unemployed)"
    )
    credit_score: int = Field(..., ge=300, le=850, description="Credit score (300-850)")
    loan_amount: float = Field(..., gt=0, description="Requested loan amount")
    loan_tenure: int = Field(..., ge=1, le=30, description="Loan tenure in years")
    existing_liabilities: float = Field(..., ge=0, description="Existing debt")
    location: str = Field(..., description="Location (urban, suburban, rural)")


class ProfileAnalysis(BaseModel):
    """Profile analysis output from Agent 1."""

    income_stability_score: float
    employment_risk: float
    credit_history: str
    completeness: Dict[str, Any]


class FinancialAnalysis(BaseModel):
    """Financial analysis output from Agent 2."""

    debt_to_income_ratio: float
    credit_risk_score: float
    loan_risk_score: float
    anomalies: List[str]
    reasoning: str


class DecisionResult(BaseModel):
    """Loan decision output from Agent 3."""

    decision: str
    risk_score: float
    confidence: float
    decision_factors: List[str]
    explanation: str


class ComplianceResult(BaseModel):
    """Compliance output from Agent 4."""

    case_id: str
    timestamp: str
    action_taken: str
    notification: str
    summary: str


class LoanAnalysisResponse(BaseModel):
    """Complete response with all agent outputs."""

    status: str = Field(..., description="Processing status (success/error)")
    applicant_id: str
    profile_analysis: Optional[ProfileAnalysis] = None
    financial_analysis: Optional[FinancialAnalysis] = None
    decision_result: Optional[DecisionResult] = None
    compliance_result: Optional[ComplianceResult] = None
    error: Optional[str] = None


class HealthResponse(BaseModel):
    """Health check response."""

    status: str
    version: str
    workflow: str


class APIGateway:
    """
    FastAPI gateway for the loan approval system.

    Handles HTTP requests and coordinates with the LangGraph workflow.
    """

    def __init__(self):
        """Initialize the API gateway."""
        self.logger = logger
        self.workflow = LoanApprovalWorkflow()
        self.app = FastAPI(
            title="Loan Approval System API",
            description="Agentic AI system for intelligent loan approval",
            version="1.0.0"
        )
        self._setup_routes()

    def _setup_routes(self):
        """Setup API routes."""
        self.app.post("/analyze-loan", response_model=LoanAnalysisResponse)(
            self.analyze_loan
        )
        self.app.get("/health", response_model=HealthResponse)(
            self.health_check
        )

    async def analyze_loan(self, applicant: ApplicantRequest) -> Dict[str, Any]:
        """
        Analyze a loan application.

        Args:
            applicant: Loan application request

        Returns:
            Complete analysis with all agent outputs

        Raises:
            HTTPException: If validation fails or processing error occurs
        """
        self.logger.info(f"Received loan analysis request for {applicant.applicant_id}")

        try:
            # Convert request to dict
            applicant_data = applicant.dict()

            # Validate applicant data
            is_valid, errors = validate_applicant_data(applicant_data)
            if not is_valid:
                self.logger.warning(f"Validation failed for {applicant.applicant_id}: {errors}")
                raise HTTPException(
                    status_code=400,
                    detail={
                        "error": "Validation failed",
                        "details": errors
                    }
                )

            # Run workflow
            self.logger.info(f"Running workflow for {applicant.applicant_id}")
            result = self.workflow.run(applicant_data)

            if result["status"] == "error":
                self.logger.error(f"Workflow error for {applicant.applicant_id}: {result.get('error')}")
                raise HTTPException(
                    status_code=500,
                    detail={
                        "error": "Workflow processing failed",
                        "message": result.get("error", "Unknown error")
                    }
                )

            # Format response
            response = self._format_response(result)
            self.logger.info(f"Successfully processed {applicant.applicant_id}")

            return response

        except HTTPException:
            raise
        except Exception as e:
            self.logger.error(f"Unexpected error processing {applicant.applicant_id}: {str(e)}")
            raise HTTPException(
                status_code=500,
                detail={
                    "error": "Internal server error",
                    "message": str(e)
                }
            )

    def health_check(self) -> Dict[str, str]:
        """
        Health check endpoint.

        Returns:
            Health status
        """
        self.logger.debug("Health check requested")

        return {
            "status": "healthy",
            "version": "1.0.0",
            "workflow": "operational"
        }

    @staticmethod
    def _format_response(workflow_result: Dict[str, Any]) -> Dict[str, Any]:
        """
        Format workflow result into response.

        Args:
            workflow_result: Raw workflow result

        Returns:
            Formatted response
        """
        profile = workflow_result.get("profile_analysis", {})
        financial = workflow_result.get("financial_analysis", {})
        decision = workflow_result.get("decision_result", {})
        compliance = workflow_result.get("compliance_result", {})

        return {
            "status": "success",
            "applicant_id": workflow_result.get("applicant_id"),
            "profile_analysis": {
                "income_stability_score": profile.get("income_stability_score", 0),
                "employment_risk": profile.get("employment_risk", 0),
                "credit_history": profile.get("credit_history_summary") or profile.get("credit_history") or "Standard",
                "completeness": profile.get("completeness", {})
            },
            "financial_analysis": {
                "debt_to_income_ratio": financial.get("debt_to_income_ratio", 0),
                "credit_risk_score": financial.get("credit_risk_score", 0),
                "loan_risk_score": financial.get("loan_risk_score", 0),
                "anomalies": financial.get("anomalies", []),
                "reasoning": financial.get("reasoning", "")
            },
            "decision_result": {
                "decision": decision.get("decision", "UNKNOWN"),
                "risk_score": decision.get("risk_score", 0),
                "confidence": decision.get("confidence", 0),
                "decision_factors": decision.get("decision_factors", []),
                "explanation": decision.get("explanation", "")
            },
            "compliance_result": {
                "case_id": compliance.get("case_id", ""),
                "timestamp": compliance.get("timestamp", ""),
                "action_taken": compliance.get("action_taken", ""),
                "notification": compliance.get("notification", ""),
                "summary": compliance.get("summary", "")
            }
        }


def create_api_gateway() -> FastAPI:
    """
    Factory function to create and configure the FastAPI application.

    Returns:
        Configured FastAPI application
    """
    gateway = APIGateway()
    return gateway.app


def get_gateway_app() -> FastAPI:
    """Get the FastAPI application instance."""
    return create_api_gateway()
