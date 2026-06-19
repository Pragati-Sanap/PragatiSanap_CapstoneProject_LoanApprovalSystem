# PHASE 6: FINANCIAL RISK ANALYSIS AGENT

## Objective
Build **Agent 2** - the Financial Risk Analysis Agent. This agent performs deep financial analysis using applicant data and profile data from Agent 1. It calculates financial risk metrics and detects anomalies.

---

## SECTION 1: WHAT IS AGENT 2?

### Responsibility
Analyze applicant's financial situation to answer:
**"What is the financial risk? Are there any red flags or anomalies?"**

### Inputs
**From Applicant Data**:
```json
{
    "income": 75000,
    "existing_liabilities": 25000,
    "loan_amount": 150000,
    "loan_tenure": 5,
    "credit_score": 720
}
```

**From Agent 1 Output**:
```json
{
    "income_stability_score": 82,
    "employment_risk": 28,
    "credit_history_summary": "Good credit history (720/850). Low default risk."
}
```

### Outputs
```python
{
    "debt_to_income_ratio": 0.33,           # 0.0-1.0+ (as decimal)
    "credit_risk_score": 25,                 # 0-100
    "loan_risk_score": 35,                   # 0-100
    "anomalies": [],                         # List of detected anomalies
    "reasoning": "DTI is moderate at 33%. Credit score indicates good standing. Loan amount is appropriate for income level."
}
```

### Key Metrics Explained

#### 1. Debt-to-Income (DTI) Ratio
**What**: Monthly debt payments / Monthly gross income
**Formula**: Annual existing liabilities / Annual income
**Example**: $25,000 liabilities / $75,000 income = 0.33 (33%)

**Classification**:
- < 0.30: Low risk (less than 30% of income to debt)
- 0.30-0.50: Medium risk (30-50% of income to debt)
- > 0.50: High risk (more than 50% of income to debt)

#### 2. Credit Risk Score (0-100)
**What**: Risk based on credit score (inverse relationship)
**Logic**:
- 750+: 10 risk points (excellent = low risk)
- 700-749: 25 risk points (good = low risk)
- 650-699: 50 risk points (fair = moderate risk)
- < 650: 80 risk points (poor = high risk)

#### 3. Loan Risk Score (0-100)
**What**: Combined financial risk from multiple factors
**Composition** (weighted average):
- DTI Risk: 40% weight (how much debt already?)
- Credit Risk: 35% weight (payment history?)
- Tenure Risk: 25% weight (loan length?)

**Tenure Risk Calculation**:
- 3 years: 0.8x multiplier (shorter = less risk)
- 5 years: 1.0x multiplier (baseline)
- 10 years: 1.4x multiplier (longer = more risk)

#### 4. Anomaly Detection
**Red Flags**:
- Loan amount > 5x annual income (too much)
- DTI > 0.60 (already over-leveraged)
- Credit score < 600 (poor credit)

---

## SECTION 2: COMPLETE AGENT CODE

### File: `src/agents/financial_risk_agent.py`

