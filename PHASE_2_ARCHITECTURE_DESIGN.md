# PHASE 2: ARCHITECTURE DESIGN

## Objective
Design the **HOW** - the system architecture, component interactions, data flow, and technology choices. By the end of this phase, you'll have a blueprint for implementation.

---

## SECTION 1: ARCHITECTURE OVERVIEW

### High-Level System Architecture

```
┌─────────────────────────────────────────────────────────┐
│                    STREAMLIT UI                          │
│           (Bank Employee Interface)                      │
├─────────────────────────────────────────────────────────┤
│                    FASTAPI GATEWAY                       │
│              (HTTP API + Request Handler)                │
├─────────────────────────────────────────────────────────┤
│                  LANGGRAPH ORCHESTRATOR                  │
│         (Agent Workflow Engine & State Manager)          │
├──────────┬──────────┬──────────┬──────────┐              │
│  Agent 1 │  Agent 2 │  Agent 3 │  Agent 4 │              │
│ Profile  │Financial │ Decision │Compliance               │
└──────────┴──────────┴──────────┴──────────┘              │
       ↓        ↓        ↓        ↓                         │
├──────────┬──────────────────────┐                        │
│   MCP Servers                   │                        │
│  (Data Access Layer)            │                        │
├──────────┬──────────────────────┤                        │
│ApplicantDB│    RiskRulesDB      │                        │
│ Server   │     Server           │                        │
└──────────┴──────────────────────┘                        │
       ↓        ↓                                           │
└─────────────────────────────────────────────────────────┘
       ↓        ↓
    JSON Files (Mock Database)
```

### Why This Layered Architecture?

1. **Separation of Concerns**: Each layer has one responsibility
2. **Testability**: Each layer can be tested independently
3. **Explainability**: Trainer can understand each layer separately
4. **Scalability**: Easy to modify or replace a layer
5. **Simplicity**: Linear flow, easy to follow data movement

---

## SECTION 2: LAYER-BY-LAYER DESIGN

### Layer 1: Presentation (Streamlit UI)

#### Responsibility
- Accept user input (loan application data)
- Display analysis results
- Show decision with explanation
- Provide simple, non-technical interface

#### Key Components
```python
- Form Input: Collect applicant data
- Submit Button: Trigger analysis
- Result Display: Show decision, risk score, factors
- Audit Trail: Show case ID and timestamp
- Export Button: Download results (optional)
```

#### Why Streamlit?
- ✓ Python-based (no JavaScript/HTML needed)
- ✓ Simple, built-in widgets
- ✓ Can run as standalone app
- ✓ Perfect for demo/training
- ✗ Not for production (no user auth, basic scaling)

#### User Interaction Flow
```
1. User opens UI in browser
2. Fills form or selects sample data
3. Clicks "Analyze Loan"
4. UI sends request to FastAPI gateway
5. UI waits for response (< 5 seconds)
6. UI displays results:
   - Decision (Big indicator: ✓ APPROVE / ✗ REJECT / 🔄 REVIEW)
   - Risk Score (0-100, visual bar)
   - Decision Factors (bullet list)
   - Detailed Analysis (expandable sections)
   - Audit Information (Case ID, Timestamp)
```

---

### Layer 2: API Gateway (FastAPI)

#### Responsibility
- Receive HTTP requests from Streamlit UI
- Validate input data
- Call LangGraph orchestrator
- Return formatted responses
- Handle errors gracefully

#### Key Endpoints
```python
POST /analyze-loan
├─ Input: LoanApplication (JSON)
├─ Calls: langgraph_orchestrator.process()
└─ Output: LoanDecisionResult (JSON)

GET /health
├─ Returns: {"status": "healthy"}
└─ Used for: Monitoring

GET /sample-applicants
├─ Returns: List of sample data
└─ Used by: Streamlit UI for testing
```

#### Why FastAPI?
- ✓ Modern, fast (async)
- ✓ Automatic API documentation (Swagger UI)
- ✓ Built-in validation (Pydantic)
- ✓ Lightweight
- ✓ Easy to understand for training

#### Request/Response Example
```python
# Request
POST /analyze-loan HTTP/1.1
Content-Type: application/json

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

# Response (200 OK)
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

### Layer 3: Orchestration Engine (LangGraph)

#### Responsibility
- Manage agent workflow
- Pass data between agents
- Handle state management
- Execute agents in sequence
- Collect and aggregate results

#### Why LangGraph?
- ✓ Built specifically for agent workflows
- ✓ Manages state and context
- ✓ Clear node definitions
- ✓ Easy to visualize workflow
- ✓ Production-ready framework
- ✓ Standard in agentic AI

#### Workflow Design

```python
# LangGraph State
ApplicationState {
  applicant_id: str
  applicant_data: dict
  profile_analysis: dict
  financial_analysis: dict
  decision: dict
  compliance_log: dict
}

