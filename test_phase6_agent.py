#!/usr/bin/env python3
"""
Test Phase 6: Financial Risk Analysis Agent

Tests the agent with all 10 sample applications.
Verifies financial calculations and anomaly detection.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.agents.financial_risk_agent import FinancialRiskAgent
from src.agents.applicant_profile_agent import ApplicantProfileAgent
from src.utils.data_loader import get_all_applicants


def test_agent_initialization():
    """Test that agent initializes without errors."""
    print("\n[TEST 1] Agent Initialization")
    print("-" * 80)

    agent = FinancialRiskAgent()
    assert agent is not None
    assert agent.logger is not None

    print("✓ Agent initialized successfully")


def test_single_applicant():
    """Test agent with a single applicant."""
    print("\n[TEST 2] Single Applicant Processing")
    print("-" * 80)

    agent = FinancialRiskAgent()
    applicant = {
        "applicant_id": "TEST001",
        "age": 35,
        "income": 75000,
        "employment_type": "employed",
        "credit_score": 720,
        "loan_amount": 150000,
        "loan_tenure": 5,
        "existing_liabilities": 25000,
        "location": "urban",
    }

    result = agent.process(applicant)

    # Verify output structure
    assert "debt_to_income_ratio" in result
    assert "credit_risk_score" in result
    assert "loan_risk_score" in result
    assert "anomalies" in result
    assert "reasoning" in result

    # Verify score ranges
    assert 0 <= result["credit_risk_score"] <= 100
    assert 0 <= result["loan_risk_score"] <= 100
    assert isinstance(result["debt_to_income_ratio"], float)
    assert isinstance(result["anomalies"], list)
    assert isinstance(result["reasoning"], str)

    print(f"✓ Single applicant processed successfully")
    print(f"  DTI Ratio: {result['debt_to_income_ratio']:.2%}")
    print(f"  Credit Risk Score: {result['credit_risk_score']:.0f}/100")
    print(f"  Loan Risk Score: {result['loan_risk_score']:.0f}/100")
    print(f"  Anomalies Detected: {len(result['anomalies'])}")
    print(f"  Reasoning: {result['reasoning']}")


def test_all_sample_applicants():
    """Test agent with all 10 sample applications."""
    print("\n[TEST 3] All Sample Applicants")
    print("-" * 80)

    agent = FinancialRiskAgent()
    applicants = get_all_applicants()

    print(f"Processing {len(applicants)} sample applicants:\n")

    for i, applicant in enumerate(applicants, 1):
        try:
            result = agent.process(applicant)

            app_id = applicant['applicant_id']
            income = applicant['income']
            liabilities = applicant['existing_liabilities']

            dti = result['debt_to_income_ratio']
            credit_risk = result['credit_risk_score']
            loan_risk = result['loan_risk_score']
            anomalies = result['anomalies']

            print(f"{i:2d}. {app_id} | Income ${income:>6,} | Liabilities ${liabilities:>6,}")
            print(f"     DTI: {dti:6.1%} | Credit Risk: {credit_risk:5.0f}/100 | Loan Risk: {loan_risk:5.0f}/100")
            if anomalies:
                print(f"     ⚠️  ANOMALIES: {len(anomalies)} flag(s)")

        except Exception as e:
            print(f"✗ Error processing {applicant['applicant_id']}: {str(e)}")
            raise

    print(f"\n✓ All {len(applicants)} applicants processed successfully")


def test_dti_calculation():
    """Test Debt-to-Income calculation accuracy."""
    print("\n[TEST 4] DTI Calculation Accuracy")
    print("-" * 80)

    agent = FinancialRiskAgent()

    test_cases = [
        # (income, liabilities, expected_dti)
        (100000, 25000, 0.25),
        (75000, 25000, 0.33),
        (50000, 25000, 0.50),
        (50000, 35000, 0.70),  # Over-leveraged
        (100000, 5000, 0.05),   # Very low DTI
    ]

    for income, liabilities, expected_dti in test_cases:
        applicant = {
            "applicant_id": "DTI_TEST",
            "income": income,
            "existing_liabilities": liabilities,
            "loan_amount": 100000,
            "loan_tenure": 5,
            "credit_score": 720,
        }

        result = agent.process(applicant)
        actual_dti = result["debt_to_income_ratio"]

        assert abs(actual_dti - expected_dti) < 0.01, \
            f"DTI mismatch: expected {expected_dti}, got {actual_dti}"

        print(f"✓ ${income:,} / ${liabilities:,} = {actual_dti:.2%} (expected {expected_dti:.2%})")

    print(f"\n✓ All DTI calculations correct")


def test_credit_risk_mapping():
    """Test credit score to risk mapping."""
    print("\n[TEST 5] Credit Risk Score Mapping")
    print("-" * 80)

    agent = FinancialRiskAgent()

    test_cases = [
        # (credit_score, expected_risk_range)
        (780, (0, 25)),       # Excellent
        (730, (20, 35)),      # Good
        (680, (40, 60)),      # Fair
        (620, (70, 85)),      # Poor
        (550, (75, 100)),     # Very poor
    ]

    for credit_score, (min_risk, max_risk) in test_cases:
        applicant = {
            "applicant_id": "CREDIT_TEST",
            "income": 75000,
            "existing_liabilities": 20000,
            "loan_amount": 150000,
            "loan_tenure": 5,
            "credit_score": credit_score,
        }

        result = agent.process(applicant)
        risk = result["credit_risk_score"]

        assert min_risk <= risk <= max_risk, \
            f"Credit risk {risk} out of expected range [{min_risk}, {max_risk}]"

        print(f"✓ Score {credit_score}: Risk {risk:.0f}/100")

    print(f"\n✓ All credit risk mappings correct")


def test_anomaly_detection():
    """Test anomaly detection logic."""
    print("\n[TEST 6] Anomaly Detection")
    print("-" * 80)

    agent = FinancialRiskAgent()

    # Test 1: High loan-to-income (> 5x)
    high_loan_applicant = {
        "applicant_id": "HIGH_LOAN",
        "income": 50000,
        "existing_liabilities": 10000,
        "loan_amount": 300000,  # 6x income
        "loan_tenure": 5,
        "credit_score": 720,
    }

    result = agent.process(high_loan_applicant)
    assert len(result["anomalies"]) > 0, "Should detect high loan-to-income"
    print("✓ High loan-to-income anomaly detected")

    # Test 2: High DTI (> 0.60)
    high_dti_applicant = {
        "applicant_id": "HIGH_DTI",
        "income": 50000,
        "existing_liabilities": 35000,  # 0.70 DTI
        "loan_amount": 100000,
        "loan_tenure": 5,
        "credit_score": 720,
    }

    result = agent.process(high_dti_applicant)
    assert len(result["anomalies"]) > 0, "Should detect high DTI"
    print("✓ High DTI anomaly detected")

    # Test 3: Poor credit (< 600)
    poor_credit_applicant = {
        "applicant_id": "POOR_CREDIT",
        "income": 75000,
        "existing_liabilities": 20000,
        "loan_amount": 150000,
        "loan_tenure": 5,
        "credit_score": 580,  # Below 600
    }

    result = agent.process(poor_credit_applicant)
    assert len(result["anomalies"]) > 0, "Should detect poor credit"
    print("✓ Poor credit anomaly detected")

    # Test 4: Clean applicant (no anomalies)
    clean_applicant = {
        "applicant_id": "CLEAN",
        "income": 100000,
        "existing_liabilities": 15000,  # 0.15 DTI
        "loan_amount": 150000,  # 1.5x income
        "loan_tenure": 5,
        "credit_score": 750,
    }

    result = agent.process(clean_applicant)
    assert len(result["anomalies"]) == 0, "Should have no anomalies"
    print("✓ Clean applicant has no anomalies")

    print(f"\n✓ All anomaly detection tests passed")


def test_combined_with_agent1():
    """Test Financial Risk Agent combined with Applicant Profile Agent."""
    print("\n[TEST 7] Combined Agent 1 + Agent 2")
    print("-" * 80)

    profile_agent = ApplicantProfileAgent()
    financial_agent = FinancialRiskAgent()

    applicant = {
        "applicant_id": "COMBINED_TEST",
        "age": 35,
        "income": 75000,
        "employment_type": "employed",
        "credit_score": 720,
        "loan_amount": 150000,
        "loan_tenure": 5,
        "existing_liabilities": 25000,
        "location": "urban",
    }

    # Run both agents
    profile_result = profile_agent.process(applicant)
    financial_result = financial_agent.process(applicant, profile_result)

    # Verify outputs flow correctly
    assert 0 <= profile_result["income_stability_score"] <= 100
    assert financial_result["debt_to_income_ratio"] > 0
    assert 0 <= financial_result["loan_risk_score"] <= 100

    print(f"✓ Agent 1 Output:")
    print(f"  - Income Stability: {profile_result['income_stability_score']:.0f}/100")
    print(f"  - Employment Risk: {profile_result['employment_risk']:.0f}/100")

    print(f"✓ Agent 2 Output:")
    print(f"  - DTI: {financial_result['debt_to_income_ratio']:.2%}")
    print(f"  - Credit Risk: {financial_result['credit_risk_score']:.0f}/100")
    print(f"  - Loan Risk: {financial_result['loan_risk_score']:.0f}/100")

    print(f"\n✓ Combined agent processing successful")


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print(" " * 15 + "PHASE 6: FINANCIAL RISK AGENT TESTS")
    print("=" * 80)

    try:
        test_agent_initialization()
        test_single_applicant()
        test_all_sample_applicants()
        test_dti_calculation()
        test_credit_risk_mapping()
        test_anomaly_detection()
        test_combined_with_agent1()

        print("\n" + "=" * 80)
        print(" " * 10 + "✓ ALL TESTS PASSED - FINANCIAL RISK AGENT WORKING!")
        print("=" * 80)
        print("\nAgent Summary:")
        print("  ✓ Initializes without errors")
        print("  ✓ Calculates DTI accurately")
        print("  ✓ Maps credit scores to risk correctly")
        print("  ✓ Calculates loan risk properly")
        print("  ✓ Detects financial anomalies")
        print("  ✓ Generates clear reasoning")
        print("  ✓ Works with all 10 sample applicants")
        print("  ✓ Integrates well with Agent 1")
        print("\nReady for Phase 7: Loan Decision Agent")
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
