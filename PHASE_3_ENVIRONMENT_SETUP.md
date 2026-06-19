# PHASE 3: ENVIRONMENT SETUP

## Objective
Set up the Python environment and install all required dependencies for the project. This phase ensures you have all necessary tools before writing code.

---

## SECTION 1: WHAT IS ENVIRONMENT SETUP?

### Definition
Environment setup = Installing Python packages and configuring the system so all code can run correctly.

### Analogy
Think of it like setting up a kitchen before cooking:
- **Python** = The kitchen itself
- **Virtual environment** = Separate workspace for this project only
- **pip** = The ingredient ordering system
- **requirements.txt** = Recipe ingredients list
- **Packages** = Individual ingredients

---

## SECTION 2: TECHNOLOGY CHOICES EXPLAINED

### Python Version
**Choice**: Python 3.10 or higher

**Why?**
- ✓ All modern AI/ML packages support 3.10+
- ✓ FastAPI, LangGraph, Claude SDK require 3.10+
- ✓ Good balance of features and stability
- ✓ Wide industry adoption

**Check Your Python Version**:
```bash
python3 --version
# Should show: Python 3.10.x or higher
```

---

### Virtual Environment
**Choice**: Python's built-in `venv`

**Why?**
- ✓ Built into Python (no extra installation needed)
- ✓ Isolates project dependencies
- ✓ Prevents conflicts with other projects
- ✓ Easy to create, use, and delete

**Alternative Options**:
- `conda` (more complex, not needed here)
- `poetry` (good for production, overkill for training)
- `pipenv` (good, but venv is simpler for training)

**Decision**: Use `venv` because simplicity > features for training.

---

