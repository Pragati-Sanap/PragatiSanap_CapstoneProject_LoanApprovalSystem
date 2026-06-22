"""
Streamlit UI for Loan Approval System

Interactive web interface for loan application analysis.
Displays real-time results from the 4-agent pipeline.

Features:
  - Loan application form
  - Real-time analysis display
  - Decision visualization
  - Case tracking
"""

import streamlit as st
import requests
import json
from datetime import datetime

# Page configuration
st.set_page_config(
    page_title="Loan Approval System",
    page_icon="💰",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Custom CSS
st.markdown("""
    <style>
    .header {
        background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
        padding: 20px;
        border-radius: 10px;
        color: white;
        margin-bottom: 20px;
    }
    .approve {
        background-color: #d4edda;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #28a745;
    }
    .reject {
        background-color: #f8d7da;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #dc3545;
    }
    .review {
        background-color: #fff3cd;
        padding: 15px;
        border-radius: 5px;
        border-left: 5px solid #ffc107;
    }
    </style>
""", unsafe_allow_html=True)

# API Configuration
API_BASE_URL = "http://localhost:8000"


def check_api_health():
    """Check if API is running."""
    try:
        response = requests.get(f"{API_BASE_URL}/health", timeout=2)
        return response.status_code == 200
    except:
        return False


def analyze_loan(applicant_data):
    """Call the API to analyze a loan application."""
    try:
        response = requests.post(
            f"{API_BASE_URL}/analyze-loan",
            json=applicant_data,
            timeout=10
        )
        if response.status_code == 200:
            return response.json()
        else:
            return {"error": f"API Error: {response.status_code}"}
    except requests.exceptions.ConnectionError:
        return {"error": "Cannot connect to API. Is it running?"}
    except Exception as e:
        return {"error": str(e)}


def display_header():
    """Display application header."""
    st.markdown("""
    <div class="header">
        <h1>💰 Intelligent Loan Approval System</h1>
        <p>Agentic AI-powered analysis with 4-agent orchestration</p>
    </div>
    """, unsafe_allow_html=True)


def display_application_form():
    """Display loan application form."""
    st.subheader("📝 Loan Application Form")

    with st.form("loan_application"):
        col1, col2 = st.columns(2)

        with col1:
            applicant_id = st.text_input(
                "Applicant ID",
                value="APP",
                help="Unique identifier for applicant"
            )
            age = st.number_input(
                "Age",
                min_value=18,
                max_value=100,
                value=35,
                step=1,
                help="Applicant age (18-100)"
            )
            income = st.number_input(
                "Annual Income ($)",
                min_value=0,
                value=75000,
                step=1000,
                help="Annual income in dollars"
            )
            employment_type = st.selectbox(
                "Employment Type",
                ["employed", "self_employed", "unemployed"],
                help="Current employment status"
            )

        with col2:
            credit_score = st.number_input(
                "Credit Score",
                min_value=300,
                max_value=850,
                value=720,
                step=10,
                help="Credit score (300-850)"
            )
            loan_amount = st.number_input(
                "Loan Amount ($)",
                min_value=0,
                value=150000,
                step=5000,
                help="Requested loan amount"
            )
            loan_tenure = st.number_input(
                "Loan Tenure (years)",
                min_value=1,
                max_value=30,
                value=5,
                step=1,
                help="Loan duration in years"
            )
            location = st.selectbox(
                "Location",
                ["urban", "suburban", "rural"],
                help="Applicant location type"
            )

        col3, col4 = st.columns(2)
        with col3:
            existing_liabilities = st.number_input(
                "Existing Liabilities ($)",
                min_value=0,
                value=25000,
                step=1000,
                help="Current debt obligations"
            )

        submitted = st.form_submit_button(
            "📊 Analyze Application",
            use_container_width=True
        )

    if submitted:
        applicant_data = {
            "applicant_id": applicant_id,
            "age": int(age),
            "income": float(income),
            "employment_type": employment_type,
            "credit_score": int(credit_score),
            "loan_amount": float(loan_amount),
            "loan_tenure": int(loan_tenure),
            "existing_liabilities": float(existing_liabilities),
            "location": location,
        }

        with st.spinner("🔄 Analyzing application..."):
            result = analyze_loan(applicant_data)

        if result.get("error"):
            st.error(f"❌ Error: {result['error']}")
        else:
            return result

    return None


def display_decision_result(result):
    """Display decision result with visualization."""
    decision_result = result.get("decision_result", {})
    decision = decision_result.get("decision", "UNKNOWN")
    risk_score = decision_result.get("risk_score", 0)
    confidence = decision_result.get("confidence", 0)

    # Color coding for decision
    if decision == "APPROVE":
        st.markdown(f"""
        <div class="approve">
            <h3>✅ APPLICATION APPROVED</h3>
            <p><strong>Risk Score:</strong> {risk_score:.0f}/100 (Low Risk)</p>
            <p><strong>Confidence:</strong> {confidence:.0%}</p>
            <p>{decision_result.get('explanation', '')}</p>
        </div>
        """, unsafe_allow_html=True)
    elif decision == "REJECT":
        st.markdown(f"""
        <div class="reject">
            <h3>❌ APPLICATION REJECTED</h3>
            <p><strong>Risk Score:</strong> {risk_score:.0f}/100 (High Risk)</p>
            <p><strong>Confidence:</strong> {confidence:.0%}</p>
            <p>{decision_result.get('explanation', '')}</p>
        </div>
        """, unsafe_allow_html=True)
    else:  # REQUIRES_MANUAL_REVIEW
        st.markdown(f"""
        <div class="review">
            <h3>🔄 REQUIRES MANUAL REVIEW</h3>
            <p><strong>Risk Score:</strong> {risk_score:.0f}/100 (Medium Risk)</p>
            <p><strong>Confidence:</strong> {confidence:.0%}</p>
            <p>{decision_result.get('explanation', '')}</p>
        </div>
        """, unsafe_allow_html=True)

    # Decision factors
    if decision_result.get("decision_factors"):
        st.subheader("📌 Key Decision Factors")
        for i, factor in enumerate(decision_result.get("decision_factors", []), 1):
            st.write(f"{i}. {factor}")


def display_profile_analysis(result):
    """Display profile analysis from Agent 1."""
    profile = result.get("profile_analysis", {})

    col1, col2, col3, col4 = st.columns(4)

    with col1:
        st.metric(
            "Income Stability",
            f"{profile.get('income_stability_score', 0):.0f}",
            "/100"
        )

    with col2:
        st.metric(
            "Employment Risk",
            f"{profile.get('employment_risk', 0):.0f}",
            "/100"
        )

    with col3:
        credit_history = profile.get("credit_history")
        st.metric(
            "Credit History",
            credit_history if credit_history else "N/A"
        )

    with col4:
        completeness = profile.get("completeness", {})
        st.metric(
            "Data Complete",
            "✓" if completeness.get("is_complete") else "✗"
        )


def display_financial_analysis(result):
    """Display financial analysis from Agent 2."""
    financial = result.get("financial_analysis", {})

    col1, col2, col3 = st.columns(3)

    with col1:
        st.metric(
            "Debt-to-Income",
            f"{financial.get('debt_to_income_ratio', 0):.1%}"
        )

    with col2:
        st.metric(
            "Credit Risk",
            f"{financial.get('credit_risk_score', 0):.0f}",
            "/100"
        )

    with col3:
        st.metric(
            "Loan Risk",
            f"{financial.get('loan_risk_score', 0):.0f}",
            "/100"
        )

    # Anomalies
    if financial.get("anomalies"):
        st.warning("⚠️ Anomalies Detected:")
        for anomaly in financial.get("anomalies", []):
            st.write(f"• {anomaly}")


def display_compliance_result(result):
    """Display compliance and case information."""
    compliance = result.get("compliance_result", {})

    col1, col2 = st.columns(2)

    with col1:
        st.info(f"**Case ID:** {compliance.get('case_id', 'N/A')}")
        st.info(f"**Timestamp:** {compliance.get('timestamp', 'N/A')}")

    with col2:
        st.success(f"**Action:** {compliance.get('action_taken', 'N/A')[:80]}...")

    # Customer notification
    st.subheader("📬 Customer Notification")
    st.text_area(
        "Message to send to applicant:",
        value=compliance.get("notification", ""),
        height=100,
        disabled=True
    )

    # Summary
    st.subheader("📋 Case Summary")
    st.text(compliance.get("summary", ""))


def display_full_report(result):
    """Display complete analysis report."""
    st.success("✅ Analysis Complete!")

    # Tabs for different sections
    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["Decision", "Profile", "Financial", "Compliance", "Details"]
    )

    with tab1:
        st.subheader("🎯 Loan Decision")
        display_decision_result(result)

    with tab2:
        st.subheader("👤 Applicant Profile Analysis")
        display_profile_analysis(result)

    with tab3:
        st.subheader("💳 Financial Risk Analysis")
        display_financial_analysis(result)

    with tab4:
        st.subheader("📋 Compliance & Case Management")
        display_compliance_result(result)

    with tab5:
        st.subheader("📊 Raw Analysis Data")
        st.json(result)


