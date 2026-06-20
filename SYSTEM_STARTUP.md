# 🚀 Loan Approval System - How to Run

## Quick Start (Recommended)

### Option 1: One-Command Startup (All-in-One)

```bash
cd /home/ubuntu/loan-approval-system/PragatiSanap_CapstoneProject_LoanApprovalSystem
source venv/bin/activate
chmod +x run_system.sh
./run_system.sh
```

This will:
1. ✅ Activate virtual environment
2. ✅ Start FastAPI backend on http://localhost:8000
3. ✅ Start Streamlit UI on http://localhost:8501
4. ✅ Open browser automatically

**Access the system:**
- **Web UI**: http://localhost:8501
- **API Docs**: http://localhost:8000/docs
- **API Health**: http://localhost:8000/health

---

## Manual Startup (Two Terminals)

### Terminal 1: Start FastAPI Backend

```bash
cd /home/ubuntu/loan-approval-system/PragatiSanap_CapstoneProject_LoanApprovalSystem
source venv/bin/activate
uvicorn src.gateway.fastapi_gateway:create_api_gateway --reload --port 8000
```

You should see:
```
Uvicorn running on http://127.0.0.1:8000
Application startup complete
```

### Terminal 2: Start Streamlit Frontend

```bash
cd /home/ubuntu/loan-approval-system/PragatiSanap_CapstoneProject_LoanApprovalSystem
source venv/bin/activate
streamlit run src/ui/streamlit_app.py
```

You should see:
```
You can now view your Streamlit app in your browser.
  URL: http://localhost:8501
```

---

## Using the System

### 1. Open Web Interface
Navigate to: **http://localhost:8501**

### 2. Fill Out Loan Application Form
- **Applicant ID**: Unique identifier (e.g., "APP001")
- **Age**: 18-100
- **Annual Income**: In dollars
- **Employment Type**: employed, self_employed, unemployed
- **Credit Score**: 300-850
- **Loan Amount**: In dollars
- **Loan Tenure**: 1-30 years
- **Existing Liabilities**: Current debt
- **Location**: urban, suburban, rural

### 3. Click "Analyze Application"
The system will:
1. ✅ Validate input data
2. ✅ Run 4-agent pipeline
3. ✅ Generate decision (APPROVE/REJECT/REQUIRES_MANUAL_REVIEW)
4. ✅ Create case ID and notifications

### 4. View Results
- **Decision Tab**: Final decision with risk score
- **Profile Tab**: Income stability, employment risk, credit history
- **Financial Tab**: DTI, credit risk, loan risk, anomalies
- **Compliance Tab**: Case ID, timestamp, customer notification
- **Details Tab**: Complete JSON response

### 5. Export Results
Download analysis as JSON file for record-keeping

---

## Testing the System

### Run All Tests

```bash
source venv/bin/activate

# Test Phase 5-8 (Agents)
python3 test_phase5_agent.py
python3 test_phase6_agent.py
python3 test_phase7_agent.py
python3 test_phase8_agent.py

# Test Phase 9-11 (Infrastructure)
python3 test_phase9_mcp_servers.py
python3 test_phase10_langgraph.py
python3 test_phase11_fastapi.py
```

Expected output: ✅ All tests passing (77/77)

---

## API Documentation

### Access Swagger UI
Navigate to: **http://localhost:8000/docs**

### Analyze Loan (POST)

```bash
curl -X POST "http://localhost:8000/analyze-loan" \
  -H "Content-Type: application/json" \
  -d '{
    "applicant_id": "APP001",
    "age": 35,
    "income": 75000,
    "employment_type": "employed",
    "credit_score": 720,
    "loan_amount": 150000,
    "loan_tenure": 5,
    "existing_liabilities": 25000,
    "location": "urban"
  }'
```

### Health Check (GET)

```bash
curl http://localhost:8000/health
```

Response:
```json
{
  "status": "healthy",
  "version": "1.0.0",
  "workflow": "operational"
}
```

---

## Example Workflows

### Example 1: Strong Applicant (Expected: APPROVE)

```
Applicant ID: STRONG_001
Age: 40
Income: $120,000
Employment: employed
Credit Score: 780
Loan Amount: $180,000
Tenure: 5 years
Liabilities: $15,000
Location: urban
```

Expected Decision: **✅ APPROVE** (Risk: ~17/100)

### Example 2: Weak Applicant (Expected: REQUIRES_MANUAL_REVIEW)

```
Applicant ID: WEAK_001
Age: 24
Income: $35,000
Employment: unemployed
Credit Score: 590
Loan Amount: $100,000
Tenure: 10 years
Liabilities: $45,000
Location: rural
```

