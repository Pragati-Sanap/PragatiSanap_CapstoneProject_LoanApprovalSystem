"""
Constants and configuration values for the loan approval system.

This file contains all business rules, thresholds, and constants used throughout
the application. Centralizing these makes it easy to modify business logic.
"""

# =============================================================================
# Income Stability Scoring
# =============================================================================

INCOME_STABILITY_SCORES = {
    "employed": 85,
    "self_employed": 65,
    "unemployed": 10,
}

INCOME_STABILITY_ADJUSTMENTS = {
    "low_income_threshold": 30000,        # Income < this: -20 points
    "low_income_penalty": -20,
    "high_income_threshold": 100000,      # Income > this: +5 points
    "high_income_bonus": 5,
}

# =============================================================================
# Employment Risk Scoring
# =============================================================================

EMPLOYMENT_RISK_SCORES = {
    "employed": 25,          # Low risk
    "self_employed": 45,     # Medium risk
    "unemployed": 85,        # High risk
}

EMPLOYMENT_RISK_ADJUSTMENTS = {
    "young_age_threshold": 25,    # Age < this: +10 points
    "young_age_penalty": 10,
    "senior_age_threshold": 60,   # Age > this: +15 points
    "senior_age_penalty": 15,
}

# =============================================================================
# Credit Risk Scoring
# =============================================================================

CREDIT_RISK_MAPPING = {
    750: 10,      # 750+ score = 10 risk
    700: 25,      # 700-749 score = 25 risk
    650: 50,      # 650-699 score = 50 risk
    0: 80,        # < 650 score = 80 risk
}

CREDIT_HISTORY_SUMMARY_MAP = {
    750: "Excellent credit history ({}). Minimal default risk.",
    700: "Good credit history ({}). Low default risk.",
    650: "Fair credit history ({}). Moderate default risk.",
    0: "Poor credit history ({}). High default risk.",
}

# =============================================================================
# Debt-to-Income (DTI) Risk Classification
# =============================================================================

DTI_THRESHOLDS = {
    "low": 0.30,      # DTI < 0.30 = low risk
    "medium": 0.50,   # DTI 0.30-0.50 = medium risk
    "high": 1.0,      # DTI > 0.50 = high risk
}

DTI_RISK_MAPPING = {
    "low": 20,        # DTI < 0.30 = 20 risk points
    "medium": 45,     # DTI 0.30-0.50 = 45 risk points
    "high": 80,       # DTI > 0.50 = 80 risk points
}

# =============================================================================
# Loan Risk Scoring
# =============================================================================

LOAN_RISK_WEIGHTS = {
    "dti_risk": 0.40,       # 40% weight to DTI
    "credit_risk": 0.35,    # 35% weight to credit risk
    "tenure_risk": 0.25,    # 25% weight to tenure (longer = more risk)
}

TENURE_RISK_FACTORS = {
    3: 0.8,   # 3 year loan = 0.8x risk multiplier
    5: 1.0,   # 5 year loan = 1.0x risk multiplier (baseline)
    10: 1.4,  # 10 year loan = 1.4x risk multiplier
}

# =============================================================================
# Anomaly Detection Rules
# =============================================================================

ANOMALY_RULES = {
    "loan_to_income_ratio": 5.0,    # Flag if loan > 5x annual income
    "dti_threshold": 0.60,           # Flag if DTI > 0.60
    "low_credit_score": 600,         # Flag if credit score < 600
}

# =============================================================================
# Decision Rules (Primary Logic)
# =============================================================================

DECISION_RULES = {
    "APPROVE": {
        "income_stability_min": 80,
        "credit_score_min": 700,
        "dti_max": 0.40,
        "loan_risk_max": 30,
    },
    "MANUAL_REVIEW": {
        "income_stability_min": 60,
        "credit_score_min": 650,
        "dti_max": 0.50,
        "loan_risk_max": 50,
    },
    "REJECT": {
        "credit_score_max": 600,
        "employment_risk_max": 75,
        "dti_max": 0.60,
        "loan_risk_max": 70,
    },
}

# =============================================================================
# Final Risk Score Calculation
# =============================================================================

FINAL_RISK_SCORE_WEIGHTS = {
    "income_stability": 0.25,    # Inverted (100 - score)
    "employment_risk": 0.25,
    "credit_risk": 0.25,
    "loan_risk": 0.25,
}

# =============================================================================
# Required Fields for Applicant
# =============================================================================

REQUIRED_APPLICANT_FIELDS = [
    "applicant_id",
    "age",
    "income",
    "employment_type",
    "credit_score",
    "loan_amount",
    "loan_tenure",
    "existing_liabilities",
    "location",
]

# =============================================================================
# Valid Values for Categorical Fields
# =============================================================================

VALID_EMPLOYMENT_TYPES = ["employed", "self_employed", "unemployed"]
VALID_LOCATIONS = ["urban", "rural", "suburban"]

# =============================================================================
# Confidence Calculation
# =============================================================================

CONFIDENCE_THRESHOLDS = {
    "high": 0.85,       # > 85% = high confidence
    "medium": 0.65,     # 65-85% = medium confidence
    "low": 0.0,         # < 65% = low confidence
}

# =============================================================================
# System Configuration
# =============================================================================

API_VERSION = "1.0.0"
MAX_PROCESSING_TIME = 5.0  # seconds
MODEL_NAME = "claude-3-5-sonnet-20241022"
MODEL_MAX_TOKENS = 1024

# =============================================================================
# Logging Configuration
# =============================================================================

LOG_LEVEL = "INFO"
LOG_FORMAT = "%(asctime)s - %(name)s - %(levelname)s - %(message)s"
LOG_FILE = "logs/app.log"

# =============================================================================
# Case ID Generation
# =============================================================================

CASE_ID_PREFIX = "CASE"
CASE_ID_FORMAT = "{prefix}-{date}-{number:03d}"  # CASE-2024-06-19-001
