#!/usr/bin/env python3
"""
Test Phase 9: MCP Servers

Tests the ApplicantDB and RiskRulesDB servers.
Verifies data access and business rules distribution.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.mcp_servers.applicant_db_server import ApplicantDBServer
from src.mcp_servers.risk_rules_db_server import RiskRulesDBServer
from src.utils.data_loader import get_all_applicants


def test_applicant_db_initialization():
    """Test ApplicantDB server initialization."""
    print("\n[TEST 1] ApplicantDB Server Initialization")
    print("-" * 80)

    server = ApplicantDBServer("data/sample_applicants.json")
    assert server is not None
    assert server.logger is not None
    assert len(server.applicants) > 0

    print(f"✓ ApplicantDB initialized with {len(server.applicants)} applicants")


def test_get_applicant():
    """Test getting a single applicant."""
    print("\n[TEST 2] Get Single Applicant")
    print("-" * 80)

    server = ApplicantDBServer("data/sample_applicants.json")
    applicant = server.get_applicant("APP001")

    assert applicant is not None
    assert "applicant_id" in applicant
    assert applicant["applicant_id"] == "APP001"
    assert "income" in applicant
    assert "credit_score" in applicant

    print(f"✓ Retrieved applicant: {applicant['applicant_id']}")
    print(f"  Income: ${applicant['income']:,}")
    print(f"  Credit Score: {applicant['credit_score']}")


def test_get_all_applicants():
    """Test getting all applicants."""
    print("\n[TEST 3] Get All Applicants")
    print("-" * 80)

    server = ApplicantDBServer("data/sample_applicants.json")
    result = server.get_all_applicants()

    assert "total" in result
    assert "applicants" in result
    assert result["total"] == 10
    assert len(result["applicants"]) == 10

    print(f"✓ Retrieved all applicants: {result['total']} total")
    for i, app in enumerate(result["applicants"][:3], 1):
        print(f"  {i}. {app['applicant_id']} - Income: ${app['income']:,}")
    print(f"  ... and {result['total'] - 3} more")


def test_search_by_employment_type():
    """Test searching applicants by employment type."""
    print("\n[TEST 4] Search by Employment Type")
    print("-" * 80)

    server = ApplicantDBServer("data/sample_applicants.json")

    # Search for employed
    employed = server.get_applicants_by_criteria(employment_type="employed")
    assert employed["total"] > 0
    print(f"✓ Employed applicants: {employed['total']}")
    for app in employed["results"][:2]:
        print(f"  - {app['applicant_id']}: {app['employment_type']}")

    # Search for self-employed
    self_employed = server.get_applicants_by_criteria(employment_type="self_employed")
    print(f"✓ Self-employed applicants: {self_employed['total']}")

    # Search for unemployed
    unemployed = server.get_applicants_by_criteria(employment_type="unemployed")
    print(f"✓ Unemployed applicants: {unemployed['total']}")


def test_search_by_income_range():
    """Test searching applicants by income range."""
    print("\n[TEST 5] Search by Income Range")
    print("-" * 80)

    server = ApplicantDBServer("data/sample_applicants.json")

    # High earners (> $80k)
    high_earners = server.get_applicants_by_criteria(min_income=80000)
    print(f"✓ High earners (>$80k): {high_earners['total']}")
    for app in high_earners["results"][:2]:
        print(f"  - {app['applicant_id']}: ${app['income']:,}")

    # Mid range ($40k - $80k)
    mid_range = server.get_applicants_by_criteria(min_income=40000, max_income=80000)
    print(f"✓ Mid-range ($40k-$80k): {mid_range['total']}")

    # Low income (< $40k)
    low_income = server.get_applicants_by_criteria(max_income=40000)
    print(f"✓ Low income (<$40k): {low_income['total']}")


def test_risk_rules_db_initialization():
    """Test RiskRulesDB server initialization."""
    print("\n[TEST 6] RiskRulesDB Server Initialization")
    print("-" * 80)

    server = RiskRulesDBServer()
    assert server is not None
    assert server.logger is not None

    print("✓ RiskRulesDB initialized successfully")


def test_get_income_stability_rules():
    """Test getting income stability rules."""
    print("\n[TEST 7] Get Income Stability Rules")
    print("-" * 80)

    server = RiskRulesDBServer()
    rules = server.get_income_stability_rules()

    assert "rules" in rules
    assert "employed" in rules["rules"]
    assert "self_employed" in rules["rules"]

    print(f"✓ Income Stability Rules:")
    for key, value in rules["rules"].items():
        print(f"  {key}: {value}")


def test_get_employment_risk_rules():
    """Test getting employment risk rules."""
    print("\n[TEST 8] Get Employment Risk Rules")
    print("-" * 80)

    server = RiskRulesDBServer()
    rules = server.get_employment_risk_rules()

    assert "rules" in rules
    assert "employed" in rules["rules"]

    print(f"✓ Employment Risk Rules retrieved")
    print(f"  Total employment types: {len(rules['rules'])}")


def test_get_dti_thresholds():
    """Test getting DTI thresholds."""
    print("\n[TEST 9] Get DTI Thresholds")
    print("-" * 80)

    server = RiskRulesDBServer()
    thresholds = server.get_dti_thresholds()

    assert "thresholds" in thresholds
    assert "low" in thresholds["thresholds"]
    assert "medium" in thresholds["thresholds"]
    assert "high" in thresholds["thresholds"]

    print(f"✓ DTI Thresholds:")
    for level, threshold in thresholds["thresholds"].items():
        print(f"  {level}: {threshold:.1%}")


def test_get_credit_risk_mapping():
    """Test getting credit risk mapping."""
    print("\n[TEST 10] Get Credit Risk Mapping")
    print("-" * 80)

    server = RiskRulesDBServer()
    mapping = server.get_credit_risk_mapping()

    assert "mapping" in mapping
    assert len(mapping["mapping"]) > 0

    print(f"✓ Credit Risk Mapping:")
    for credit_score, risk_value in sorted(mapping["mapping"].items(), reverse=True):
        if credit_score == 0:
            print(f"  Score < 650: Risk {risk_value}/100")
        else:
            print(f"  Score {credit_score}+: Risk {risk_value}/100")


def test_get_loan_risk_weights():
    """Test getting loan risk weights."""
    print("\n[TEST 11] Get Loan Risk Weights")
    print("-" * 80)

    server = RiskRulesDBServer()
    weights = server.get_loan_risk_weights()

    assert "weights" in weights
    assert "dti_risk" in weights["weights"]
    assert "credit_risk" in weights["weights"]
    assert "tenure_risk" in weights["weights"]

    print(f"✓ Loan Risk Weights:")
    for component, weight in weights["weights"].items():
        print(f"  {component}: {weight:.0%}")


def test_get_decision_rules():
    """Test getting decision rules."""
    print("\n[TEST 12] Get Decision Rules")
    print("-" * 80)

    server = RiskRulesDBServer()
    rules = server.get_decision_rules()

    assert "rules" in rules
    assert "APPROVE" in rules["rules"]
    assert "REJECT" in rules["rules"]
    assert "MANUAL_REVIEW" in rules["rules"]

    print(f"✓ Decision Rules:")
    for decision, rule in rules["rules"].items():
        print(f"  {decision}: {list(rule.keys())}")


def test_get_all_rules():
    """Test getting all rules at once."""
    print("\n[TEST 13] Get All Rules")
    print("-" * 80)

    server = RiskRulesDBServer()
    all_rules = server.get_all_rules()

    assert "income_stability" in all_rules
    assert "employment_risk" in all_rules
    assert "dti_thresholds" in all_rules
    assert "credit_risk_mapping" in all_rules
    assert "loan_risk_weights" in all_rules
    assert "decision_rules" in all_rules

    print(f"✓ All rules loaded: {len(all_rules)} rule categories")
    for category in all_rules.keys():
        print(f"  - {category}")


def test_validate_rule_request():
    """Test validating rule requests."""
    print("\n[TEST 14] Validate Rule Requests")
    print("-" * 80)

    server = RiskRulesDBServer()

    # Valid requests
    valid_requests = [
        "income_stability",
        "employment_risk",
        "dti_thresholds",
        "credit_risk_mapping",
        "loan_risk_weights",
        "decision_rules",
        "all"
    ]

    for rule_name in valid_requests:
        result = server.validate_rule_request(rule_name)
        assert "error" not in result
        print(f"✓ Valid rule: {rule_name}")

    # Invalid request
    result = server.validate_rule_request("nonexistent_rule")
    assert "error" in result
    print(f"✓ Invalid rule correctly rejected: nonexistent_rule")


def test_server_integration():
    """Test servers working together."""
    print("\n[TEST 15] Server Integration")
    print("-" * 80)

    applicant_db = ApplicantDBServer("data/sample_applicants.json")
    risk_rules_db = RiskRulesDBServer()

    # Get an applicant
    applicant = applicant_db.get_applicant("APP001")
    print(f"✓ Retrieved applicant: {applicant['applicant_id']}")

    # Get rules for that applicant
    rules = risk_rules_db.get_decision_rules()
    print(f"✓ Retrieved decision rules")

    # Verify consistency
    assert applicant["credit_score"] > 0
    assert rules["rules"] is not None

    print(f"✓ Both servers working together successfully")


def main():
    """Run all tests."""
    print("\n" + "=" * 80)
    print(" " * 20 + "PHASE 9: MCP SERVERS TESTS")
    print("=" * 80)

    try:
        test_applicant_db_initialization()
        test_get_applicant()
        test_get_all_applicants()
        test_search_by_employment_type()
        test_search_by_income_range()
        test_risk_rules_db_initialization()
        test_get_income_stability_rules()
        test_get_employment_risk_rules()
        test_get_dti_thresholds()
        test_get_credit_risk_mapping()
        test_get_loan_risk_weights()
        test_get_decision_rules()
        test_get_all_rules()
        test_validate_rule_request()
        test_server_integration()

        print("\n" + "=" * 80)
        print(" " * 12 + "✓ ALL TESTS PASSED - MCP SERVERS WORKING!")
        print("=" * 80)
        print("\nMCP Server Summary:")
        print("  ✓ ApplicantDB Server initialized")
        print("  ✓ Get single applicant working")
        print("  ✓ Get all applicants working")
        print("  ✓ Search by employment type working")
        print("  ✓ Search by income range working")
        print("  ✓ RiskRulesDB Server initialized")
        print("  ✓ All rule types retrievable")
        print("  ✓ Rule validation working")
        print("  ✓ Servers integrate successfully")
        print("\nData Access Layer Ready for LangGraph Integration")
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