# Workflow Nodes
START
  ↓
NODE 1: Load Applicant Data
  ├─ Calls: ApplicantDB.get_applicant_profile()
  └─ Updates: state.applicant_data
  ↓
NODE 2: Applicant Profile Agent
  ├─ Input: state.applicant_data
  ├─ Output: Income Stability, Employment Risk, Credit History, Completeness
  └─ Updates: state.profile_analysis
  ↓
NODE 3: Financial Risk Agent
  ├─ Input: state.applicant_data + state.profile_analysis
  ├─ Output: DTI, Credit Risk, Loan Risk, Anomalies
  └─ Updates: state.financial_analysis
  ↓
NODE 4: Decision Agent
  ├─ Input: state.profile_analysis + state.financial_analysis
  ├─ Output: Decision, Risk Score, Confidence, Factors
  └─ Updates: state.decision
  ↓
NODE 5: Compliance Agent
  ├─ Input: state.decision + state.applicant_data
  ├─ Output: Case ID, Notification, Action Summary
  └─ Updates: state.compliance_log
  ↓
END: Return Complete State
```

#### Why Sequential (Not Parallel)?
- ✓ **Simplicity**: Easier to understand
- ✓ **Training Focus**: Shows clear data flow
- ✓ **Dependency**: Each agent needs previous analysis
- ✓ **Debugging**: Easy to trace issues
- ✗ Slower than parallel (but still < 5 seconds for training)

---

### Layer 4: Agent Layer (Domain-Specific Logic)

#### Agent 1: Applicant Profile Agent

**Responsibility**: Analyze applicant's personal and financial profile

**Inputs**:
- Applicant data (age, income, employment, credit score, etc.)
- Business rules for scoring

**Processing**:
```python
1. Extract employment type and income
2. Calculate Income Stability Score:
   base = employment_type_score
   adjust for income level
   clamp to 0-100
3. Calculate Employment Risk:
   base = employment_type_risk
   adjust for age
   clamp to 0-100
4. Summarize Credit History:
   if credit_score >= 750: "Excellent credit..."
   elif credit_score >= 700: "Good credit..."
   # etc.
5. Check Completeness:
   validate all required fields present
6. Return structured analysis
```

**Output**:
```json
{
  "income_stability_score": 82,
  "employment_risk": 28,
  "credit_history_summary": "Good credit history (720/850). Low default risk.",
  "completeness": {
    "is_complete": true,
    "missing_fields": [],
    "completeness_score": 100
  }
}
```

---

#### Agent 2: Financial Risk Analysis Agent

**Responsibility**: Analyze financial risk metrics

**Inputs**:
- Applicant data
- Profile analysis (for context)
- Business rules for financial risk

**Processing**:
```python
1. Calculate Debt-to-Income Ratio:
   dti = existing_liabilities / annual_income
2. Calculate Credit Risk Score:
   based on credit score (inverse)
3. Calculate Loan Risk Score:
   combines dti_risk + credit_risk + tenure_risk
4. Detect Anomalies:
   if loan > 5x income: flag
   if dti > 0.6: flag
   if credit score unusually low for income: flag
5. Generate Reasoning:
   explain findings in natural language
6. Return structured analysis
```

**Output**:
```json
{
  "debt_to_income_ratio": 0.33,
  "credit_risk_score": 25,
  "loan_risk_score": 35,
  "anomalies": [],
  "reasoning": "DTI is moderate at 33%. Credit score indicates good standing. Loan amount is appropriate for income."
}
```

---

#### Agent 3: Loan Decision Agent

**Responsibility**: Make the final decision

**Inputs**:
- Profile analysis
- Financial analysis
- Decision rules

**Processing**:
```python
1. Apply decision rules:
   if (strong_profile AND low_financial_risk):
     decision = "APPROVE"
   elif (weak_profile OR high_financial_risk):
     decision = "REJECT"
   else:
     decision = "REQUIRES_MANUAL_REVIEW"
2. Calculate Combined Risk Score:
   risk_score = avg(100-stability, employment_risk, credit_risk, loan_risk)
3. Calculate Confidence:
   higher when factors align, lower when mixed
