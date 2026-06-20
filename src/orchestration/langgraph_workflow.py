"""
LangGraph Workflow Orchestration

Connects all 4 agents into a coordinated workflow.
Manages state transitions and data flow between agents.

Workflow:
  1. Applicant Profile Agent analyzes profile
  2. Financial Risk Agent analyzes financials
  3. Loan Decision Agent makes decision
  4. Compliance Agent logs decision
"""

from typing import Any, Dict, TypedDict
from langgraph.graph import StateGraph, END
from src.agents.applicant_profile_agent import ApplicantProfileAgent
from src.agents.financial_risk_agent import FinancialRiskAgent
from src.agents.loan_decision_agent import LoanDecisionAgent
from src.agents.compliance_agent import ComplianceAgent
from src.utils.logger import get_logger

logger = get_logger(__name__)


class WorkflowState(TypedDict):
    """State management for the workflow."""

    # Input
    applicant_data: Dict[str, Any]

    # Agent 1 outputs
    profile_analysis: Dict[str, Any]

    # Agent 2 outputs
    financial_analysis: Dict[str, Any]

    # Agent 3 outputs
    decision_result: Dict[str, Any]

    # Agent 4 outputs
    compliance_result: Dict[str, Any]

    # Metadata
    workflow_status: str
    error_message: str


class LoanApprovalWorkflow:
    """
    LangGraph-based workflow orchestrator for loan approval.

    Coordinates all 4 agents with proper state management.
    """

    def __init__(self):
        """Initialize the workflow with all agents."""
        self.logger = logger
        self.profile_agent = ApplicantProfileAgent()
        self.financial_agent = FinancialRiskAgent()
        self.decision_agent = LoanDecisionAgent()
        self.compliance_agent = ComplianceAgent()
        self.graph = self._build_graph()

    def _build_graph(self):
        """
        Build the LangGraph workflow.

        Returns:
            Compiled LangGraph workflow
        """
        self.logger.info("Building LangGraph workflow")

        # Create state graph
        workflow = StateGraph(WorkflowState)

        # Add nodes for each agent
        workflow.add_node("profile_agent", self._run_profile_agent)
        workflow.add_node("financial_agent", self._run_financial_agent)
        workflow.add_node("decision_agent", self._run_decision_agent)
        workflow.add_node("compliance_agent", self._run_compliance_agent)

        # Define edges (workflow connections)
        workflow.set_entry_point("profile_agent")
        workflow.add_edge("profile_agent", "financial_agent")
        workflow.add_edge("financial_agent", "decision_agent")
        workflow.add_edge("decision_agent", "compliance_agent")
        workflow.add_edge("compliance_agent", END)

        # Compile the graph
        compiled_graph = workflow.compile()
        self.logger.info("LangGraph workflow built successfully")

        return compiled_graph

    def _run_profile_agent(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Run Agent 1: Applicant Profile Analysis.

        Args:
            state: Current workflow state

        Returns:
            Updated state with profile analysis
        """
        self.logger.info("Running Profile Agent")

        try:
            applicant = state.get("applicant_data", {})
            profile_analysis = self.profile_agent.process(applicant)

            state["profile_analysis"] = profile_analysis
            state["workflow_status"] = "profile_analyzed"

            self.logger.info(f"Profile analysis complete for {applicant.get('applicant_id')}")

            return state

        except Exception as e:
            self.logger.error(f"Error in profile agent: {str(e)}")
            state["error_message"] = f"Profile agent error: {str(e)}"
            state["workflow_status"] = "error"
            raise

    def _run_financial_agent(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Run Agent 2: Financial Risk Analysis.

        Args:
            state: Current workflow state (includes Agent 1 output)

        Returns:
            Updated state with financial analysis
        """
        self.logger.info("Running Financial Agent")

        try:
            applicant = state.get("applicant_data", {})
            profile_analysis = state.get("profile_analysis", {})

            financial_analysis = self.financial_agent.process(applicant, profile_analysis)

            state["financial_analysis"] = financial_analysis
            state["workflow_status"] = "financial_analyzed"

            self.logger.info(f"Financial analysis complete for {applicant.get('applicant_id')}")

            return state

        except Exception as e:
            self.logger.error(f"Error in financial agent: {str(e)}")
            state["error_message"] = f"Financial agent error: {str(e)}"
            state["workflow_status"] = "error"
            raise

    def _run_decision_agent(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Run Agent 3: Loan Decision Making.

        Args:
            state: Current workflow state (includes Agent 1-2 outputs)

        Returns:
            Updated state with decision result
        """
        self.logger.info("Running Decision Agent")

        try:
            applicant = state.get("applicant_data", {})
            profile_analysis = state.get("profile_analysis", {})
            financial_analysis = state.get("financial_analysis", {})

            decision_result = self.decision_agent.process(profile_analysis, financial_analysis)

            state["decision_result"] = decision_result
            state["workflow_status"] = "decision_made"

            decision = decision_result.get("decision")
            self.logger.info(f"Decision made for {applicant.get('applicant_id')}: {decision}")

            return state

        except Exception as e:
            self.logger.error(f"Error in decision agent: {str(e)}")
            state["error_message"] = f"Decision agent error: {str(e)}"
            state["workflow_status"] = "error"
            raise

    def _run_compliance_agent(self, state: WorkflowState) -> Dict[str, Any]:
        """
        Run Agent 4: Compliance & Action Logging.

        Args:
            state: Current workflow state (includes all previous outputs)

        Returns:
            Updated state with compliance result
        """
        self.logger.info("Running Compliance Agent")

        try:
            applicant = state.get("applicant_data", {})
            decision_result = state.get("decision_result", {})

            compliance_result = self.compliance_agent.process(applicant, decision_result)

            state["compliance_result"] = compliance_result
            state["workflow_status"] = "completed"

            case_id = compliance_result.get("case_id")
            self.logger.info(f"Compliance logged for {applicant.get('applicant_id')}: {case_id}")

            return state

        except Exception as e:
            self.logger.error(f"Error in compliance agent: {str(e)}")
            state["error_message"] = f"Compliance agent error: {str(e)}"
            state["workflow_status"] = "error"
            raise

    def run(self, applicant_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Run the complete workflow for an applicant.

        Args:
            applicant_data: Applicant information

        Returns:
            Complete workflow result with all agent outputs
        """
        self.logger.info(f"Starting workflow for {applicant_data.get('applicant_id')}")

        # Initialize state
        initial_state = {
            "applicant_data": applicant_data,
            "profile_analysis": {},
            "financial_analysis": {},
            "decision_result": {},
            "compliance_result": {},
            "workflow_status": "initiated",
            "error_message": "",
        }

        try:
            # Run the graph
            final_state = self.graph.invoke(initial_state)

            self.logger.info(f"Workflow completed for {applicant_data.get('applicant_id')}")

            return {
                "status": "success",
                "applicant_id": applicant_data.get("applicant_id"),
                "profile_analysis": final_state.get("profile_analysis", {}),
                "financial_analysis": final_state.get("financial_analysis", {}),
                "decision_result": final_state.get("decision_result", {}),
                "compliance_result": final_state.get("compliance_result", {}),
            }

        except Exception as e:
            self.logger.error(f"Workflow failed for {applicant_data.get('applicant_id')}: {str(e)}")

            return {
                "status": "error",
                "applicant_id": applicant_data.get("applicant_id"),
                "error": str(e),
            }


def create_loan_approval_workflow() -> LoanApprovalWorkflow:
    """
    Factory function to create the workflow.

    Returns:
        LoanApprovalWorkflow instance
    """
    return LoanApprovalWorkflow()
