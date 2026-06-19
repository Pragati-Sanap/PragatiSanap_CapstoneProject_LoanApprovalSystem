# PHASE 2: ARCHITECTURE VISUAL REFERENCE

## System Architecture (Simple Version)

```
╔═════════════════════════════════════════════════════════╗
║               STREAMLIT UI (Port 8501)                 ║
║            Bank Employee Interface                      ║
║  Input Form → Submit Button → Display Results          ║
╚═════════════════════════════════════════════════════════╝
                        ↓ HTTP POST
                  /analyze-loan endpoint
                        ↓
╔═════════════════════════════════════════════════════════╗
║           FASTAPI GATEWAY (Port 8000)                   ║
║     Validate Input → Call Orchestrator → Format Result ║
╚═════════════════════════════════════════════════════════╝
                        ↓
╔═════════════════════════════════════════════════════════╗
║          LANGGRAPH ORCHESTRATOR                        ║
║        Manages Agent Workflow & State                  ║
╚═════════════════════════════════════════════════════════╝
                        ↓
         ┌──────────────┼──────────────┐
         ↓              ↓              ↓
    ┌─────────┐  ┌──────────┐  ┌──────────┐
    │ Agent 1 │  │ Agent 2  │  │ Agent 3  │  ...
    │ Profile │  │Financial │  │ Decision │
    └─────────┘  └──────────┘  └──────────┘
         ↓              ↓              ↓
    ┌────────────────────────────────────┐
    │    MCP Servers (Data Access)       │
    │  ApplicantDB  │  RiskRulesDB      │
    └────────────────────────────────────┘
         ↓              ↓
    ┌────────────────────────────┐
    │   JSON Files (Mock DB)     │
    │ sample_applicants.json     │
    │ decision_rules.json        │
    │ audit_log.json             │
    └────────────────────────────┘
```

---

## Component Responsibilities (One Liner Each)

| Component | Responsibility |
|-----------|-----------------|
| **Streamlit UI** | Collect user input, display decisions |
| **FastAPI** | HTTP endpoint, request validation |
| **LangGraph** | Orchestrate agent workflow |
| **Agent 1** | Analyze applicant profile (Income, Employment, Credit) |
| **Agent 2** | Analyze financial risk (DTI, Credit Risk, Loan Risk) |
| **Agent 3** | Make decision (Approve/Reject/Review) |
| **Agent 4** | Log decision and prepare actions |
| **ApplicantDB Server** | Provide applicant data and calculations |
| **RiskRulesDB Server** | Provide business rules and thresholds |
| **JSON Files** | Store sample data and audit trail |

---

## Data Flow: Before → During → After

### BEFORE: Request Arrives
```
┌─────────────────────────────────┐
│  Applicant Data (JSON)          │
│  {                              │
│    "applicant_id": "APP001",   │
│    "age": 35,                   │
│    "income": 75000,             │
│    "credit_score": 720,         │
│    ...                          │
│  }                              │
└─────────────────────────────────┘
```

### DURING: Processing (5 Seconds)
```
START
  ↓ (Agent 1 runs)
{
  "income_stability_score": 82,
  "employment_risk": 28,
  "credit_history": "Good",
  ...
}
  ↓ (Agent 2 runs)
{
  "debt_to_income_ratio": 0.33,
  "credit_risk_score": 25,
  "loan_risk_score": 35,
  ...
}
  ↓ (Agent 3 runs)
{
  "decision": "APPROVE",
  "risk_score": 28,
  "confidence": 0.92,
  "factors": [...]
}
  ↓ (Agent 4 runs)
{
  "case_id": "CASE-2024-06-19-001",
  "timestamp": "2024-06-19T10:35:00Z",
  ...
}
END
```

### AFTER: Result Returned
```
┌────────────────────────────────────┐
│     DECISION: ✓ APPROVE            │
│     RISK SCORE: 28 (Low)           │
│     CONFIDENCE: 92%                │
│                                    │
│  FACTORS:                          │
│  • Income stable (82/100)          │
│  • Good credit (720 score)         │
│  • DTI acceptable (33%)            │
│                                    │
│  CASE ID: CASE-2024-06-19-001    │
│  STATUS: Ready for next steps      │
└────────────────────────────────────┘
```

---

## File Structure (Phase 2 Focus)

```
LoanApprovalSystem/
├── PHASE_1_*.md                 ← Phase 1 (Business Understanding)
├── PHASE_2_*.md                 ← Phase 2 (Architecture Design)
│
├── src/                         ← Will be built in Phase 4+
│   ├── agents/                  ← Agents (Phase 5-8)
│   ├── orchestration/           ← LangGraph (Phase 10)
│   ├── gateway/                 ← FastAPI (Phase 11)
│   ├── ui/                      ← Streamlit (Phase 12)
│   ├── mcp_servers/             ← MCP Servers (Phase 9)
│   └── utils/                   ← Utilities (Phase 3)
│
├── data/                        ← Sample data (Phase 4)
│   ├── sample_applicants.json
│   ├── decision_rules.json
│   └── audit_log.json
│
├── requirements.txt             ← Dependencies
└── main.py                      ← Entry point (Phase 13)
```

---

## Layer Details: What Gets Built When

### Phase 4: Folder Structure
- Create directory tree
- Set up Python modules
- Create __init__ files

### Phase 5: Applicant Profile Agent
- Income Stability calculation
- Employment Risk calculation
- Credit History summary
- Completeness check

### Phase 6: Financial Risk Agent
- Debt-to-Income calculation
- Credit Risk calculation
- Loan Risk calculation
- Anomaly detection

### Phase 7: Loan Decision Agent
- Apply decision rules
- Calculate final risk score
- Generate explanation
- List decision factors