4. List Decision Factors:
   include top 3-5 factors that drove decision
5. Generate Explanation:
   write human-readable justification
6. Return structured decision
```

**Output**:
```json
{
  "decision": "APPROVE",
  "risk_score": 28,
  "confidence": 0.92,
  "decision_factors": [
    "Income stability is strong (82/100)",
    "Credit history is good (720 score)",
    "Debt-to-income ratio is acceptable (33%)",
    "Loan risk is moderate (35/100)"
  ],
  "explanation": "Application qualifies for approval. Applicant demonstrates stable income, good credit history, and manageable debt obligations."
}
```

---

#### Agent 4: Compliance & Action Agent

**Responsibility**: Log decision and prepare actions

**Inputs**:
- Decision from Agent 3
- Applicant data
- Timestamp

**Processing**:
```python
1. Generate Case ID:
   format: "CASE-YYYY-MM-DD-NNN"
   example: "CASE-2024-06-19-001"
2. Record Timestamp:
   when decision was finalized
3. Determine Action:
   if APPROVE: "Application approved. Documents sent for signing."
   if REJECT: "Application rejected. Reason provided to applicant."
   if REVIEW: "Application flagged for manual review."
4. Create Notification:
   message to send to applicant
5. Generate Summary:
   brief overview of decision and next steps
6. Create Audit Entry:
   log for compliance/audit trail
7. Return compliance log
```

**Output**:
```json
{
  "case_id": "CASE-2024-06-19-001",
  "timestamp": "2024-06-19T10:35:00Z",
  "action_taken": "Application approved. Documents sent for final verification.",
  "notification": "Your loan application has been APPROVED. Please check your email for next steps.",
  "summary": "Loan of $150,000 approved for 5 years. Risk score: 28. Documents to be signed within 7 days."
}
```

---

### Layer 5: MCP Servers (Data Access Layer)

#### Purpose
Provide standardized interfaces for agents to access data using Model Context Protocol.

#### MCP Server 1: ApplicantDB

**Purpose**: Provide applicant data and analysis tools

**Tools Exposed**:
```python
1. get_applicant_profile(applicant_id):
   - Returns complete applicant data
   - Used by: Profile Agent, Decision Agent
   
2. calculate_income_stability_score(applicant):
   - Returns: 0-100 score
   - Used by: Profile Agent
   
3. calculate_employment_risk(applicant):
   - Returns: 0-100 score
   - Used by: Profile Agent
   
4. get_credit_history_summary(applicant):
   - Returns: Text summary
   - Used by: Profile Agent
   
5. check_completeness(applicant):
   - Returns: Completeness report
   - Used by: Profile Agent
```

#### MCP Server 2: RiskRulesDB

**Purpose**: Provide business rules and scoring logic

**Tools Exposed**:
```python
1. get_decision_rules():
   - Returns all decision threshold rules
   - Used by: Decision Agent
   
2. get_scoring_rules():
   - Returns formulas for all scores
   - Used by: Financial Agent
   
3. validate_against_rules(analysis):
   - Checks if analysis meets business rules
   - Used by: Decision Agent
   
4. get_anomaly_detection_rules():
   - Returns anomaly patterns
   - Used by: Financial Agent
```

#### Why MCP?
- ✓ **Standardized Protocol**: Industry standard for LLM context
- ✓ **Separation**: Data access logic separate from agents
- ✓ **Testable**: Can mock MCP servers
- ✓ **Scalable**: Can replace servers without changing agents
- ✓ **Professional**: Demonstrates real-world practice

---

### Layer 6: Data Access (JSON Files)

#### Data Storage

```
data/
├── sample_applicants.json    # Mock applicant database
├── decision_rules.json        # Business rules
├── scoring_rules.json         # Scoring formulas
└── audit_log.json            # Decision audit trail
```

#### sample_applicants.json Structure
```json
{
  "applicants": [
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
      "created_at": "2024-06-19T10:00:00Z"
    },
    // ... more applicants
  ]
}
```

#### Why JSON Files?
- ✓ No database setup needed (training only)
- ✓ Easy to inspect and modify
- ✓ Sample data is obvious
- ✓ Fast enough for training purposes
- ✓ All data visible for debugging

---

## SECTION 3: DATA FLOW DIAGRAM

### Complete Data Journey

```
INPUT: User submits application via Streamlit UI
  ↓
API: FastAPI receives HTTP request
  ├─ Validates input
  ├─ Creates ApplicationState
  └─ Calls LangGraph orchestrator
  ↓
