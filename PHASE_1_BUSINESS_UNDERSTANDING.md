# PHASE 1: BUSINESS UNDERSTANDING

## Objective
Understand the **what**, **why**, and **scope** of the loan approval system before writing any code. This phase creates the foundation for all architecture and design decisions.

---

## SECTION 1: FUNCTIONAL REQUIREMENTS

### What the System Must Do

#### **1. Accept Loan Application Input**
The system receives a loan application with the following information:
```json
{
  "applicant_id": "APP001",
  "age": 35,
  "income": 75000,
  "employment_type": "employed",
  "credit_score": 720,
  "loan_amount": 150000,
  "loan_tenure": 5,
  "existing_liabilities": 25000,
  "location": "urban",
  "timestamp": "2024-06-19T10:30:00Z"
}
```

**Why?** Banking systems need complete applicant information to make informed decisions.

---

#### **2. Analyze Applicant Profile**
**Agent Responsibility**: Applicant Profile Agent

The system must:
- ✓ Fetch applicant's personal and financial information
- ✓ Calculate **Income Stability Score** (0-100)
- ✓ Calculate **Employment Risk** (0-100)
- ✓ Summarize **Credit History** (text assessment)
- ✓ Validate data **Completeness** (all required fields present)

**Business Rules for Scoring**:
```
Income Stability Score:
  - Employed: 80-90 points (stable)
  - Self-employed: 60-70 points (variable income)
  - Unemployed: 10 points (unstable)
  - Income < $30k: -20 points penalty
  - Income > $100k: +5 points bonus
  - Final: Clamp to 0-100

Employment Risk (0-100, higher = worse):
  - Employed: 25 points (low risk)
  - Self-employed: 45 points (medium risk)
  - Unemployed: 85 points (high risk)
  - Age < 25: +10 points (job hopping risk)
  - Age > 60: +15 points (retirement risk)
  - Final: Clamp to 0-100

Credit History:
  - 750+: "Excellent credit history. Minimal default risk."
  - 700-749: "Good credit history. Low default risk."
  - 650-699: "Fair credit history. Moderate default risk."
  - < 650: "Poor credit history. High default risk."
```

**Example Output**:
```json
{
  "income_stability_score": 82,
  "employment_risk": 28,
  "credit_history": "Good credit history (720/850). Low default risk.",
  "completeness": {
    "is_complete": true,
    "missing_fields": [],
    "completeness_score": 100
  }
}
```

---

#### **3. Analyze Financial Risk**
**Agent Responsibility**: Financial Risk Analysis Agent

The system must:
- ✓ Calculate **Debt-to-Income Ratio** (existing liabilities / monthly income)
- ✓ Calculate **Credit Risk Score** (based on credit score)
- ✓ Calculate **Loan Risk Score** (based on loan amount, tenure, DTI)
- ✓ Detect **Financial Anomalies** (unusual patterns)
- ✓ Provide **Reasoning** (explanation of findings)

**Business Rules**:
```
Debt-to-Income (DTI) Ratio:
  DTI = Existing Liabilities / Annual Income
  - DTI < 0.3: Low risk (< 30% of income goes to debt)
  - DTI 0.3-0.5: Medium risk (30-50% of income)
  - DTI > 0.5: High risk (> 50% of income)

Credit Risk Score (0-100):
  - Credit Score 750+: Risk = 10
  - Credit Score 700-749: Risk = 25
  - Credit Score 650-699: Risk = 50
  - Credit Score < 650: Risk = 80

Loan Risk Score (0-100):
  Combines: DTI risk + Credit risk + Loan tenure
  - Longer tenure = more risk
  - Higher loan amount = more risk
  - Higher DTI = more risk

Anomaly Detection:
  - Loan > 5x annual income = FLAG
  - DTI > 0.6 = FLAG
  - Credit score gap (requested to current) = FLAG
```

**Example Output**:
```json
{
  "debt_to_income_ratio": 0.33,
  "credit_risk_score": 25,
  "loan_risk_score": 35,
  "anomalies": [],
  "reasoning": "DTI is moderate at 33%. Credit score is good. Loan amount is reasonable for income level."
}
```

---

#### **4. Make Loan Decision**
**Agent Responsibility**: Loan Decision Agent

The system must:
- ✓ Synthesize all analysis data
- ✓ Apply decision logic to make final decision
- ✓ Output: **APPROVE** / **REJECT** / **REQUIRES_MANUAL_REVIEW**
- ✓ Calculate **Risk Score** (combined metric)
- ✓ Calculate **Confidence** (how sure we are)
- ✓ List **Decision Factors** (what drove the decision)
- ✓ Provide **Explanation** (reasoning)

**Decision Logic**:
```
IF Income Stability Score > 80 AND Credit Score > 700 AND DTI < 0.4 AND Loan Risk < 30:
  → APPROVE (Low risk application)

ELSE IF Income Stability Score > 60 AND Credit Score > 650 AND DTI < 0.5 AND Loan Risk < 50:
  → REQUIRES_MANUAL_REVIEW (Medium risk, needs human judgment)

ELSE IF Credit Score < 600 OR Employment Risk > 75 OR DTI > 0.6 OR Loan Risk > 70:
  → REJECT (High risk application)

ELSE:
  → REQUIRES_MANUAL_REVIEW (Default: ambiguous case)
```

