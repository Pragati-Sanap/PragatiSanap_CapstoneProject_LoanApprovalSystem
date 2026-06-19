# PHASE 4: PROJECT FOLDER STRUCTURE

## Objective
Organize the project with a clear folder structure that reflects the architecture. Each folder represents a layer or component of the system.

---

## SECTION 1: FOLDER STRUCTURE CREATED

```
LoanApprovalSystem/
├── PHASE_1_BUSINESS_UNDERSTANDING.md    # Phase 1 documentation
├── PHASE_2_ARCHITECTURE_DESIGN.md       # Phase 2 documentation
├── PHASE_3_ENVIRONMENT_SETUP.md         # Phase 3 documentation
├── PHASE_4_FOLDER_STRUCTURE.md          # This file
├── README.md                            # Project overview
│
├── src/                                 # Source code directory
│   ├── __init__.py
│   │
│   ├── agents/                          # Agent implementations
│   │   ├── __init__.py
│   │   ├── applicant_profile_agent.py   # Agent 1
│   │   ├── financial_risk_agent.py      # Agent 2
│   │   ├── loan_decision_agent.py       # Agent 3
│   │   └── compliance_agent.py          # Agent 4
│   │
│   ├── orchestration/                   # LangGraph orchestrator
│   │   ├── __init__.py
│   │   └── langgraph_orchestrator.py    # Orchestration logic
│   │
│   ├── gateway/                         # FastAPI gateway
│   │   ├── __init__.py
│   │   ├── main.py                      # FastAPI app and endpoints
│   │   └── models.py                    # Pydantic models
│   │
│   ├── ui/                              # Streamlit user interface
│   │   ├── __init__.py
│   │   └── app.py                       # Streamlit application
│   │
│   ├── mcp_servers/                     # MCP server implementations
│   │   ├── __init__.py
│   │   ├── applicant_db_server.py       # ApplicantDB MCP server
│   │   └── risk_rules_db_server.py      # RiskRulesDB MCP server
│   │
│   └── utils/                           # Utilities and helpers
│       ├── __init__.py
│       ├── constants.py                 # All constants and business rules
│       ├── logger.py                    # Logging configuration
│       ├── data_loader.py               # Load sample data
│       └── validators.py                # Validation utilities
│
├── data/                                # Sample data
│   ├── sample_applicants.json           # 10 test applications
│   ├── decision_rules.json              # (Phase 9)
│   ├── scoring_rules.json               # (Phase 9)
│   └── audit_log.json                   # Decision audit trail (Phase 13+)
│
├── logs/                                # Application logs
│   └── app.log                          # Application log file
│
├── tests/                               # Test suite
│   ├── __init__.py
│   ├── test_agents.py                   # (Phase 14)
│   ├── test_orchestrator.py             # (Phase 14)
│   └── test_integration.py              # (Phase 14)
│
├── venv/                                # Virtual environment (not in git)
│   ├── bin/                             # Executables and Python
│   ├── lib/                             # Installed packages
│   └── pyvenv.cfg                       # Configuration
│
├── requirements.txt                     # Python dependencies
├── .env.example                         # Environment template
├── .env                                 # Environment variables (not in git)
├── .gitignore                           # Git ignore rules
└── main.py                              # Entry point (Phase 13)
```

---

## SECTION 2: FOLDER PURPOSES

### src/ (Source Code Root)
**Purpose**: All Python code for the application

**Contains**: 7 subdirectories for different components

**When to Use**: All development happens here

---

### src/agents/ (Agent Implementations)
**Purpose**: Four domain-specific agent implementations

**Files**:
- `applicant_profile_agent.py` - Analyzes applicant profile
- `financial_risk_agent.py` - Analyzes financial risk
- `loan_decision_agent.py` - Makes approval decision
- `compliance_agent.py` - Logs decision

**When to Add Files**: Phase 5-8 (one per phase)

---

### src/orchestration/ (LangGraph Orchestrator)
**Purpose**: Manages agent workflow and state

**Files**:
- `langgraph_orchestrator.py` - Main orchestration logic

**Key Responsibilities**:
- Defines ApplicationState
- Creates agent nodes
- Manages data flow between agents
- Handles state transitions

**When to Use**: Phase 10

---

### src/gateway/ (FastAPI Gateway)
**Purpose**: REST API for agent analysis

**Files**:
- `main.py` - FastAPI app and /analyze-loan endpoint
- `models.py` - Pydantic request/response models

**Key Responsibilities**:
- Accept HTTP requests
- Validate input
- Call orchestrator
- Return formatted responses

**When to Use**: Phase 11

---

### src/ui/ (Streamlit User Interface)
**Purpose**: Interactive web interface for bank employees

**Files**:
- `app.py` - Streamlit application

**Key Responsibilities**:
- Collect applicant data via form
- Display analysis results
- Show decision with explanation
- Export results

**When to Use**: Phase 12

---

### src/mcp_servers/ (MCP Server Implementations)
**Purpose**: Standardized data access for agents