```python
"""
Financial Risk Analysis Agent - Phase 6

Responsibility:
  Analyze applicant's financial risk based on debt, credit, and loan metrics.
  Detect financial anomalies and red flags.
  Provide financial reasoning for decision-making.

Inputs:
  - Applicant data (income, liabilities, loan details, credit score)
  - Profile analysis from Agent 1 (optional, for context)

Outputs:
  - Debt-to-Income Ratio (decimal, 0.0-1.0+)
  - Credit Risk Score (0-100)
  - Loan Risk Score (0-100)
  - Anomalies (list of red flags detected)
  - Reasoning (explanation of findings)
"""

from typing import Any, Dict, List
from src.utils.constants import (
    DTI_THRESHOLDS,
    DTI_RISK_MAPPING,
    CREDIT_RISK_MAPPING,
    LOAN_RISK_WEIGHTS,
    TENURE_RISK_FACTORS,
    ANOMALY_RULES,
)
from src.utils.logger import get_logger

logger = get_logger(__name__)


class FinancialRiskAgent:
    """
    Analyzes financial risk and detects anomalies.

    This is Agent 2 in the system. It processes applicant data to produce:
      - Debt-to-Income Ratio: Percentage of income going to debt
      - Credit Risk Score: Risk based on credit history
      - Loan Risk Score: Combined financial risk metric
      - Anomalies: Red flags or unusual patterns
      - Reasoning: Explanation of findings
    """

    def __init__(self):
        """Initialize the agent with logger."""
        self.logger = logger

    def process(self, applicant: Dict[str, Any], profile_analysis: Dict[str, Any] = None) -> Dict[str, Any]:
        """
        Main processing method - orchestrates all financial analysis.

        Args:
            applicant: Applicant data dictionary
            profile_analysis: Optional output from Agent 1 for context

        Returns:
            Dictionary with financial risk analysis results
        """
        applicant_id = applicant.get("applicant_id", "UNKNOWN")
        self.logger.info(f"Financial analysis for applicant: {applicant_id}")

        try:
            # Calculate all financial metrics
            dti_ratio = self.calculate_debt_to_income(applicant)
            credit_risk_score = self.calculate_credit_risk_score(applicant)
            loan_risk_score = self.calculate_loan_risk_score(applicant, dti_ratio, credit_risk_score)
            anomalies = self.detect_anomalies(applicant, dti_ratio, credit_risk_score)
            reasoning = self.generate_reasoning(dti_ratio, credit_risk_score, loan_risk_score, anomalies)

            # Assemble result
            result = {
                "debt_to_income_ratio": dti_ratio,
                "credit_risk_score": credit_risk_score,
                "loan_risk_score": loan_risk_score,
                "anomalies": anomalies,
                "reasoning": reasoning,
            }

            self.logger.info(f"Financial analysis complete for {applicant_id}")
            return result

        except Exception as e:
            self.logger.error(f"Error in financial analysis for {applicant_id}: {str(e)}")
            raise

    @staticmethod
    def calculate_debt_to_income(applicant: Dict[str, Any]) -> float:
        """
        Calculate Debt-to-Income (DTI) ratio.

        Formula:
          DTI = Existing Liabilities / Annual Income

        Returns:
          Decimal ratio (0.33 = 33%)

        Example:
          - $25,000 liabilities / $75,000 income = 0.33 (33% DTI)
          - Means 33% of annual income goes to existing debt
        """
        income = applicant.get("income", 1)  # Avoid division by zero
        existing_liabilities = applicant.get("existing_liabilities", 0)

        if income <= 0:
            logger.warning(f"Invalid income: {income}, using 1 to avoid division by zero")
            income = 1

        dti = existing_liabilities / income

        logger.debug(f"DTI: liabilities={existing_liabilities}, income={income}, ratio={dti:.2f}")
        return float(dti)

    @staticmethod
    def calculate_credit_risk_score(applicant: Dict[str, Any]) -> float:
        """
        Calculate credit risk score (0-100).

        Maps credit score to risk (inverse relationship):
          - Higher credit score = Lower risk
          - Lower credit score = Higher risk

        Mapping:
          - 750+: 10 risk (excellent)
          - 700-749: 25 risk (good)
          - 650-699: 50 risk (fair)
          - < 650: 80 risk (poor)

        Args:
            applicant: Applicant data dictionary

        Returns:
            Risk score 0-100 (higher = more risky)
        """
        credit_score = applicant.get("credit_score", 0)

        # Find appropriate risk mapping
        risk_score = 80  # Default to high risk
        for threshold in sorted(CREDIT_RISK_MAPPING.keys(), reverse=True):
            if credit_score >= threshold:
                risk_score = CREDIT_RISK_MAPPING[threshold]
                break

        logger.debug(f"Credit risk: score={credit_score}, risk={risk_score}")
        return float(risk_score)

    @staticmethod
    def calculate_loan_risk_score(
        applicant: Dict[str, Any],
        dti_ratio: float,
        credit_risk_score: float
    ) -> float:
        """
        Calculate overall loan risk score (0-100).

        Combines three weighted factors:
          1. DTI Risk (40% weight): How leveraged is the applicant?
          2. Credit Risk (35% weight): What's their payment history?
          3. Tenure Risk (25% weight): How long is the loan?

        Args:
            applicant: Applicant data dictionary
            dti_ratio: Debt-to-Income ratio (from calculate_debt_to_income)
            credit_risk_score: Credit risk (from calculate_credit_risk_score)

        Returns:
            Combined loan risk score 0-100
        """
        # Calculate DTI Risk component
        dti_risk = 0
        if dti_ratio < DTI_THRESHOLDS["low"]:
            dti_risk = DTI_RISK_MAPPING["low"]
        elif dti_ratio < DTI_THRESHOLDS["medium"]:
            dti_risk = DTI_RISK_MAPPING["medium"]
        else:
            dti_risk = DTI_RISK_MAPPING["high"]

        # Credit risk already calculated
        credit_risk = credit_risk_score

        # Calculate Tenure Risk component
        tenure = applicant.get("loan_tenure", 5)
        tenure_multiplier = TENURE_RISK_FACTORS.get(tenure, 1.0)
        
        # Base tenure risk
        base_tenure_risk = 50  # Medium baseline
        tenure_risk = base_tenure_risk * tenure_multiplier
        tenure_risk = max(0, min(100, tenure_risk))  # Clamp to 0-100

        # Weighted combination
        loan_risk = (
            dti_risk * LOAN_RISK_WEIGHTS["dti_risk"]
            + credit_risk * LOAN_RISK_WEIGHTS["credit_risk"]
            + tenure_risk * LOAN_RISK_WEIGHTS["tenure_risk"]
        )

        # Clamp to 0-100
        loan_risk = max(0, min(100, loan_risk))

        logger.debug(
            f"Loan risk: dti_risk={dti_risk:.0f}, credit_risk={credit_risk:.0f}, "
            f"tenure_risk={tenure_risk:.0f}, final={loan_risk:.0f}"
        )
        return float(loan_risk)

    @staticmethod
    def detect_anomalies(
        applicant: Dict[str, Any],
        dti_ratio: float,
        credit_risk_score: float
    ) -> List[str]:
        """
        Detect financial anomalies and red flags.

        Looks for unusual patterns that warrant attention.

        Red Flags:
          - Loan > 5x annual income (over-borrowing)
          - DTI > 0.60 (already over-leveraged)
          - Credit score < 600 (poor credit)

        Args:
            applicant: Applicant data dictionary
            dti_ratio: Debt-to-Income ratio
            credit_risk_score: Credit risk score

        Returns:
            List of anomaly strings detected
        """
        anomalies = []

        income = applicant.get("income", 1)
        loan_amount = applicant.get("loan_amount", 0)
        credit_score = applicant.get("credit_score", 0)

        # Check loan-to-income ratio
        if income > 0:
            loan_to_income = loan_amount / income
            if loan_to_income > ANOMALY_RULES["loan_to_income_ratio"]:
                anomalies.append(
                    f"ANOMALY: Loan amount (${loan_amount:,}) is {loan_to_income:.1f}x annual income (${income:,}). "
                    f"Exceeds 5x threshold."
                )

        # Check if already over-leveraged
        if dti_ratio > ANOMALY_RULES["dti_threshold"]:
            anomalies.append(
                f"ANOMALY: Debt-to-Income ratio ({dti_ratio:.1%}) exceeds 60% threshold. "
                f"Applicant is already heavily leveraged."
            )

        # Check for poor credit
        if credit_score < ANOMALY_RULES["low_credit_score"]:
            anomalies.append(
                f"ANOMALY: Credit score ({credit_score}) is below 600. "
                f"Poor credit history with high default risk."
            )

        logger.debug(f"Anomalies detected: {len(anomalies)} flags")
        return anomalies

    @staticmethod
    def generate_reasoning(
        dti_ratio: float,
        credit_risk_score: float,
        loan_risk_score: float,
        anomalies: List[str]
    ) -> str:
        """
        Generate natural language reasoning for the analysis.

        Produces human-readable explanation of financial findings.

        Args:
            dti_ratio: Debt-to-Income ratio
            credit_risk_score: Credit risk score (0-100)
            loan_risk_score: Loan risk score (0-100)
            anomalies: List of detected anomalies

        Returns:
            Natural language explanation of findings
        """
        # Classify DTI
        if dti_ratio < 0.30:
            dti_text = "low"
            dti_detail = f"at {dti_ratio:.1%} (excellent, under 30% threshold)"
        elif dti_ratio < 0.50:
            dti_text = "moderate"
            dti_detail = f"at {dti_ratio:.1%} (acceptable, 30-50% range)"
        else:
            dti_text = "high"
            dti_detail = f"at {dti_ratio:.1%} (concerning, over 50% threshold)"

        # Classify credit risk
        if credit_risk_score < 25:
            credit_text = "low"
        elif credit_risk_score < 50:
            credit_text = "moderate"
        else:
            credit_text = "high"

        # Classify loan risk
        if loan_risk_score < 30:
            loan_text = "low"
        elif loan_risk_score < 60:
            loan_text = "moderate"
        else:
            loan_text = "high"

        # Build reasoning
        reasoning = (
            f"DTI is {dti_text} {dti_detail}. "
            f"Credit risk is {credit_text} ({credit_risk_score:.0f}/100). "
            f"Overall loan risk is {loan_text} ({loan_risk_score:.0f}/100)."
        )

        # Add anomaly note if present
        if anomalies:
            reasoning += f" WARNING: {len(anomalies)} financial anomaly/anomalies detected."

        logger.debug(f"Reasoning: {reasoning}")
        return reasoning


def create_financial_risk_agent() -> FinancialRiskAgent:
    """
    Factory function to create a FinancialRiskAgent instance.

    Returns:
        FinancialRiskAgent instance
    """
    return FinancialRiskAgent()
```