ORCHESTRATOR: LangGraph processes workflow
  ├─ Node 1: Load applicant data from ApplicantDB
  │   └─ Updates: state.applicant_data
  ├─ Node 2: Profile Agent analyzes applicant
  │   └─ Updates: state.profile_analysis
  ├─ Node 3: Financial Agent analyzes risk
  │   └─ Updates: state.financial_analysis
  ├─ Node 4: Decision Agent decides
  │   └─ Updates: state.decision
  └─ Node 5: Compliance Agent logs
      └─ Updates: state.compliance_log
  ↓
API: Formats response from state
  ↓
OUTPUT: Streamlit UI displays results
  ├─ Decision (large indicator)
  ├─ Risk Score (visual)
  ├─ Decision Factors (list)
  └─ Detailed Analysis
  ↓
STORAGE: Decision logged to audit_log.json
```

### Example Data Transformation

```
INPUT JSON:
{
  "applicant_id": "APP001",
  "age": 35,
  "income": 75000,
  ...
}
  ↓ (Profile Agent processes)
{
  "income_stability_score": 82,
  "employment_risk": 28,
  ...
}
  ↓ (Financial Agent processes)
{
  "debt_to_income_ratio": 0.33,
  "credit_risk_score": 25,
  ...
}
  ↓ (Decision Agent processes)
{
  "decision": "APPROVE",
  "risk_score": 28,
  ...
}
  ↓ (Compliance Agent processes)
{
  "case_id": "CASE-2024-06-19-001",
  "timestamp": "2024-06-19T10:35:00Z",
  ...
}
  ↓
OUTPUT: Complete analysis with decision and reasoning
```

---

## SECTION 4: COMPONENT INTERACTION DIAGRAM

### Message Passing Between Components

```
┌─────────────┐
│  Streamlit  │ (User Interface)
└─────┬───────┘
      │ HTTP POST /analyze-loan
      ↓
┌─────────────┐
│  FastAPI    │ (API Gateway)
└─────┬───────┘
      │ orchestrator.process(applicant_data)
      ↓
┌─────────────────┐
│   LangGraph     │ (Orchestrator)
└──┬──┬──┬──┬────┘
   │  │  │  │
   ↓  ↓  ↓  ↓
┌────────────────────────────────────────────┐
│  Agent 1  Agent 2  Agent 3  Agent 4       │
│ (Profile) (Financial) (Decision) (Compliance)
└────────┬──────┬──────────┬────────┘
         │      │          │
         ↓      ↓          ↓
┌──────────────────────────────────────────┐
│      MCP Servers                         │
│  (ApplicantDB, RiskRulesDB)            │
└──┬─────────────┬──────────────┬─────────┘
   │             │              │
   ↓             ↓              ↓
┌──────────────────────────────────────────┐
│     JSON Files (Data Storage)            │
│ (sample_applicants.json,                │
│  decision_rules.json, scoring_rules.json)
└──────────────────────────────────────────┘
```

---

## SECTION 5: SEQUENCE DIAGRAM

### Step-by-Step Sequence of Events

```
User        UI        FastAPI    LangGraph    Agent1    Agent2    Agent3    Agent4    MCP
 │          │            │           │          │         │         │         │        │
 ├─ Submit ─│            │           │          │         │         │         │        │
 │ App      │            │           │          │         │         │         │        │
 │          ├─POST────────│           │          │         │         │         │        │
 │          │/analyze     │           │          │         │         │         │        │
 │          │             │           │          │         │         │         │        │
 │          │      ┌──────│─Validate──┤          │         │         │         │        │
 │          │      │      │ Input     │          │         │         │         │        │
 │          │      │      │           │          │         │         │         │        │
 │          │      │      ├─process() │          │         │         │         │        │
 │          │      │      │           │          │         │         │         │        │
 │          │      │      ├─Load Data─│──────────┼─────────┼─────────┼─────────┼───────→
 │          │      │      │           │          │         │         │         │   Get
 │          │      │      │           │          │         │         │         │  App
 │          │      │      │           │          │         │         │         │  Data
 │          │      │      │           │          │         │         │         │←──────
 │          │      │      │           │          │         │         │         │        
 │          │      │      ├─Node1─────│──────────→ Process │         │         │        
 │          │      │      │           │          │ Profile │         │         │        
 │          │      │      │←──────────┤──────────← Return  │         │         │        
 │          │      │      │           │          │         │         │         │        
 │          │      │      ├─Node2─────│──────────┼─────────→ Process │         │        
 │          │      │      │           │          │         │Financial│         │        
 │          │      │      │←──────────┼─────────┼─────────← Return  │         │        
 │          │      │      │           │          │         │         │         │        
 │          │      │      ├─Node3─────│──────────┼─────────┼─────────→ Decide  │        
 │          │      │      │           │          │         │         │         │        
 │          │      │      │←──────────┼─────────┼─────────┼─────────← Return  │        
 │          │      │      │           │          │         │         │         │        
 │          │      │      ├─Node4─────│──────────┼─────────┼─────────┼─────────→ Log    
 │          │      │      │           │          │         │         │         │        
 │          │      │      │←──────────┼─────────┼─────────┼─────────┼─────────← Return
 │          │      │      │           │          │         │         │         │        
 │          │      │      ├─Return────┼──────────┼─────────┼─────────┼─────────┼────→  
 │          │      │      │ Complete  │          │         │         │         │        
 │          │      │      │ State     │          │         │         │         │        
 │          │      │      │           │          │         │         │         │        
 │          │      ├──────│ Format    │          │         │         │         │        
 │          │      │      │ Response  │          │         │         │         │        
 │          │      │      │           │          │         │         │         │        
 │          │←────── JSON──────────────┤          │         │         │         │        
 │          │ Response                │          │         │         │         │        
 │          │ (Decision + Analysis)   │          │         │         │         │        
 │          │                         │          │         │         │         │        
 │←─Display─┤                         │          │         │         │         │        
 │ Results  │                         │          │         │         │         │        
 │          │                         │          │         │         │         │        