def main():
    """Main application."""
    display_header()

    # Sidebar
    with st.sidebar:
        st.header("⚙️ System Status")

        api_healthy = check_api_health()
        if api_healthy:
            st.success("✅ API: Connected")
        else:
            st.error("❌ API: Not Connected")
            st.warning(
                "Start the API with: "
                "`uvicorn src.gateway.fastapi_gateway:create_api_gateway --reload`"
            )

        st.divider()
        st.subheader("📚 About")
        st.write(
            "This is an intelligent loan approval system powered by agentic AI. "
            "It analyzes loan applications using 4 specialized agents and provides "
            "transparent, auditable decisions."
        )

        st.divider()
        st.subheader("🏗️ Architecture")
        st.write(
            "**4-Agent Pipeline:**\n"
            "1. Profile Agent - Analyzes applicant profile\n"
            "2. Financial Agent - Calculates financial risk\n"
            "3. Decision Agent - Makes approval decision\n"
            "4. Compliance Agent - Logs decision and generates case ID"
        )

    # Main content
    result = display_application_form()

    if result:
        st.divider()
        display_full_report(result)

        # Download option
        st.subheader("💾 Export Results")
        json_str = json.dumps(result, indent=2)
        st.download_button(
            label="Download as JSON",
            data=json_str,
            file_name=f"loan_analysis_{result.get('applicant_id', 'unknown')}.json",
            mime="application/json"
        )


if __name__ == "__main__":
    main()
