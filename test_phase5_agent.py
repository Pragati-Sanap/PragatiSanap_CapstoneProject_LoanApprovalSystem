#!/usr/bin/env python3
"""
Test Phase 5: Applicant Profile Agent

Tests the agent with all 10 sample applications to verify:
  1. Agent instantiates correctly
  2. All scoring functions work
  3. Output format matches specification
  4. Edge cases handled properly
  5. Scores stay in valid ranges
"""

import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.agents.applicant_profile_agent import ApplicantProfileAgent
from src.utils.data_loader import get_all_applicants


def test_agent_initialization():
    """Test that agent initializes without errors."""
    print("\n[TEST 1] Agent Initialization")
    print("-" * 80)

    agent = ApplicantProfileAgent()
    assert agent is not None
    assert agent.logger is not None

    print("✓ Agent initialized successfully")
    print("✓ Logger configured")


def test_single_applicant():
    """Test agent with a single applicant."""
    print("\n[TEST 2] Single Applicant Processing")
    print("-" * 80)

    agent = ApplicantProfileAgent()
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
    assert "income_stability_score" in result, "Missing income_stability_score"
    assert "employment_risk" in result, "Missing employment_risk"
    assert "credit_history_summary" in result, "Missing credit_history_summary"
    assert "completeness" in result, "Missing completeness"

    # Verify score ranges
    assert 0 <= result["income_stability_score"] <= 100, \
        f"Income stability {result['income_stability_score']} out of range"
    assert 0 <= result["employment_risk"] <= 100, \
        f"Employment risk {result['employment_risk']} out of range"

    # Verify completeness
    assert result["completeness"]["is_complete"] == True, "Data should be complete"
    assert result["completeness"]["completeness_score"] == 100, \
        "Completeness score should be 100"

    print(f"✓ Single applicant processed successfully")
    print(f"  Income Stability Score: {result['income_stability_score']:.0f}/100")
    print(f"  Employment Risk: {result['employment_risk']:.0f}/100")
    print(f"  Credit Summary: {result['credit_history_summary']}")
    print(f"  Data Complete: {result['completeness']['is_complete']}")


def test_all_sample_applicants():
    """Test agent with all 10 sample applications."""
    print("\n[TEST 3] All Sample Applicants")
    print("-" * 80)

    agent = ApplicantProfileAgent()
    applicants = get_all_applicants()

    print(f"Processing {len(applicants)} sample applicants:\n")

    for i, applicant in enumerate(applicants, 1):
        try:
            result = agent.process(applicant)

            # Extract key info
            app_id = applicant['applicant_id']
            age = applicant['age']
            income = applicant['income']
            emp_type = applicant['employment_type']

            # Extract results
            income_stability = result['income_stability_score']
            emp_risk = result['employment_risk']
            credit_summary = result['credit_history_summary']
            is_complete = result['completeness']['is_complete']

            # Print formatted output
            print(f"{i:2d}. {app_id} | {emp_type:12s} | Age {age:2d} | Income ${income:>6,}")
            print(f"     Stability: {income_stability:5.0f}/100 | Risk: {emp_risk:5.0f}/100 | Complete: {is_complete}")
            print(f"     Credit: {credit_summary[:60]}...")

        except Exception as e:
            print(f"✗ Error processing {applicant['applicant_id']}: {str(e)}")
            raise

    print(f"\n✓ All {len(applicants)} applicants processed successfully")


def test_score_ranges():
    """Test that all scores stay within valid ranges across various scenarios."""
    print("\n[TEST 4] Score Range Validation")
    print("-" * 80)

    agent = ApplicantProfileAgent()

    test_cases = [
        # (name, employment_type, income, age, expected_description)
        ("Good Profile", "employed", 75000, 35, "Should have high stability, low risk"),
        ("Low Income", "employed", 25000, 35, "Should have lower stability"),
        ("Self-Employed", "self_employed", 50000, 40, "Should have medium stability/risk"),
        ("Unemployed", "unemployed", 20000, 45, "Should have very low stability, high risk"),
        ("High Income", "employed", 120000, 40, "Should have excellent stability"),
        ("Young Worker", "employed", 60000, 22, "Should have age penalty"),
        ("Senior Worker", "employed", 80000, 65, "Should have age penalty"),
    ]

    for name, employment, income, age, description in test_cases:
        applicant = {
            "applicant_id": f"RANGE_TEST_{name}",
            "age": age,
            "income": income,
            "employment_type": employment,
            "credit_score": 720,
            "loan_amount": 100000,
            "loan_tenure": 5,
            "existing_liabilities": 20000,
            "location": "urban",
        }

        result = agent.process(applicant)
        stability = result["income_stability_score"]
        risk = result["employment_risk"]

        # Validate ranges
        assert 0 <= stability <= 100, f"{name}: Stability {stability} out of range"
        assert 0 <= risk <= 100, f"{name}: Risk {risk} out of range"

        print(f"✓ {name:20s} | Stability: {stability:5.0f} | Risk: {risk:5.0f}")

    print(f"\n✓ All scores within valid 0-100 range")