**Risk Score Calculation**:
```
Risk Score = Average of:
  - Income Stability Score (inverted: 100 - score)
  - Employment Risk
  - Credit Risk Score
  - Loan Risk Score

Final: Clamp to 0-100 (lower = better)
```

**Example Output**:
```json
{
  "decision": "APPROVE",
  "risk_score": 28,
  "confidence": 0.92,
  "decision_factors": [
    "Income stability is strong (82/100)",
    "Good credit history (720 score)",
    "Debt-to-income ratio is acceptable (33%)",
    "Loan risk is moderate (35/100)"
  ],
  "explanation": "Application qualifies for approval. Income is stable, credit history is good, and debt obligations are manageable."
}
```

---

#### **5. Log Decision & Prepare Actions**
**Agent Responsibility**: Compliance & Action Agent

The system must:
- ✓ Log the decision to a case file
- ✓ Generate **Case ID** (unique identifier)
- ✓ Record **Timestamp** (when decision was made)
- ✓ Create **Action Summary** (what happens next)
- ✓ Prepare **Notification** (what to tell applicant)

**Example Output**:
```json
{
  "case_id": "CASE-2024-06-19-001",
  "timestamp": "2024-06-19T10:35:00Z",
  "action_taken": "Application approved. Documents sent for final verification.",
  "notification": "Your loan application has been APPROVED. Please check your email for next steps.",
  "summary": "Loan of $150,000 for 5 years approved for applicant APP001. Risk score: 28. All documents to be signed within 7 days."
}
```

---

## SECTION 2: NON-FUNCTIONAL REQUIREMENTS

### How the System Should Behave

#### **1. Performance**
- ✓ Single application processed in < 5 seconds (end-to-end)
- ✓ Decision provided within reasonable time
- ✓ No complex ML models (rule-based logic only)

#### **2. Reliability**
- ✓ System gracefully handles missing data
- ✓ Validation checks catch incomplete applications
- ✓ All decisions are logged and auditable

#### **3. Explainability**
- ✓ Every score has transparent calculation
- ✓ Every decision has clear reasoning
- ✓ Trainer can ask "why APPROVE?" and get clear answer

#### **4. Scalability**
- ✓ Works with 10 applications (test data)
- ✓ Easy to add new business rules
- ✓ Structure supports future agent additions

#### **5. Usability**
- ✓ Simple Streamlit UI (non-technical user can use it)
- ✓ Clear input forms and output displays
- ✓ Visual decision indicators (✓ APPROVED, ✗ REJECTED, 🔄 REVIEW)

#### **6. Maintainability**
- ✓ Code is well-commented
- ✓ Each agent has single responsibility
- ✓ Business rules are easy to modify
- ✓ No hard-coded values (use config files)

---

## SECTION 3: ARCHITECTURE ASSUMPTIONS

### Key Assumptions We're Making

#### **1. Data Assumptions**
- ✓ Applicant data is always valid JSON format
- ✓ All required fields are provided
- ✓ Credit scores are between 300-850 (standard US range)
- ✓ Income is annual, in USD

#### **2. Business Assumptions**
- ✓ We use rule-based logic, not ML models
- ✓ Rules are simple and deterministic
- ✓ No real bank data (sample data only)
- ✓ This is for training, not production use

#### **3. Technical Assumptions**
- ✓ Python 3.10+ is available
- ✓ Claude API is accessible (via Anthropic SDK)
- ✓ System runs locally (no cloud deployment)
- ✓ No database required (JSON files suffice)

#### **4. Agent Assumptions**
- ✓ Agents run sequentially (not parallel)
- ✓ Each agent produces structured output
- ✓ Agents don't modify the same data
- ✓ LangGraph manages agent orchestration

#### **5. User Assumptions**
- ✓ Users are bank employees (non-technical)
- ✓ Users input one application at a time
- ✓ Users want quick decision + reasoning
- ✓ Users can export results for audit

---

## SECTION 4: PROJECT SCOPE

### What We WILL Build
✓ Complete 4-agent system (Profile, Financial, Decision, Compliance)
✓ MCP servers for data access
✓ LangGraph orchestrator
✓ FastAPI gateway
✓ Streamlit user interface
✓ Sample test data (10 loan applications)
✓ Decision logging and audit trail
✓ Clear architecture explanation for trainer

### What We WON'T Build (Out of Scope)
✗ Real machine learning models
✗ Production database (SQL, MongoDB, etc.)
✗ User authentication/authorization
✗ Real payment processing
✗ Mobile application
✗ Multi-user concurrent processing
✗ Cloud deployment (AWS, Azure, GCP)
✗ Advanced security features
✗ Compliance with real banking regulations (PCI-DSS, etc.)

---

