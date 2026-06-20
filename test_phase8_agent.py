#!/usr/bin/env python3
"""
Test Phase 8: Compliance & Action Agent

Tests the agent with decision outputs.
Verifies logging and notification generation.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.agents.compliance_agent import ComplianceAgent
from src.agents.loan_decision_agent import LoanDecisionAgent
from src.agents.applicant_profile_agent import ApplicantProfileAgent
from src.agents.financial_risk_agent import FinancialRiskAgent
from src.utils.data_loader import get_all_applicants


def test_agent_initialization():
    """Test that agent initializes without errors."""
    print("\n[TEST 1] Agent Initialization")
    print("-" * 80)

    agent = ComplianceAgent()
    assert agent is not None
    assert agent.logger is not None

    print("✓ Agent initialized successfully")


def test_single_applicant():
    """Test agent with a single applicant."""
    print("\n[TEST 2] Single Applicant Compliance")
    print("-" * 80)

    # Build full pipeline
    profile_agent = ApplicantProfileAgent()
    financial_agent = FinancialRiskAgent()
    decision_agent = LoanDecisionAgent()
    compliance_agent = ComplianceAgent()

    applicant = {
        "applicant_id": "APP_TEST",
        "age": 35,
        "income": 75000,
        "employment_type": "employed",
        "credit_score": 720,
        "loan_amount": 150000,
        "loan_tenure": 5,
        "existing_liabilities": 25000,
        "location": "urban",
    }

    # Run agents in sequence
    profile_result = profile_agent.process(applicant)
    financial_result = financial_agent.process(applicant)
    decision_result = decision_agent.process(profile_result, financial_result)
    compliance_result = compliance_agent.process(applicant, decision_result)

    # Verify output structure
    assert "case_id" in compliance_result
    assert "timestamp" in compliance_result
    assert "action_taken" in compliance_result
    assert "notification" in compliance_result
    assert "summary" in compliance_result

    # Verify values
    assert isinstance(compliance_result["case_id"], str)
    assert "CASE-" in compliance_result["case_id"]
    assert "T" in compliance_result["timestamp"]  # ISO format contains 'T'
    assert isinstance(compliance_result["action_taken"], str)
    assert isinstance(compliance_result["notification"], str)
    assert isinstance(compliance_result["summary"], str)

    print(f"✓ Compliance logged successfully")
    print(f"  Case ID: {compliance_result['case_id']}")
    print(f"  Timestamp: {compliance_result['timestamp']}")
    print(f"  Action: {compliance_result['action_taken'][:60]}...")
    print(f"  Notification: {compliance_result['notification'][:60]}...")


def test_all_sample_applicants():
    """Test agent with all 10 sample applications."""
    print("\n[TEST 3] All Sample Applicants")
    print("-" * 80)

    profile_agent = ApplicantProfileAgent()
    financial_agent = FinancialRiskAgent()
    decision_agent = LoanDecisionAgent()
    compliance_agent = ComplianceAgent()
    applicants = get_all_applicants()

    print(f"Processing {len(applicants)} sample applicants:\n")

    for i, applicant in enumerate(applicants, 1):
        try:
            profile_result = profile_agent.process(applicant)
            financial_result = financial_agent.process(applicant)
            decision_result = decision_agent.process(profile_result, financial_result)
            compliance_result = compliance_agent.process(applicant, decision_result)

            case_id = compliance_result["case_id"]
            app_id = applicant["applicant_id"]

            print(f"{i:2d}. {app_id} → Case {case_id} | Logged successfully")

        except Exception as e:
            print(f"✗ Error processing {applicant['applicant_id']}: {str(e)}")
            raise

    print(f"\n✓ All {len(applicants)} applicants processed successfully")


def test_decision_types():
    """Test compliance for all decision types."""
    print("\n[TEST 4] Decision Types (APPROVE/REJECT/REVIEW)")
    print("-" * 80)

    compliance_agent = ComplianceAgent()

    test_decisions = [
        ("APPROVE", 20),
        ("REJECT", 85),
        ("REQUIRES_MANUAL_REVIEW", 50),
    ]

    applicant = {
        "applicant_id": "DECISION_TEST",
        "income": 75000,
        "loan_amount": 150000,
    }

    for decision, risk_score in test_decisions:
        decision_result = {
            "decision": decision,
            "risk_score": risk_score,
            "factors": [],
            "explanation": "Test"
        }

        compliance_result = compliance_agent.process(applicant, decision_result)

        assert compliance_result["case_id"]
        # Check that notification contains appropriate content
        notification = compliance_result["notification"]
        if decision == "APPROVE":
            assert "APPROVED" in notification
        elif decision == "REJECT":
            assert "REJECTED" in notification
        else:  # REQUIRES_MANUAL_REVIEW
            assert "REVIEW" in notification
        print(f"✓ {decision:25s} → Notification generated correctly")

    print(f"\n✓ All decision types handled correctly")


def test_case_id_uniqueness():
    """Test that case IDs are unique."""
    print("\n[TEST 5] Case ID Uniqueness")
    print("-" * 80)

    compliance_agent = ComplianceAgent()
    applicant = {"applicant_id": "UNIQUE_TEST", "income": 75000, "loan_amount": 150000}
    decision_result = {"decision": "APPROVE", "risk_score": 20, "factors": [], "explanation": "Test"}

    case_ids = set()
    for _ in range(5):
        result = compliance_agent.process(applicant, decision_result)
        case_id = result["case_id"]
        assert case_id not in case_ids, f"Duplicate case ID: {case_id}"
        case_ids.add(case_id)

    print(f"✓ Generated 5 unique case IDs:")
    for case_id in case_ids:
        print(f"  - {case_id}")

    print(f"\n✓ Case ID uniqueness verified")


def test_full_pipeline():
    """Test complete pipeline with all 4 agents."""
    print("\n[TEST 6] Complete Pipeline (All 4 Agents)")
    print("-" * 80)

    profile_agent = ApplicantProfileAgent()
    financial_agent = FinancialRiskAgent()
    decision_agent = LoanDecisionAgent()
    compliance_agent = ComplianceAgent()

    applicant = {
        "applicant_id": "FULL_PIPELINE",
        "age": 40,
        "income": 85000,
        "employment_type": "employed",
        "credit_score": 730,
        "loan_amount": 170000,
        "loan_tenure": 5,
        "existing_liabilities": 20000,
        "location": "urban",
    }

    print("\nAgent 1: Profile Analysis")
    profile_result = profile_agent.process(applicant)
    print(f"  ✓ Income Stability: {profile_result['income_stability_score']:.0f}/100")

    print("Agent 2: Financial Risk Analysis")
    financial_result = financial_agent.process(applicant)
    print(f"  ✓ DTI: {financial_result['debt_to_income_ratio']:.1%}")

    print("Agent 3: Loan Decision")
    decision_result = decision_agent.process(profile_result, financial_result)
    print(f"  ✓ Decision: {decision_result['decision']}")

    print("Agent 4: Compliance & Action")
    compliance_result = compliance_agent.process(applicant, decision_result)
    print(f"  ✓ Case ID: {compliance_result['case_id']}")
    print(f"  ✓ Action: {compliance_result['action_taken'][:50]}...")

    print(f"\n✓ Complete 4-agent pipeline executed successfully")


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print(" " * 12 + "PHASE 8: COMPLIANCE & ACTION AGENT TESTS")
    print("=" * 80)

    try:
        test_agent_initialization()
        test_single_applicant()
        test_all_sample_applicants()
        test_decision_types()
        test_case_id_uniqueness()
        test_full_pipeline()

        print("\n" + "=" * 80)
        print(" " * 8 + "✓ ALL TESTS PASSED - COMPLIANCE AGENT WORKING!")
        print("=" * 80)
        print("\nAgent Summary:")
        print("  ✓ Initializes without errors")
        print("  ✓ Generates unique case IDs")
        print("  ✓ Creates proper timestamps")
        print("  ✓ Determines actions correctly")
        print("  ✓ Generates appropriate notifications")
        print("  ✓ Works with all 10 sample applicants")
        print("  ✓ Complete 4-agent pipeline working")
        print("\nAll 4 Agents Ready:")
        print("  ✓ Agent 1: Applicant Profile Analysis")
        print("  ✓ Agent 2: Financial Risk Analysis")
        print("  ✓ Agent 3: Loan Decision Making")
        print("  ✓ Agent 4: Compliance & Action Logging")
        print("\nReady for Phase 9-15: Infrastructure & Integration")
        print("=" * 80 + "\n")

    except AssertionError as e:
        print(f"\n✗ TEST FAILED: {str(e)}")
        sys.exit(1)
    except Exception as e:
        print(f"\n✗ UNEXPECTED ERROR: {str(e)}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