---

## SECTION 3: TEST SUITE

### File: `test_phase6_agent.py`

```python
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
                for anomaly in anomalies:
                    print(f"        - {anomaly[:70]}...")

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
    assert profile_result["income_stability_score"] in range(0, 101)
    assert financial_result["debt_to_income_ratio"] > 0
    assert financial_result["loan_risk_score"] in range(0, 101)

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
```

---

## SECTION 4: KEY FORMULAS

### DTI Ratio Calculation
```
DTI = Existing Liabilities / Annual Income

Example:
  - Income: $75,000
  - Liabilities: $25,000
  - DTI: $25,000 / $75,000 = 0.33 (33%)
  
Classification:
  - < 0.30: Low risk
  - 0.30-0.50: Medium risk
  - > 0.50: High risk
```

### Credit Risk Score
```
Credit Score → Risk Mapping
  - 750+: 10 points (excellent credit)
  - 700-749: 25 points (good credit)
  - 650-699: 50 points (fair credit)
  - < 650: 80 points (poor credit)
```

### Loan Risk Score (Weighted Average)
```
Loan Risk = (DTI Risk × 0.40) + (Credit Risk × 0.35) + (Tenure Risk × 0.25)

Example:
  - DTI Risk: 20 points (low DTI)
  - Credit Risk: 25 points (good credit)
  - Tenure Risk: 50 points (5-year loan)
  
  Loan Risk = (20 × 0.40) + (25 × 0.35) + (50 × 0.25)
            = 8 + 8.75 + 12.5
            = 29.25 ≈ 29/100 (Low risk)
```