Expected Decision: **🔄 REQUIRES_MANUAL_REVIEW** (Risk: ~86/100)

### Example 3: Borderline Applicant (Expected: REQUIRES_MANUAL_REVIEW)

```
Applicant ID: BORDERLINE_001
Age: 30
Income: $60,000
Employment: self_employed
Credit Score: 680
Loan Amount: $120,000
Tenure: 7 years
Liabilities: $20,000
Location: suburban
```

Expected Decision: **🔄 REQUIRES_MANUAL_REVIEW** (Risk: ~44/100)

---

## Troubleshooting

### Problem: "Cannot connect to API"

**Solution**: Make sure FastAPI backend is running
```bash
# In Terminal 1, check if running on port 8000
netstat -an | grep 8000
# Should see: tcp ... 127.0.0.1:8000 ... LISTEN
```

### Problem: "Port 8000 already in use"

**Solution**: Find and kill the process
```bash
lsof -i :8000
kill -9 <PID>
```

### Problem: "Port 8501 already in use"

**Solution**: Find and kill the process
```bash
lsof -i :8501
kill -9 <PID>
```

### Problem: "ModuleNotFoundError"

**Solution**: Make sure virtual environment is activated
```bash
source venv/bin/activate
```

### Problem: Tests failing

**Solution**: Run individual test to debug
```bash
source venv/bin/activate
python3 test_phase11_fastapi.py
```

---

## System Architecture Overview

```
┌─────────────────────────────────────────┐
│      Streamlit Web UI (Port 8501)       │
│  - Loan Application Form               │
│  - Real-time Results Display           │
│  - Decision Visualization              │
│  - Export & Tracking                   │
└────────────────┬────────────────────────┘
                 │
                 │ HTTP Requests
                 ↓
┌─────────────────────────────────────────┐
│     FastAPI Gateway (Port 8000)         │
│  - /analyze-loan (POST)                │
│  - /health (GET)                       │
│  - Swagger Docs: /docs                 │
│  - Pydantic Validation                 │
└────────────────┬────────────────────────┘
                 │
                 ↓
┌─────────────────────────────────────────┐
│    LangGraph Orchestration              │
│  - State Management                    │
│  - Agent Coordination                  │
└────────────────┬────────────────────────┘
                 │
      ┌──────────┼──────────┐
      ↓          ↓          ↓          ↓
   ┌────┐    ┌────┐    ┌────┐    ┌────┐
   │ A1 │    │ A2 │    │ A3 │    │ A4 │
   │Pro│    │Fin │    │Dec │    │Cmp │
   └────┘    └────┘    └────┘    └────┘
      ↓          ↓          ↓          ↓
   Profle     Financial   Decision  Compliance
   Analysis    Analysis   Making    Logging
      │          │          │          │
      └──────────┴──────────┴──────────┘
           ↓
   ┌──────────────────────┐
   │  Case ID + Decision  │
   │  Risk Score + Notes  │
   │  Notifications       │
   │  Audit Trail         │
   └──────────────────────┘
```

---

## Key Endpoints

| Endpoint | Method | Purpose |
|----------|--------|---------|
| `/analyze-loan` | POST | Analyze loan application |
| `/health` | GET | System health check |
| `/docs` | GET | Swagger documentation |

---

## Performance

- **Average Analysis Time**: ~1-2 seconds
- **Batch Processing**: Can handle 10+ applicants
- **Concurrent Requests**: Ready for multiple simultaneous users
- **Decision Output**: Unique case IDs for each application

---

## Data Flow

1. **User Input** → Streamlit form
2. **Validation** → Pydantic models (reject invalid data)
3. **API Request** → FastAPI gateway
4. **Orchestration** → LangGraph workflow
5. **Agent Processing** → 4-agent pipeline
   - Agent 1: Profile analysis
   - Agent 2: Financial risk
   - Agent 3: Decision making
   - Agent 4: Compliance logging
6. **Response** → JSON with all results
7. **Display** → Streamlit dashboard

---

## Next Steps

1. ✅ Run system: `./run_system.sh`
2. ✅ Test with sample applicants
3. ✅ Review decisions and audit trails
4. ✅ Export results as JSON
5. ✅ Verify all 4 agents working
6. ✅ Check case ID generation

---

## Documentation

- **Architecture**: See CHECKPOINT_PHASE11.md
- **Phases 1-8**: Agent development and testing
- **Phase 9-11**: Infrastructure layers (APIs, MCP, LangGraph)
- **Phase 12**: This UI (now running!)

---

## Questions?

Refer to CHECKPOINT_PHASE11.md for complete project overview or individual test files for technical details.

---

**System Ready for Trainer Evaluation! 🚀**
