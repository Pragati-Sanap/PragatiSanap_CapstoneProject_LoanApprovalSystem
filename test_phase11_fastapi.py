#!/usr/bin/env python3
"""
Test Phase 11: FastAPI Gateway

Tests the REST API endpoints.
Verifies request validation and response formatting.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from fastapi.testclient import TestClient
from src.gateway.fastapi_gateway import create_api_gateway


def test_gateway_creation():
    """Test gateway creation."""
    print("\n[TEST 1] FastAPI Gateway Creation")
    print("-" * 80)

    app = create_api_gateway()
    assert app is not None

    print("✓ FastAPI gateway created successfully")


def test_health_check():
    """Test health check endpoint."""
    print("\n[TEST 2] Health Check Endpoint")
    print("-" * 80)

    app = create_api_gateway()
    client = TestClient(app)

    response = client.get("/health")

    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "healthy"
    assert "version" in data
    assert "workflow" in data

    print(f"✓ Health check working")
    print(f"  Status: {data['status']}")
    print(f"  Version: {data['version']}")
    print(f"  Workflow: {data['workflow']}")


def test_loan_analysis_valid_request():
    """Test loan analysis with valid request."""
    print("\n[TEST 3] Valid Loan Analysis Request")
    print("-" * 80)

    app = create_api_gateway()
    client = TestClient(app)

    applicant_data = {
        "applicant_id": "API_TEST_001",
        "age": 35,
        "income": 75000,
        "employment_type": "employed",
        "credit_score": 720,
        "loan_amount": 150000,
        "loan_tenure": 5,
        "existing_liabilities": 25000,
        "location": "urban",
    }

    response = client.post("/analyze-loan", json=applicant_data)

    assert response.status_code == 200
    data = response.json()

    # Verify response structure
    assert data["status"] == "success"
    assert data["applicant_id"] == "API_TEST_001"
    assert "profile_analysis" in data
    assert "financial_analysis" in data
    assert "decision_result" in data
    assert "compliance_result" in data

    print(f"✓ Valid request processed successfully")
    print(f"  Decision: {data['decision_result']['decision']}")
    print(f"  Risk Score: {data['decision_result']['risk_score']:.0f}/100")
    print(f"  Case ID: {data['compliance_result']['case_id']}")


def test_loan_analysis_missing_field():
    """Test loan analysis with missing required field."""
    print("\n[TEST 4] Missing Required Field Validation")
    print("-" * 80)

    app = create_api_gateway()
    client = TestClient(app)

    # Missing 'income' field
    incomplete_data = {
        "applicant_id": "API_TEST_002",
        "age": 35,
        # Missing: income
        "employment_type": "employed",
        "credit_score": 720,
        "loan_amount": 150000,
        "loan_tenure": 5,
        "existing_liabilities": 25000,
        "location": "urban",
    }

    response = client.post("/analyze-loan", json=incomplete_data)

    # Should return 422 (validation error)
    assert response.status_code == 422

    print(f"✓ Missing field validation working")
    print(f"  Status code: {response.status_code}")
    print(f"  Error properly rejected")


def test_loan_analysis_invalid_field_type():
    """Test loan analysis with invalid field type."""
    print("\n[TEST 5] Invalid Field Type Validation")
    print("-" * 80)

    app = create_api_gateway()
    client = TestClient(app)

    # Invalid credit_score (should be int, provide string)
    invalid_data = {
        "applicant_id": "API_TEST_003",
        "age": 35,
        "income": 75000,
        "employment_type": "employed",
        "credit_score": "not_a_number",  # Invalid
        "loan_amount": 150000,
        "loan_tenure": 5,
        "existing_liabilities": 25000,
        "location": "urban",
    }

    response = client.post("/analyze-loan", json=invalid_data)

    # Should return 422 (validation error)
    assert response.status_code == 422

    print(f"✓ Invalid field type validation working")
    print(f"  Status code: {response.status_code}")


def test_loan_analysis_out_of_range():
    """Test loan analysis with out-of-range values."""
    print("\n[TEST 6] Out-of-Range Value Validation")
    print("-" * 80)

    app = create_api_gateway()
    client = TestClient(app)

    # Age out of range (> 100)
    out_of_range_data = {
        "applicant_id": "API_TEST_004",
        "age": 150,  # Invalid - should be 18-100
        "income": 75000,
        "employment_type": "employed",
        "credit_score": 720,
        "loan_amount": 150000,
        "loan_tenure": 5,
        "existing_liabilities": 25000,
        "location": "urban",
    }

    response = client.post("/analyze-loan", json=out_of_range_data)

    # Should return 422 (validation error)
    assert response.status_code == 422

    print(f"✓ Out-of-range validation working")
    print(f"  Status code: {response.status_code}")


def test_response_structure_completeness():
    """Test that response has all required fields."""
    print("\n[TEST 7] Response Structure Completeness")
    print("-" * 80)

    app = create_api_gateway()
    client = TestClient(app)

    applicant_data = {
        "applicant_id": "API_TEST_007",
        "age": 35,
        "income": 75000,
        "employment_type": "employed",
        "credit_score": 720,
        "loan_amount": 150000,
        "loan_tenure": 5,
        "existing_liabilities": 25000,
        "location": "urban",
    }

    response = client.post("/analyze-loan", json=applicant_data)
    data = response.json()

    # Verify all response fields
    assert "status" in data
    assert "applicant_id" in data

    profile = data["profile_analysis"]
    assert "income_stability_score" in profile
    assert "employment_risk" in profile
    assert "credit_history" in profile
    assert "completeness" in profile

    financial = data["financial_analysis"]
    assert "debt_to_income_ratio" in financial
    assert "credit_risk_score" in financial
    assert "loan_risk_score" in financial
    assert "anomalies" in financial
    assert "reasoning" in financial

    decision = data["decision_result"]
    assert "decision" in decision
    assert "risk_score" in decision
    assert "confidence" in decision
    assert "decision_factors" in decision
    assert "explanation" in decision

    compliance = data["compliance_result"]
    assert "case_id" in compliance
    assert "timestamp" in compliance
    assert "action_taken" in compliance
    assert "notification" in compliance
    assert "summary" in compliance

    print(f"✓ Response structure complete")
    print(f"  All required fields present")


def test_multiple_requests():
    """Test multiple requests to API."""
    print("\n[TEST 8] Multiple Sequential Requests")
    print("-" * 80)

    app = create_api_gateway()
    client = TestClient(app)

    case_ids = []
    for i in range(3):
        applicant_data = {
            "applicant_id": f"API_TEST_{i:03d}",
            "age": 30 + i,
            "income": 70000 + (i * 5000),
            "employment_type": "employed",
            "credit_score": 700 + (i * 10),
            "loan_amount": 150000,
            "loan_tenure": 5,
            "existing_liabilities": 25000,
            "location": "urban",
        }

        response = client.post("/analyze-loan", json=applicant_data)
        assert response.status_code == 200

        data = response.json()
        case_id = data["compliance_result"]["case_id"]
        case_ids.append(case_id)
        print(f"  Request {i+1}: {applicant_data['applicant_id']} → {case_id}")

    # Verify all case IDs are unique
    assert len(case_ids) == len(set(case_ids)), "Case IDs should be unique"

    print(f"✓ Multiple requests processed successfully")
    print(f"✓ All case IDs unique")


def test_strong_applicant_via_api():
    """Test strong applicant through API."""
    print("\n[TEST 9] Strong Applicant Analysis")
    print("-" * 80)

    app = create_api_gateway()
    client = TestClient(app)

    strong_applicant = {
        "applicant_id": "STRONG_API",
        "age": 40,
        "income": 120000,
        "employment_type": "employed",
        "credit_score": 780,
        "loan_amount": 180000,
        "loan_tenure": 5,
        "existing_liabilities": 15000,
        "location": "urban",
    }

    response = client.post("/analyze-loan", json=strong_applicant)
    data = response.json()

    decision = data["decision_result"]["decision"]
    risk_score = data["decision_result"]["risk_score"]

    print(f"✓ Strong applicant processed")
    print(f"  Decision: {decision}")
    print(f"  Risk Score: {risk_score:.0f}/100")
    print(f"  Confidence: {data['decision_result']['confidence']:.0%}")


def test_weak_applicant_via_api():
    """Test weak applicant through API."""
    print("\n[TEST 10] Weak Applicant Analysis")
    print("-" * 80)

    app = create_api_gateway()
    client = TestClient(app)

    weak_applicant = {
        "applicant_id": "WEAK_API",
        "age": 24,
        "income": 35000,
        "employment_type": "unemployed",
        "credit_score": 590,
        "loan_amount": 100000,
        "loan_tenure": 10,
        "existing_liabilities": 45000,
        "location": "rural",
    }

    response = client.post("/analyze-loan", json=weak_applicant)
    data = response.json()

    decision = data["decision_result"]["decision"]
    risk_score = data["decision_result"]["risk_score"]

    print(f"✓ Weak applicant processed")
    print(f"  Decision: {decision}")
    print(f"  Risk Score: {risk_score:.0f}/100")
    print(f"  Notification: {data['compliance_result']['notification'][:60]}...")


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print(" " * 20 + "PHASE 11: FASTAPI GATEWAY TESTS")
    print("=" * 80)

    try:
        test_gateway_creation()
        test_health_check()
        test_loan_analysis_valid_request()
        test_loan_analysis_missing_field()
        test_loan_analysis_invalid_field_type()
        test_loan_analysis_out_of_range()
        test_response_structure_completeness()
        test_multiple_requests()
        test_strong_applicant_via_api()
        test_weak_applicant_via_api()

        print("\n" + "=" * 80)
        print(" " * 15 + "✓ ALL TESTS PASSED - FASTAPI GATEWAY WORKING!")
        print("=" * 80)
        print("\nFastAPI Gateway Summary:")
        print("  ✓ Gateway initializes successfully")
        print("  ✓ Health check endpoint working")
        print("  ✓ Valid requests processed successfully")
        print("  ✓ Missing field validation working")
        print("  ✓ Invalid type validation working")
        print("  ✓ Out-of-range validation working")
        print("  ✓ Response structure complete and correct")
        print("  ✓ Multiple requests handled")
        print("  ✓ Strong applicant analysis working")
        print("  ✓ Weak applicant analysis working")
        print("\nAPI Gateway Ready for Deployment")
        print("Run with: uvicorn src.gateway.fastapi_gateway:create_api_gateway --reload")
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
