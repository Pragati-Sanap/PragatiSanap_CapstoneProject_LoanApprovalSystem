# PHASE 1: QUICK REFERENCE GUIDE

## 30-Second System Overview

```
User enters loan application
           ↓
    Streamlit UI
           ↓
    FastAPI Gateway
           ↓
    LangGraph Orchestrator
           ↓
     ┌─────┴──────┬──────────┬──────────┐
     ↓            ↓          ↓          ↓
  Agent 1       Agent 2    Agent 3    Agent 4
  Profile       Financial   Decision   Compliance
     ↓            ↓          ↓          ↓
     └─────┬──────┘          ↓          ↓
           ↓                 ↓          ↓
        ✓ Approve / ✗ Reject / 🔄 Review
           ↓                 ↓          ↓
    Output Decision + Reasoning + Audit Log
```

---

## 4 AGENTS AT A GLANCE

| Agent | What It Does | Key Output | Risk Range |
|-------|-----------|-----------|-----------|
| **Profile** | Analyzes applicant's personal & financial info | Income Stability Score, Employment Risk | 0-100 |
| **Financial** | Deep dive into debt, credit, loan metrics | DTI, Credit Risk, Loan Risk, Anomalies | 0-100 |
| **Decision** | Makes APPROVE/REJECT/REVIEW call | Decision + Risk Score + Confidence | Decision type |
| **Compliance** | Logs decision and prepares actions | Case ID, Notification, Audit Trail | Operational |

---

## DECISION RULES (SIMPLIFIED)

```
Strong Profile (✓ APPROVE)
├─ Income Stability > 80
├─ Credit Score > 700
├─ DTI < 40%
└─ Loan Risk < 30

Borderline Profile (🔄 REVIEW)
├─ Income Stability 60-80
├─ Credit Score 650-700
├─ DTI 40-50%
└─ Loan Risk 30-50

High Risk (✗ REJECT)
├─ Income Stability < 60
├─ Credit Score < 650
├─ DTI > 50%
└─ Loan Risk > 70
```

---

## KEY SCORING FORMULAS

### Income Stability Score (0-100)
```python
base_score = {
  "employed": 85,
  "self_employed": 65,
  "unemployed": 10
}

# Adjust for income level
if income < 30000:
    base_score -= 20
elif income > 100000:
    base_score += 5

return max(0, min(100, base_score))
```

### Employment Risk (0-100)
```python
base_risk = {
  "employed": 25,
  "self_employed": 45,
  "unemployed": 85
}

# Adjust for age
if age < 25:
    base_risk += 10
elif age > 60:
    base_risk += 15

return max(0, min(100, base_risk))
```

### Debt-to-Income (DTI)
```python
dti = existing_liabilities / annual_income

# Classification
if dti < 0.3:      # Low risk
if dti 0.3-0.5:    # Medium risk
if dti > 0.5:      # High risk
```

### Final Risk Score
```python
final_risk = average([
    100 - income_stability_score,
    employment_risk,
    credit_risk_score,
    loan_risk_score
])
```

---

## SAMPLE DATA STRUCTURE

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

---

## TYPICAL OUTPUT FLOW

### Input
```json
{
  "applicant_id": "APP001",
  "income": 75000,
  "employment_type": "employed",
  "credit_score": 720,
  ...
}
```

### Agent 1: Profile Analysis
```json
{
  "income_stability_score": 82,
  "employment_risk": 28,
  "credit_history": "Good credit history (720/850). Low default risk.",
  "completeness_score": 100
}
```

### Agent 2: Financial Risk Analysis
```json
{
  "debt_to_income_ratio": 0.33,
  "credit_risk_score": 25,
  "loan_risk_score": 35,
  "anomalies": []
}
```

### Agent 3: Decision
```json
{
  "decision": "APPROVE",
  "risk_score": 28,
  "confidence": 0.92,
  "decision_factors": [
    "Income stability is strong (82/100)",
    "Good credit history (720 score)",
    "Debt-to-income ratio is acceptable (33%)"
  ]
}
```

### Agent 4: Compliance
```json
{
  "case_id": "CASE-2024-06-19-001",
  "action_taken": "Application approved. Documents sent for final verification.",
  "notification": "Your loan application has been APPROVED.",
  "timestamp": "2024-06-19T10:35:00Z"
}
```

---

## TECH STACK CHOICES

| Layer | Technology | Why? |
|-------|-----------|------|
| UI | Streamlit | Simple, no web dev needed |
| Gateway | FastAPI | Lightweight, async, easy |
| Orchestration | LangGraph | Built for agent workflows |
| Data Access | MCP | Standard for LLM context |
| AI | Claude API | Powerful, accessible via SDK |
| Data Storage | JSON | No database needed for training |
| Language | Python | Best for AI/ML projects |

---

## COMMON TRAINER QUESTIONS

### Q1: Why 4 agents instead of 1?
**A**: Separation of concerns. Each agent has one responsibility:
- Profile Agent: Understand applicant
- Financial Agent: Analyze numbers
- Decision Agent: Make the call
- Compliance Agent: Log & notify

This makes it easy to test, modify, and explain each part independently.

### Q2: Why LangGraph?
**A**: It orchestrates agent workflows. It manages:
- Sequential execution (Agent 1 → Agent 2 → Agent 3 → Agent 4)
- Data passing between agents
- State management
- Error handling

### Q3: Why MCP?
**A**: Model Context Protocol standardizes how agents access data:
- ApplicantDB server: Provides applicant data
- RiskRulesDB server: Provides scoring rules
- Agents call these servers to get data they need

### Q4: How is decision making transparent?
**A**: Every score has a formula. Every decision has reasoning:
- Income Stability: (employment type × income level adjustment)
- Decision: IF (conditions) THEN (decision)
- Output: Lists exact factors that drove decision

### Q5: What if multiple applications arrive at same time?
**A**: Out of scope for training. System processes one at a time sequentially.

### Q6: How do you handle edge cases?
**A**: 
- Missing data: Completeness checker flags it
- Extreme values: Clamp scores to 0-100
- Tie situations: Default to REQUIRES_MANUAL_REVIEW

---

## TESTABLE SCENARIOS

### Scenario 1: Clear Approval
```
Input: 35-year-old, employed, income $75k, credit 720, DTI 33%
Expected: APPROVE, Risk Score ~28
```

### Scenario 2: Borderline Review
```
Input: 28-year-old, self-employed, income $55k, credit 680, DTI 45%
Expected: REQUIRES_MANUAL_REVIEW, Risk Score ~45
```

### Scenario 3: Clear Rejection
```
Input: 22-year-old, unemployed, income $0, credit 580, DTI 120%
Expected: REJECT, Risk Score ~85
```

---

## WHAT YOU SHOULD MEMORIZE

For trainer interview, be able to explain:

1. ✓ What each of 4 agents does (30 seconds each)
2. ✓ How Income Stability is calculated (2 sentences)
3. ✓ How Employment Risk is calculated (2 sentences)
4. ✓ How Debt-to-Income impacts decision (2 sentences)
5. ✓ When to APPROVE vs REJECT vs REVIEW (3 clear rules)
6. ✓ How LangGraph connects agents (1 sentence)
7. ✓ How MCP provides data access (1 sentence)
8. ✓ Why this is trainable but not production-ready (3 reasons)

---

## NEXT STEPS

✓ You now understand the business requirements
✓ You know what each agent produces
✓ You know the decision logic
✓ You can explain scoring formulas

**Ready for Phase 2? Yes!**

Next: Create detailed architecture diagrams and sequence flows.