### Phase 8: Compliance Agent
- Generate case ID
- Create notification
- Log decision
- Prepare summary

### Phase 9: MCP Servers
- ApplicantDB server implementation
- RiskRulesDB server implementation
- Tool definitions and handlers

### Phase 10: LangGraph Orchestrator
- Define ApplicationState
- Create agent nodes
- Define workflow edges
- Test orchestration

### Phase 11: FastAPI Gateway
- Create /analyze-loan endpoint
- Input validation
- Error handling
- Response formatting

### Phase 12: Streamlit UI
- Form for applicant input
- Display results
- Show decision with colors
- Export results

### Phase 13: Integration
- Connect all layers
- End-to-end testing
- Sample scenarios

---

## Data Models (JSON Structure)

### ApplicationState (Internal)
```python
class ApplicationState:
    applicant_id: str
    applicant_data: dict          # Original input
    profile_analysis: dict        # Agent 1 output
    financial_analysis: dict      # Agent 2 output
    decision: dict                # Agent 3 output
    compliance_log: dict          # Agent 4 output
```

### Request Format (Streamlit → FastAPI)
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
  "location": "urban"
}
```

### Response Format (FastAPI → Streamlit)
```json
{
  "case_id": "CASE-2024-06-19-001",
  "decision": "APPROVE",
  "risk_score": 28,
  "profile_analysis": { ... },
  "financial_analysis": { ... },
  "decision_details": { ... },
  "compliance_log": { ... },
  "processed_at": "2024-06-19T10:35:00Z"
}
```

---

## Technology Stack Overview

```
┌────────────────────────────────────┐
│         PRESENTATION               │
│  Streamlit Web Application         │
│  - Simple web UI                   │
│  - Form inputs                     │
│  - Result displays                 │
└────────────────────────────────────┘
              ↓ HTTP
┌────────────────────────────────────┐
│         API LAYER                  │
│  FastAPI (Python)                  │
│  - REST endpoints                  │
│  - Request validation              │
│  - Response formatting             │
└────────────────────────────────────┘
              ↓ Direct Call
┌────────────────────────────────────┐
│      ORCHESTRATION LAYER           │
│  LangGraph (Python)                │
│  - Workflow engine                 │
│  - Agent coordination              │
│  - State management                │
└────────────────────────────────────┘
              ↓ Direct Call
┌────────────────────────────────────┐
│      AGENT LAYER                   │
│  4 Python Agents                   │
│  - Profile analysis                │
│  - Financial risk                  │
│  - Decision making                 │
│  - Compliance logging              │
└────────────────────────────────────┘
              ↓ Tool Calls
┌────────────────────────────────────┐
│      MCP SERVER LAYER              │
│  FastMCP Servers (Python)          │
│  - ApplicantDB                     │
│  - RiskRulesDB                     │
└────────────────────────────────────┘
              ↓ Read
┌────────────────────────────────────┐
│      DATA LAYER                    │
│  JSON Files                        │
│  - sample_applicants.json          │
│  - decision_rules.json             │
│  - audit_log.json                  │
└────────────────────────────────────┘
```

---

## Agent Interaction Sequence

```
Agent 1 (Profile)
├─ Receives: applicant_data
├─ Calculates: Income Stability, Employment Risk, Credit History
├─ Outputs: profile_analysis
└─ Passes to: Agent 2
    
    Agent 2 (Financial)
    ├─ Receives: applicant_data + profile_analysis
    ├─ Calculates: DTI, Credit Risk, Loan Risk, Anomalies
    ├─ Outputs: financial_analysis
    └─ Passes to: Agent 3
    
        Agent 3 (Decision)
        ├─ Receives: profile_analysis + financial_analysis
        ├─ Applies: decision_rules
        ├─ Outputs: decision + risk_score + confidence + factors
        └─ Passes to: Agent 4
        
            Agent 4 (Compliance)
            ├─ Receives: decision + applicant_data
            ├─ Generates: case_id + notification + summary
            ├─ Outputs: compliance_log
            └─ Returns: complete analysis
```

---

## Why This Architecture?

| Aspect | Benefit |
|--------|---------|
| **Layered Design** | Each layer can be understood independently |
| **Sequential Agents** | Clear data flow, easy to debug |
| **MCP Servers** | Industry-standard data access pattern |
| **Rule-Based Logic** | Every decision is explainable |
| **JSON Storage** | No setup, easy to inspect |
| **Separate UI/Logic** | UI changes don't affect decision engine |
| **Well-Documented** | Each component's purpose is clear |

---

## Common Architecture Questions

**Q: Why four separate agents?**
A: Separation of concerns. Profile Agent owns profile analysis, Financial Agent owns risk metrics, Decision Agent owns the final call, Compliance Agent owns logging. Easy to test, modify, and explain each.

**Q: Why sequential instead of parallel?**
A: Simplicity for training. Each agent builds on previous analysis. Also, Agent 4 needs Agent 3's decision, so can't run truly in parallel.

**Q: Why LangGraph?**
A: Industry standard for agentic workflows. Provides state management, node definition, visualization. Demonstrates real-world pattern.

**Q: Why MCP servers?**
A: Standardized data access pattern. Shows how production systems are built. Makes system modular and testable.

**Q: Why not use a real database?**
A: This is training, not production. JSON files are sufficient, easy to inspect, and require zero setup.

---

## Next Steps

Phase 2 is now complete! You understand:
- ✓ System architecture (6 layers)
- ✓ How components interact
- ✓ Data flow (input → processing → output)
- ✓ Technology choices and why
- ✓ Design principles and trade-offs

**Ready for Phase 3: Environment Setup**

In Phase 3, we'll:
1. Set up Python virtual environment
2. Install all required packages
3. Verify everything works
4. Create requirements.txt

**Estimated time**: 15 minutes