```

---

## SECTION 6: TECHNOLOGY STACK RATIONALE

### Why These Technologies?

| Component | Technology | Alternatives | Why We Chose This |
|-----------|-----------|---------------|------------------|
| UI | Streamlit | Flask, Django, React | Simple, Python-based, no frontend skills needed, perfect for demo |
| Gateway | FastAPI | Flask, Django, Express | Modern, async, automatic docs, lightweight, Pydantic validation |
| Orchestration | LangGraph | Custom code, Celery | Built for agents, state management, clear node definition, industry standard |
| LLM | Claude API | OpenAI, Local LLM | Powerful, accessible, good for reasoning, easy to integrate |
| MCP | fastmcp | Custom implementation | Standardized, industry practice, clear interface, easy to test |
| Data Storage | JSON | SQL, MongoDB | No setup needed, easy to modify, perfect for training/sample data |
| Language | Python 3.10+ | Node.js, Java | Best for AI/ML, all libraries available, fast prototyping |

---

## SECTION 7: DESIGN PRINCIPLES

### Key Design Decisions

#### Decision 1: Sequential Agent Execution (Not Parallel)
**Why**: Simplicity. Each agent builds on previous analysis. Easy to understand and debug.
**Trade-off**: Slightly slower, but still < 5 seconds. For training, clarity beats speed.

#### Decision 2: Rule-Based Scoring (Not ML Models)
**Why**: Transparent, explainable, deterministic. Trainer can understand every decision.
**Trade-off**: Less sophisticated, but matches training project goals. Easy to modify rules.

#### Decision 3: JSON Files (Not Database)
**Why**: Zero setup, easy to inspect, perfect for sample data and training purposes.
**Trade-off**: Not scalable, not suitable for production. But this is training, so it's fine.

#### Decision 4: Single Responsibility Agents
**Why**: Easy to test, easy to modify, easy to explain. Each agent does one thing well.
**Trade-off**: More components to manage. But clear architecture is worth it for training.

#### Decision 5: LangGraph for Orchestration
**Why**: Industry standard, built for agents, clear node/edge model, state management.
**Trade-off**: Learning curve, but essential for demonstrating agentic AI architecture.

---

## SECTION 8: ERROR HANDLING & EDGE CASES

### How System Handles Problems

#### Missing Data
```
Scenario: Applicant missing income information
├─ API layer: Validates all required fields present
├─ If missing: Returns 400 Bad Request with missing field list
├─ Streamlit UI: Shows user which field is missing
└─ User corrects and resubmits
```

#### Extreme Values
```
Scenario: Applicant requests $10M loan on $30k income
├─ Financial Risk Agent: Detects anomaly (loan > 5x income)
├─ Flags as: AnomalyDetected
├─ Decision Agent: Uses anomaly flag in decision logic
├─ Likely outcome: REQUIRES_MANUAL_REVIEW or REJECT
└─ Reasoning: Includes "Unusual loan-to-income ratio" as factor
```

#### Invalid Data Types
```
Scenario: User enters "abc" for age
├─ API layer: Pydantic validation catches type error
├─ Returns: 400 Bad Request with validation error
├─ Streamlit UI: Shows error message
└─ User corrects format
```

---

## SECTION 9: SCALABILITY CONSIDERATIONS

### Current Design (Training Project)
- Single user, sequential processing
- Sample data (10 applicants)
- < 5 second processing time
- Perfect for demonstration

### Future Improvements (If Made Production)
- Multiple concurrent users (async processing)
- Real database (PostgreSQL, MongoDB)
- Caching for repeated analyses
- Load balancing
- Monitoring and alerting
- User authentication

---

## SECTION 10: SECURITY CONSIDERATIONS (Training vs Production)

### Training Project (Current)
- ✗ No authentication (open to anyone)
- ✗ No encryption (local only)
- ✗ No rate limiting (single user)
- ✓ Clear code (for learning)
- ✓ No real financial data (sample only)

### Production Project (If Deployed)
- ✓ User authentication (OAuth, JWT)
- ✓ HTTPS encryption
- ✓ Rate limiting
- ✓ Audit logging with encryption
- ✓ Compliance with banking regulations

---

## SECTION 11: TESTABILITY STRATEGY

### How Each Layer Can Be Tested

#### Layer 1: Streamlit UI
- Manual testing: Run UI, submit data, verify display
- Unit tests: Form validation, result parsing

#### Layer 2: FastAPI
- Unit tests: Endpoint routing, input validation
- Integration tests: End-to-end API call

#### Layer 3: LangGraph
- Unit tests: Node functions, state updates
- Integration tests: Workflow completion

#### Layer 4: Agents
- Unit tests: Individual scoring functions
- Mock data tests: Sample applications

#### Layer 5: MCP Servers
- Unit tests: Tool implementations
- Mock tests: Return expected data

#### Layer 6: Data
- Inspection: JSON file structure validation

---

## SECTION 12: COMMON TRAINER QUESTIONS ABOUT ARCHITECTURE

### Q: "Why did you choose this architecture?"
A: "It follows the standard pattern for agentic AI systems: UI → API → Orchestrator → Agents → Data. Each layer has one responsibility, making it easy to understand, test, and modify. It's also what industry actually uses, so it demonstrates real-world practice."

### Q: "Why LangGraph instead of a simple for-loop?"
A: "LangGraph is the industry standard for agent orchestration. It provides built-in state management, node definition, and visualization. It also scales better if you want to add parallel agents later. For a training project demonstrating agentic AI, using the right tool matters."

### Q: "Why MCP servers if you're just accessing JSON files?"
A: "MCP (Model Context Protocol) is how LLMs access external data in production systems. By implementing MCP servers here, I'm demonstrating the real pattern. It also makes the system more modular - we could later replace JSON with a database without changing the agents."

### Q: "What if multiple users submit applications at the same time?"
A: "This training system processes sequentially - each request waits its turn. In production, we'd use async processing, queues, and databases. But for demonstrating agentic AI concepts, simplicity is better. We process applications one at a time, each in < 5 seconds."

### Q: "How do you handle decisions that don't fit the rules?"
A: "The system recommends REQUIRES_MANUAL_REVIEW for ambiguous cases. This is realistic - not everything fits clear rules. A human then reviews the detailed analysis from all 4 agents and makes the final call. The system provides full transparency for manual review."

### Q: "Why not use a real machine learning model?"
A: "ML models are black boxes - you can't easily explain why they made a decision. This system uses rule-based logic where every score has a formula you can show to the trainer. For a training project, explainability is more important than accuracy."

---

## Architecture Ready for Phase 3?

✓ You understand each layer and its responsibility
✓ You know how data flows through the system
✓ You understand technology choices
✓ You can explain the architecture to trainer
✓ You know how components interact
✓ You understand design trade-offs

**Next Phase**: Environment Setup (Python, Dependencies)

---

## Key Takeaways

1. **Layered Architecture**: UI → API → Orchestrator → Agents → Data
2. **Sequential Processing**: Agents run in order, each builds on previous
3. **Rule-Based Logic**: Transparent scoring, not ML models
4. **MCP Servers**: Standardized data access for agents
5. **LangGraph**: Industry-standard orchestration
6. **JSON Storage**: Simple, perfect for training
7. **Simplicity First**: Each design choice prioritizes clarity for demonstration

You're now ready to implement this architecture!