---

## SECTION 5: TRAINER QUESTIONS

### Q: "Why calculate DTI?"
A: "Debt-to-Income ratio shows how much of the applicant's income is already committed to debt payments. If someone already has 50% of their income going to debt, they can't afford more. It's a key measure of financial capacity."

### Q: "Why is credit risk score important?"
A: "Credit score reflects payment history. Someone with poor credit (< 650) has already defaulted or missed payments. This indicates they might do the same with a new loan. Credit risk is a predictor of default probability."

### Q: "How does loan risk combine multiple factors?"
A: "Each factor (DTI, credit, tenure) tells us something different. Weighted average lets us combine them fairly. DTI gets 40% because it directly impacts ability to pay. Credit gets 35% because it shows willingness to pay. Tenure gets 25% because loan length affects default probability."

### Q: "What anomalies do you detect?"
A: "Three red flags: 1) Loan amount > 5x income (over-borrowing), 2) DTI > 60% (already over-leveraged), 3) Credit < 600 (poor credit history). These are pattern indicators that warrant special attention."

### Q: "How does this agent improve on Agent 1?"
A: "Agent 1 looks at the applicant's profile in isolation. Agent 2 looks at the financial mechanics - how much debt, how risky the loan, what's the ratio. Agent 1 says 'is the person stable?', Agent 2 says 'can they afford it?'"

---

## PHASE 6 CHECKLIST

Before moving to Phase 7:

- [ ] `src/agents/financial_risk_agent.py` created (350+ lines)
- [ ] All 5 methods implemented and working
- [ ] Test file created and passes (7 test suites)
- [ ] Agent works with all 10 sample applicants
- [ ] DTI calculation verified
- [ ] Credit risk mapping verified
- [ ] Loan risk calculation verified
- [ ] Anomaly detection working
- [ ] Integrates with Agent 1 output
- [ ] Git commit prepared

---

## SUMMARY

**Agent 2** adds financial depth to Agent 1's profile analysis:
- **DTI Ratio**: Shows financial capacity
- **Credit Risk**: Shows payment willingness
- **Loan Risk**: Combined financial risk metric
- **Anomalies**: Red flags for manual review
- **Reasoning**: Explanation for downstream agents

This agent is ready to feed its analysis to **Agent 3** (Loan Decision Agent) in Phase 7.