def test_credit_score_classification():
    """Test credit score classification logic."""
    print("\n[TEST 5] Credit Score Classification")
    print("-" * 80)

    agent = ApplicantProfileAgent()

    credit_tests = [
        (780, "Excellent", "Minimal default risk"),
        (730, "Good", "Low default risk"),
        (680, "Fair", "Moderate default risk"),
        (620, "Poor", "High default risk"),
        (550, "Poor", "High default risk"),
    ]

    for credit_score, expected_quality, expected_risk in credit_tests:
        applicant = {
            "applicant_id": f"CREDIT_TEST_{credit_score}",
            "age": 35,
            "income": 75000,
            "employment_type": "employed",
            "credit_score": credit_score,
            "loan_amount": 150000,
            "loan_tenure": 5,
            "existing_liabilities": 25000,
            "location": "urban",
        }

        result = agent.process(applicant)
        summary = result["credit_history_summary"]

        assert str(credit_score) in summary, f"Credit score {credit_score} not in summary"
        assert expected_quality in summary, f"Expected '{expected_quality}' in summary"

        print(f"✓ Score {credit_score}: {summary}")

    print(f"\n✓ All credit classifications correct")


def test_completeness_check():
    """Test completeness validation."""
    print("\n[TEST 6] Completeness Check")
    print("-" * 80)

    agent = ApplicantProfileAgent()

    # Test with complete data
    complete_applicant = {
        "applicant_id": "COMPLETE",
        "age": 35,
        "income": 75000,
        "employment_type": "employed",
        "credit_score": 720,
        "loan_amount": 150000,
        "loan_tenure": 5,
        "existing_liabilities": 25000,
        "location": "urban",
    }

    result = agent.process(complete_applicant)
    assert result["completeness"]["is_complete"] == True
    assert result["completeness"]["completeness_score"] == 100
    print("✓ Complete application detected correctly")

    # Test with missing fields
    incomplete_applicant = {
        "applicant_id": "INCOMPLETE",
        "age": 35,
        "income": 75000,
        "employment_type": "employed",
        # Missing: credit_score, loan_amount, loan_tenure, existing_liabilities, location
    }

    result = agent.process(incomplete_applicant)
    assert result["completeness"]["is_complete"] == False
    assert len(result["completeness"]["missing_fields"]) == 5
    assert result["completeness"]["completeness_score"] < 100
    print(f"✓ Incomplete application detected: missing {len(result['completeness']['missing_fields'])} fields")
    print(f"  Missing fields: {result['completeness']['missing_fields']}")


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print(" " * 20 + "PHASE 5: APPLICANT PROFILE AGENT TESTS")
    print("=" * 80)

    try:
        test_agent_initialization()
        test_single_applicant()
        test_all_sample_applicants()
        test_score_ranges()
        test_credit_score_classification()
        test_completeness_check()

        print("\n" + "=" * 80)
        print(" " * 15 + "✓ ALL TESTS PASSED - AGENT IS WORKING CORRECTLY!")
        print("=" * 80)
        print("\nAgent Summary:")
        print("  ✓ Initializes without errors")
        print("  ✓ Processes single applicants correctly")
        print("  ✓ Handles all 10 sample applicants")
        print("  ✓ Maintains score ranges (0-100)")
        print("  ✓ Classifies credit scores correctly")
        print("  ✓ Detects complete/incomplete data")
        print("\nReady for Phase 6: Financial Risk Agent")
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