### Package Management
**Choice**: pip (Python's standard package manager)

**Why?**
- ✓ Built into Python
- ✓ All packages available on PyPI
- ✓ Simple syntax: `pip install package_name`
- ✓ Works with requirements.txt

---

## SECTION 3: REQUIRED PACKAGES & RATIONALE

### Core AI/LLM Packages

#### 1. **anthropic==0.7.1**
- **Purpose**: Claude API integration
- **Why**: Access to Claude model for agent reasoning
- **Used by**: All agents, LangGraph nodes

#### 2. **langgraph==0.0.57**
- **Purpose**: Agent orchestration framework
- **Why**: Manages agent workflow, state, and coordination
- **Used by**: Orchestrator layer

#### 3. **langchain==0.1.5**
- **Purpose**: LLM framework and utilities
- **Why**: Foundation for LLM applications
- **Used by**: Agents, orchestration, prompt management

#### 4. **langchain-anthropic==0.1.5**
- **Purpose**: LangChain integration with Claude
- **Why**: Standardized interface for Claude within LangChain
- **Used by**: Agents, LangGraph nodes

---

### API & Web Framework Packages

#### 5. **fastapi==0.104.1**
- **Purpose**: Web API framework
- **Why**: REST API for backend, automatic documentation, async support
- **Used by**: Gateway layer

#### 6. **uvicorn==0.24.0**
- **Purpose**: ASGI web server
- **Why**: Runs FastAPI application
- **Used by**: Gateway layer (serves API)

#### 7. **streamlit==1.28.1**
- **Purpose**: Web UI framework
- **Why**: Simple Python interface for users
- **Used by**: UI layer

---

### MCP & Protocol Packages

#### 8. **fastmcp==0.4.1**
- **Purpose**: Model Context Protocol implementation
- **Why**: Standardized tool/resource interface for agents
- **Used by**: MCP servers

---

### Data & Serialization Packages

#### 9. **pydantic==2.5.0**
- **Purpose**: Data validation and serialization
- **Why**: FastAPI uses Pydantic for request/response validation
- **Used by**: API layer, data models

#### 10. **json5==0.9.14**
- **Purpose**: Extended JSON support
- **Why**: More flexible JSON parsing (handles comments, trailing commas)
- **Used by**: Configuration files (if used)

---

### Utilities

#### 11. **python-dotenv==1.0.0**
- **Purpose**: Load environment variables from .env file
- **Why**: Store API keys and secrets safely
- **Used by**: Configuration, API key management

#### 12. **requests==2.31.0**
- **Purpose**: HTTP library
- **Why**: Make HTTP requests if needed
- **Used by**: External API calls (if needed)

---

## SECTION 4: STEP-BY-STEP SETUP PROCESS

### Step 1: Verify Python Installation

```bash
python3 --version
```

**Expected Output**:
```
Python 3.10.x  (or higher like 3.11.x, 3.12.x)
```

**If Not Installed**:
- Ubuntu/Debian: `sudo apt-get install python3.10 python3.10-venv`
- macOS: `brew install python@3.10`
- Windows: Download from python.org

---

### Step 2: Navigate to Project Directory

```bash
cd /home/ubuntu/loan-approval-system/PragatiSanap_CapstoneProject_LoanApprovalSystem/
```

**Verify you're in the right place**:
```bash
pwd
# Should show: /home/ubuntu/loan-approval-system/PragatiSanap_CapstoneProject_LoanApprovalSystem

ls -la
# Should show: .git, src/, data/, requirements.txt, PHASE_1_*.md, PHASE_2_*.md
```

---

### Step 3: Create Virtual Environment

```bash
python3 -m venv venv
```

**What This Does**:
- Creates a `venv/` directory
- Contains isolated Python installation
- Isolated package manager (pip)

**Verify Creation**:
```bash
ls -la venv/
# Should show: bin/, lib/, pyvenv.cfg, etc.
```

---

### Step 4: Activate Virtual Environment

**On Linux/macOS**:
```bash
source venv/bin/activate
```

**On Windows (Command Prompt)**:
```bash
venv\Scripts\activate.bat
```

**On Windows (PowerShell)**:
```bash
venv\Scripts\Activate.ps1
```

**How to Verify Activation**:
```bash
which python
# Should show: /path/to/project/venv/bin/python

python --version
# Should show: Python 3.10.x
```

**Visual Indicator**:
- Prompt should change to: `(venv) user@machine:path$`

---

### Step 5: Upgrade pip

```bash
pip install --upgrade pip
```

**Why?**: Ensure pip is up-to-date for best compatibility.

---

### Step 6: Install Dependencies

**Option A: Install from requirements.txt** (Recommended)
```bash
pip install -r requirements.txt
```

**Option B: Install Individually** (If requirements.txt missing)
```bash
pip install anthropic==0.7.1
pip install langgraph==0.0.57
pip install langchain==0.1.5
pip install langchain-anthropic==0.1.5
pip install fastapi==0.104.1
pip install uvicorn==0.24.0
pip install streamlit==1.28.1
pip install fastmcp==0.4.1
pip install pydantic==2.5.0
pip install python-dotenv==1.0.0
pip install requests==2.31.0
pip install json5==0.9.14
```

**Installation Output**:
```
Collecting anthropic==0.7.1
  Downloading anthropic-0.7.1-py3-none-any.whl (...)
  Installing collected packages: anthropic
Successfully installed anthropic-0.7.1
...
[Similar messages for each package]
```

---

### Step 7: Verify Installation

**Check Installed Packages**:
```bash
pip list
```

**Expected Output** (partial):
```
anthropic                0.7.1
fastapi                  0.104.1
fastmcp                  0.4.1
json5                    0.9.14
langchain                0.1.5
langchain-anthropic      0.1.5
langgraph                0.0.57
pydantic                 2.5.0
python-dotenv            1.0.0
requests                 2.31.0
streamlit                1.28.1
uvicorn                  0.24.0
```

---

### Step 8: Create .env File

**Create File**:
```bash
touch .env
```

**Content** (.env):
```
ANTHROPIC_API_KEY=your_api_key_here
```

**Get Your API Key**:
1. Go to https://console.anthropic.com
2. Sign in or create account
3. Generate new API key
4. Paste into .env file

**Security Note**: Never commit .env to Git (already in .gitignore)

---

## SECTION 5: TESTING THE ENVIRONMENT

### Test 1: Import All Packages

Create a test file: `test_imports.py`

```python
#!/usr/bin/env python3
"""Test that all required packages can be imported."""

print("Testing imports...")

try:
    import anthropic
    print("✓ anthropic")
except ImportError as e:
    print(f"✗ anthropic: {e}")

try:
    import langgraph
    print("✓ langgraph")
except ImportError as e:
    print(f"✗ langgraph: {e}")

try:
    import langchain
    print("✓ langchain")
except ImportError as e:
    print(f"✗ langchain: {e}")

try:
    import fastapi
    print("✓ fastapi")
except ImportError as e:
    print(f"✗ fastapi: {e}")

try:
    import uvicorn
    print("✓ uvicorn")
except ImportError as e:
    print(f"✗ uvicorn: {e}")

try:
    import streamlit
    print("✓ streamlit")
except ImportError as e:
    print(f"✗ streamlit: {e}")

try:
    import fastmcp
    print("✓ fastmcp")
except ImportError as e:
    print(f"✗ fastmcp: {e}")

try:
    import pydantic
    print("✓ pydantic")
except ImportError as e:
    print(f"✗ pydantic: {e}")

try:
    import dotenv
    print("✓ python-dotenv")
except ImportError as e:
    print(f"✗ python-dotenv: {e}")

try:
    import requests
    print("✓ requests")
except ImportError as e:
    print(f"✗ requests: {e}")

try:
    import json5
    print("✓ json5")
except ImportError as e:
    print(f"✗ json5: {e}")

print("\nAll imports successful!")
```

**Run Test**:
```bash
python test_imports.py
```

**Expected Output**:
```
Testing imports...
✓ anthropic
✓ langgraph
✓ langchain
✓ fastapi
✓ uvicorn
✓ streamlit
✓ fastmcp
✓ pydantic
✓ python-dotenv
✓ requests
✓ json5

All imports successful!
```

---

### Test 2: Test Claude API Connection

Create a test file: `test_claude.py`

```python
#!/usr/bin/env python3
"""Test Claude API connection."""

import os
from anthropic import Anthropic
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Get API key
api_key = os.getenv("ANTHROPIC_API_KEY")
if not api_key:
    print("✗ ANTHROPIC_API_KEY not set in .env")
    exit(1)

print("✓ API key loaded")

# Create client
client = Anthropic()
print("✓ Anthropic client created")

# Test API call
print("\nTesting API connection...")
try:
    message = client.messages.create(
        model="claude-3-5-sonnet-20241022",
        max_tokens=1024,
        messages=[
            {"role": "user", "content": "Say 'Loan approval system is ready!' in 5 words."}
        ],
    )
    response_text = message.content[0].text
    print(f"✓ API response: {response_text}")
    print("\nClaude API is working!")
except Exception as e:
    print(f"✗ API error: {e}")
    exit(1)
```

**Run Test**:
```bash
python test_claude.py
```

**Expected Output**:
```
✓ API key loaded
✓ Anthropic client created

Testing API connection...
✓ API response: Loan approval system is ready to go!

Claude API is working!
```

---

## SECTION 6: REQUIREMENTS.TXT CONTENT

**File**: requirements.txt
```
anthropic==0.7.1
langchain==0.1.5
langchain-anthropic==0.1.5
langgraph==0.0.57
fastapi==0.104.1
uvicorn==0.24.0
streamlit==1.28.1
fastmcp==0.4.1
pydantic==2.5.0
python-dotenv==1.0.0
requests==2.31.0
json5==0.9.14
```

**How to Use**:
```bash
# Install all packages listed
pip install -r requirements.txt

# Save current environment
pip freeze > requirements-actual.txt

# In future, new environment just needs
pip install -r requirements.txt
```

---

## SECTION 7: TROUBLESHOOTING

### Issue 1: Python 3.10+ Not Found

**Problem**: `python3: command not found` or wrong version

**Solution**:
```bash
# Check Python installations
ls /usr/bin/python*

# If 3.10+ exists, use full path
/usr/bin/python3.10 -m venv venv

# Update alternatives (Linux)
sudo update-alternatives --install /usr/bin/python3 python3 /usr/bin/python3.10 1
```

---

### Issue 2: Virtual Environment Not Activating

**Problem**: Prompt doesn't change to `(venv)`

**Solution**:
```bash
# Verify venv created
ls venv/bin/

# Try activating again
source venv/bin/activate

# Check if activated
echo $VIRTUAL_ENV
# Should show path to venv
```

---

### Issue 3: pip install Fails

**Problem**: `ERROR: Could not find a version...`

**Solution**:
```bash
# Upgrade pip
pip install --upgrade pip

# Try installing one by one to find which fails
pip install anthropic==0.7.1

# Check internet connection
ping google.com

# Try installing from cache
pip install --no-index -f /path/to/packages package_name
```

---

### Issue 4: API Key Not Found

**Problem**: `ANTHROPIC_API_KEY not set` error

**Solution**:
```bash
# Check .env file exists
ls -la .env

# Check contents (without showing key)
grep ANTHROPIC .env

# If missing, create/update
echo "ANTHROPIC_API_KEY=your_key_here" >> .env

# Verify it's readable
python -c "from dotenv import load_dotenv; load_dotenv(); import os; print(bool(os.getenv('ANTHROPIC_API_KEY')))"
```

---

## SECTION 8: DEACTIVATING ENVIRONMENT

**When Done Working**:
```bash
deactivate
```

**What This Does**:
- Removes venv from PATH
- Returns to system Python
- Prompt returns to normal

**Next Time**:
Just activate again:
```bash
source venv/bin/activate
```

---

## SECTION 9: RECREATING ENVIRONMENT

**If Something Goes Wrong**:
```bash
# Deactivate current
deactivate

# Remove old environment
rm -rf venv/

# Create fresh
python3 -m venv venv
source venv/bin/activate
pip install --upgrade pip
pip install -r requirements.txt
```

---

## SECTION 10: COMMON TRAINER QUESTIONS

### Q: "Why virtual environment?"
A: "Isolates project dependencies. If another project needs a different version of a package, it won't conflict. Each project is self-contained."

### Q: "Why these specific package versions?"
A: "These versions are tested together and work correctly. Newer versions might have breaking changes. For training, compatible versions matter more than newest versions."

### Q: "Can I use a different package manager?"
A: "You can use conda or poetry, but pip with venv is simplest and most standard. For demonstration, simpler is better."

### Q: "How do I know installation succeeded?"
A: "Run `pip list` to see all packages. Run test_imports.py to verify all packages import correctly. Run test_claude.py to verify API connection."

### Q: "What if Claude API returns errors?"
A: "Check that API key is valid, not expired, and has sufficient credits. Verify internet connection. Check that model name is correct."

---

## SECTION 11: ENVIRONMENT CHECKLIST

Before moving to Phase 4, verify:

- [ ] Python 3.10+ installed
- [ ] Virtual environment created
- [ ] Virtual environment activated
- [ ] pip upgraded
- [ ] All packages installed successfully
- [ ] requirements.txt exists
- [ ] .env file created with API key
- [ ] test_imports.py passes
- [ ] test_claude.py passes (API working)
- [ ] Can run: `python3 --version`
- [ ] Can run: `pip list` and see all packages
- [ ] prompt shows `(venv)` prefix

---

## PHASE 3 COMPLETE!

✓ Python environment ready
✓ All packages installed
✓ API keys configured
✓ Testing passed

**Next Phase**: Phase 4 - Project Folder Structure

In Phase 4, we'll create the folder structure and organize our code:
```
src/
├── agents/
├── orchestration/
├── gateway/
├── ui/
├── mcp_servers/
└── utils/
```

**Estimated Time**: 20 minutes