**Files**:
- `applicant_db_server.py` - Provides applicant profile tools
- `risk_rules_db_server.py` - Provides business rules tools

**Key Responsibilities**:
- Expose tools via MCP protocol
- Handle agent requests
- Return data in standard format

**When to Use**: Phase 9

---

### src/utils/ (Utilities and Helpers)
**Purpose**: Reusable code shared across components

**Files**:
- `constants.py` - All business rules and thresholds
- `logger.py` - Logging setup
- `data_loader.py` - Load sample applicants
- `validators.py` - Validate applicant data

**Key Responsibilities**:
- Centralize configuration
- Provide logging
- Load test data
- Validate inputs

**When to Use**: Throughout all phases

---

### data/ (Sample Data)
**Purpose**: Mock database for testing

**Files**:
- `sample_applicants.json` - 10 test applications (✓ CREATED)
- `decision_rules.json` - Business rule thresholds (Phase 9)
- `scoring_rules.json` - Scoring formulas (Phase 9)
- `audit_log.json` - Decision audit trail (Phase 13+)

**What's Inside**:
- applicant_id, age, income, credit_score, etc.
- 10 diverse scenarios for testing
- Descriptions of expected outcomes

**Why JSON?**: No database setup needed, easy to inspect and modify

---

### logs/ (Application Logs)
**Purpose**: Store application runtime logs

**Files**:
- `app.log` - Created automatically during execution

**Contains**:
- Debug messages
- Info messages
- Error messages
- Timestamps and log levels

**Never Commit**: Logs are ephemeral, .gitignore prevents commit

---

### tests/ (Test Suite)
**Purpose**: Automated tests for all components

**Files** (created in Phase 14):
- `test_agents.py` - Test individual agents
- `test_orchestrator.py` - Test orchestration
- `test_integration.py` - End-to-end tests

**When to Use**: Phase 14 (after all agents built)

---

## SECTION 3: KEY FILES CREATED IN PHASE 4

### src/utils/constants.py
**Purpose**: Centralize all business rules and thresholds

**Contains**:
- Income Stability scoring (base scores, adjustments)
- Employment Risk scoring
- Credit Risk mapping
- DTI thresholds
- Decision rules
- Anomaly detection rules
- Required fields
- Valid values (employment types, locations)

**Why Separate**: Changes business logic without touching code logic

**Example Usage**:
```python
from src.utils.constants import DECISION_RULES, DTI_THRESHOLDS

if dti < DECISION_RULES["APPROVE"]["dti_max"]:
    # Applicant is within DTI threshold for approval
```

---

### src/utils/validators.py
**Purpose**: Validate applicant data

**Functions**:
- `validate_applicant_data()` - Check all fields are valid
- `get_missing_fields()` - List missing required fields
- `validate_score_range()` - Check score is 0-100
- `validate_percentage()` - Check value is 0-100 or 0-1

**Example Usage**:
```python
from src.utils.validators import validate_applicant_data

is_valid, errors = validate_applicant_data(applicant_data)
if not is_valid:
    print(f"Validation failed: {errors}")
```

---

### data/sample_applicants.json
**Purpose**: Test data with diverse scenarios

**Contains 10 Applications**:
1. **APP001** - Stable employed, good credit → APPROVE
2. **APP002** - Self-employed, fair credit → REVIEW
3. **APP003** - Young, unemployed, poor credit → REJECT
4. **APP004** - High earner, excellent credit → APPROVE
5. **APP005** - Senior, good credit → REVIEW (age risk)
6. **APP006** - Solid fundamentals → APPROVE
7. **APP007** - Self-employed, high DTI → REVIEW/REJECT
8. **APP008** - Young professional → APPROVE
9. **APP009** - High loan/income ratio → REVIEW
10. **APP010** - Borderline metrics → REVIEW

**Fields per Application**:
- applicant_id (unique)
- age (18-65)
- income (annual USD)
- employment_type (employed/self_employed/unemployed)
- credit_score (300-850)
- loan_amount (requested)
- loan_tenure (years: 1-30)
- existing_liabilities (outstanding debt)
- location (urban/suburban/rural)
- timestamp (ISO format)
- description (expected outcome)

**Why 10 Applications?**: 
- Enough to test all decision paths
- Diverse enough to exercise business logic
- Easy to trace through manually
- Good for trainer demonstrations

---

## SECTION 4: FOLDER ORGANIZATION PRINCIPLES

### 1. **Layer-Based Organization**
- Each folder represents a layer in the architecture
- Easy to understand and navigate
- Matches architectural diagrams

### 2. **Separation of Concerns**
- Each folder has a single responsibility
- Agents don't touch orchestration code
- Gateway doesn't contain business logic
- Utilities are reusable across components

### 3. **Easy to Test**
- Each module can be tested independently
- Clear interfaces between components
- Mock data easily accessible

### 4. **Scalability**
- Easy to add new agents (new files in src/agents/)
- Easy to add new endpoints (add to gateway/main.py)
- Easy to add new data sources (extend mcp_servers/)