## SECTION 5: USE CASES

### Use Case 1: Standard Approval Flow
**Actor**: Bank Employee
**Scenario**:
1. Employee opens Streamlit UI
2. Enters applicant information (or selects from sample data)
3. Clicks "Analyze Application"
4. System processes through all 4 agents
5. System displays decision with explanation
6. Employee reviews and approves the automated decision
7. System logs the case for audit

**Expected Output**: APPROVE + Risk Score + Reasoning

---

### Use Case 2: Borderline Application
**Actor**: Bank Employee
**Scenario**:
1. Employee submits application with moderate income and fair credit
2. System analyzes through all agents
3. Decision is ambiguous (some factors positive, some negative)
4. System recommends REQUIRES_MANUAL_REVIEW
5. Employee manually reviews the detailed analysis
6. Employee makes final decision (Approve/Reject)
7. System logs employee's override decision

**Expected Output**: REQUIRES_MANUAL_REVIEW + Analysis Details for Manual Review

---

### Use Case 3: High-Risk Rejection
**Actor**: Bank Employee
**Scenario**:
1. Employee submits high-risk application (unemployed, poor credit, high DTI)
2. System quickly identifies red flags
3. System recommends REJECT
4. Employee sees clear reasoning for rejection
5. Employee can optionally override (create special case)
6. System logs the decision

**Expected Output**: REJECT + Clear Rejection Reasons

---

## SECTION 6: DATA MODEL

### Core Applicant Object
```json
{
  "applicant_id": "APP001",
  "age": 35,
  "income": 75000,
  "employment_type": "employed|self_employed|unemployed",
  "credit_score": 720,
  "loan_amount": 150000,
  "loan_tenure": 5,
  "existing_liabilities": 25000,
  "location": "urban|rural|suburban",
  "timestamp": "2024-06-19T10:30:00Z"
}
```

### Analysis Output Object
```json
{
  "applicant_id": "APP001",
  "profile_analysis": { ... },
  "financial_analysis": { ... },
  "decision": { ... },
  "compliance_log": { ... },
  "case_id": "CASE-2024-06-19-001",
  "processed_at": "2024-06-19T10:35:00Z"
}
```

---

## SECTION 7: TRAINER EVALUATION CRITERIA

Your trainer will likely assess:

### ✓ Functional Completeness
- Does the system handle all 4 agents?
- Does it make decisions correctly?
- Does it handle all decision types (Approve/Reject/Review)?

### ✓ Architectural Understanding
- Can you explain the flow?
- Can you explain each agent's role?
- Can you explain LangGraph orchestration?
- Can you explain MCP communication?

### ✓ Code Quality
- Is code clean and well-organized?
- Is each component well-documented?
- Are business rules clear and modifiable?

### ✓ Demonstration Ability
- Can you run the system?
- Can you show decision-making?
- Can you explain why each decision was made?

### ✓ Problem Solving
- Can you troubleshoot issues?
- Do you understand when something goes wrong?
- Can you modify rules if asked?

---

## SECTION 8: KEY METRICS TO TRACK

### Decision Metrics
- **Average Risk Score**: Should be ~40-50 for mixed data
- **Approval Rate**: Should be ~40-50% (realistic banking rate)
- **Review Rate**: Should be ~20-30% (borderline cases)
- **Rejection Rate**: Should be ~20-30% (high-risk cases)

### Performance Metrics
- **Processing Time**: Should be < 5 seconds
- **Success Rate**: 100% (no failures)
- **Data Quality**: 100% (all applications complete)

---

## SECTION 9: QUESTIONS TO ASK YOURSELF

Before moving to Phase 2, make sure you understand:

1. ✓ What does "Income Stability Score" mean and how is it calculated?
2. ✓ What's the difference between "Employment Risk" and "Credit Risk"?
3. ✓ Why do we need 4 agents instead of 1 big agent?
4. ✓ When should an application be REVIEWED vs REJECTED?
5. ✓ Why is MCP useful for this system?
6. ✓ Why do we need LangGraph to orchestrate agents?
7. ✓ How is the final Risk Score calculated?
8. ✓ What's the Debt-to-Income ratio and why does it matter?

---

## SECTION 10: READY FOR PHASE 2?

✓ You understand the 4 agents and their responsibilities
✓ You know what inputs the system takes
✓ You know what outputs each agent produces
✓ You understand the decision logic
✓ You can explain to the trainer WHY each decision was made
✓ You understand the business rules and scoring

**Next**: Move to Phase 2 - Architecture Design

---

## KEY TAKEAWAYS

1. **This is a Demo System**: Rule-based, not ML-based. Easy to explain and modify.
2. **4 Specialized Agents**: Each has a single responsibility. Easy to test independently.
3. **Transparent Decision Logic**: Every score, every decision has clear reasoning.
4. **Training Focus**: The goal is to demonstrate Agentic AI concepts, not build real banking software.
5. **Explainability First**: Trainer wants to understand HOW and WHY, not just get an answer.

You're now ready to understand the architecture. Proceed to Phase 2!