### 5. **Documentation-Friendly**
- Folder structure mirrors architecture diagrams
- Easy for trainer to understand
- Clear naming conventions

---

## SECTION 5: IMPORTING FROM THIS STRUCTURE

### From Different Modules

```python
# In src/agents/applicant_profile_agent.py
from src.utils.constants import INCOME_STABILITY_SCORES
from src.utils.logger import get_logger
from src.utils.data_loader import get_applicant_by_id
from src.utils.validators import validate_applicant_data

# In src/orchestration/langgraph_orchestrator.py
from src.agents.applicant_profile_agent import ApplicantProfileAgent
from src.agents.financial_risk_agent import FinancialRiskAgent
from src.utils.constants import REQUIRED_APPLICANT_FIELDS

# In src/gateway/main.py
from src.orchestration.langgraph_orchestrator import run_orchestrator
from src.gateway.models import LoanApplicationRequest, LoanDecisionResponse

# In src/ui/app.py
from src.utils.data_loader import get_all_applicants
from src.utils.validators import validate_applicant_data
```

---

## SECTION 6: ADDING TO VERSION CONTROL

### Files to Commit
```bash
git add src/
git add data/
git add logs/
git add tests/
git add requirements.txt
git add PHASE_4_*.md
```

### Files NOT to Commit (.gitignore)
```
venv/                  # Virtual environment
*.pyc                  # Compiled Python
__pycache__/          # Python cache
.env                   # API keys
*.log                  # Runtime logs
.DS_Store              # macOS
```

---

## SECTION 7: RUNNING CODE FROM THIS STRUCTURE

### From Project Root
```python
# main.py in project root
import sys
from pathlib import Path

# Add src to path
sys.path.insert(0, str(Path(__file__).parent))

from src.orchestration.langgraph_orchestrator import run_orchestrator
from src.utils.data_loader import get_all_applicants

if __name__ == "__main__":
    applicants = get_all_applicants()
    for applicant in applicants:
        result = run_orchestrator(applicant)
        print(result)
```

### From Streamlit UI
```python
# src/ui/app.py
import sys
from pathlib import Path

# Ensure src is in path
project_root = Path(__file__).parent.parent.parent
sys.path.insert(0, str(project_root))

from src.utils.data_loader import get_all_applicants
```

---

## SECTION 8: STRUCTURE CHECKLIST

Before moving to Phase 5, verify:

- [ ] `src/` folder created
- [ ] All 7 subfolders under src/ created
- [ ] All `__init__.py` files created
- [ ] `src/utils/constants.py` created (100+ lines)
- [ ] `src/utils/validators.py` created
- [ ] `data/sample_applicants.json` updated (10 applications)
- [ ] `logs/` folder created
- [ ] `tests/` folder created
- [ ] All folders are tracked by git
- [ ] No files are missing

**Verify with**:
```bash
tree -L 2 -I '__pycache__|venv'
# Should show all folders and files created above
```

---

## SECTION 9: TRAINER QUESTIONS

### Q: "Why separate src/agents/ and src/orchestration/?"
A: "Agents contain the business logic (how to analyze an applicant). Orchestration contains the workflow logic (which agents to call and in what order). Separating them makes each easy to test and modify independently."

### Q: "Why is constants.py so important?"
A: "All business rules are in one place. If the trainer asks 'what if we change the approval threshold?', I can point to one line in constants.py instead of searching through multiple files. It demonstrates good software engineering."

### Q: "Where do I add a new agent?"
A: "Create a new file in src/agents/, follow the same pattern as existing agents, then import it in the orchestrator."

### Q: "How do I test a single agent?"
A: "Load test data from data/sample_applicants.json, call the agent directly, and print the results. Each agent is a Python class/function with clear inputs and outputs."

### Q: "Why test data in JSON?"
A: "Training project only needs sample data. No database setup required. Easy to inspect, modify, and version control."

---

## PHASE 4 COMPLETE!

✓ Folder structure created and organized
✓ Core utility files created (constants.py, validators.py)
✓ Sample data with 10 diverse test applications
✓ Project ready for agent implementation
✓ Architecture physically represented in filesystem

**Next Phase**: Phase 5 - Applicant Profile Agent Implementation

In Phase 5, we'll build:
1. Applicant Profile Agent class
2. Income Stability Score calculation
3. Employment Risk calculation
4. Credit History summary
5. Completeness checking
6. Agent testing with sample data

**Estimated Time**: 45 minutes

---

## KEY TAKEAWAYS

1. **Layered Organization**: Mirrors architecture - UI → API → Orchestration → Agents → Data
2. **Separation of Concerns**: Each folder has one responsibility
3. **Constants Centralized**: All business rules in one file
4. **Utilities Shared**: Logger, validators, data loader used everywhere
5. **Sample Data Ready**: 10 diverse test applications for all scenarios
6. **Easy to Navigate**: Clear structure makes code easy to find and understand

You're now ready to implement the agents!
