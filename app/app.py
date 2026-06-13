import streamlit as st
import pandas as pd
import os
from databricks import sql
from dotenv import load_dotenv

load_dotenv()

# =============================
# DATABRICKS CONNECTION
# =============================

DATABRICKS_SERVER_HOSTNAME = os.getenv("DATABRICKS_SERVER_HOSTNAME")
DATABRICKS_HTTP_PATH = os.getenv("DATABRICKS_HTTP_PATH")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")


@st.cache_resource
def get_connection():
    return sql.connect(
        server_hostname=DATABRICKS_SERVER_HOSTNAME,
        http_path=DATABRICKS_HTTP_PATH,
        access_token=DATABRICKS_TOKEN
    )


def run_query(query):
    conn = get_connection()
    with conn.cursor() as cursor:
        cursor.execute(query)
        result = cursor.fetchall()
        columns = [col[0] for col in cursor.description]
        return pd.DataFrame(result, columns=columns)


# =============================
# PAGE CONFIG
# =============================

st.set_page_config(
    page_title="IT Training Analytics Platform",
    page_icon="📊",
    layout="wide"
)
def load_css():
    with open("styles/sidebar.css") as f:
        st.markdown(f"<style>{f.read()}</style>", unsafe_allow_html=True)

load_css()
# =============================
# GLOBAL SESSION STATE
# =============================

if "logged_in" not in st.session_state:
    st.session_state.logged_in = False

if "role" not in st.session_state:
    st.session_state.role = None

if "page" not in st.session_state:
    st.session_state.page = "Home"

if "run_query" not in st.session_state:
    st.session_state.run_query = run_query

# =============================
# LOGIN CONTROL
# =============================

if not st.session_state.logged_in:
    from pages import login
    login.show()
    st.stop()

# =============================
# SIDEBAR NAVIGATION
# =============================

with st.sidebar:
    st.markdown("### IT Training Analytics")  
    st.markdown("Training Intelligence Platform")

    pages = {
    "🏠 Home": "Home",
    "📚 Training Catalog": "Training Catalog",   # ✅ NEW
    "🎓 Training Registration": "Training Registration",
    "💬 Feedback Submission": "Feedback Submission",
    "📊 Analytics Dashboard": "Analytics Dashboard",
    "🤖 ML Prediction": "ML Prediction",
    "📡 ML Monitoring": "ML Monitoring",
    "💡 AI Assistant": "AI Assistant",
    "⚙️ Admin Panel": "Admin Panel",
    "🧩 Feedback Intelligence": "Feedback Intelligence"
    }

    for label, page_name in pages.items():

        # =============================
        # ROLE-BASED ACCESS (FINAL CLEAN)
        # =============================

        # 👤 USER ACCESS
        if st.session_state.role == "user":
            if page_name not in [
                "Home",
                "Training Catalog",
                "Training Registration",
                "Feedback Submission"
            ]:
                continue

        # 🛠 ADMIN ACCESS
        if st.session_state.role == "admin":
            if page_name in [
                "Training Registration",
                "Training Catalog",
                "Feedback Submission"
            ]:
                continue
    
        # Determine button type
        is_active = (st.session_state.page == page_name)
        style_type = "primary" if is_active else "secondary"
    
        # Button click
        if st.button(label, use_container_width=True, type=style_type, key=f"btn_{page_name}"):
            st.session_state.page = page_name
            st.rerun()

    st.divider()
    # Logout button with bold styling
    if st.button("🚪 LOGOUT", use_container_width=True):
        st.session_state.logged_in = False
        st.rerun()

# Global CSS for Sidebar Font Size
st.markdown("""
<style>
    /* Increase Sidebar Button Font Size and Weight */
    section[data-testid="stSidebar"] .stButton button {
        font-size: 16px !important;
        font-weight: 700 !important;
        text-transform: none;
    }
    div[data-testid="stSidebar"] hr + div .stButton button {
    background-color: #ef4444 !important;
    color: white !important;
    border: none !important;
    margin-top: 15px !important;
    font-weight: 700 !important;
    }
    div[data-testid="stSidebar"] hr + div .stButton button:hover {
    background-color: #dc2626 !important;
    transform: translateX(2px);
}
</style>
""", unsafe_allow_html=True)

# =============================
# PAGE ROUTING
# =============================

if st.session_state.page == "Home":
    from pages import home
    home.show()

elif st.session_state.page == "Training Catalog":
    from pages import training_catalog
    training_catalog.show()

elif st.session_state.page == "Training Registration":
    from pages import training_registration
    training_registration.show()

elif st.session_state.page == "Feedback Submission":
    from pages import feedback_submission
    feedback_submission.show()

elif st.session_state.page == "Analytics Dashboard":
    from pages import analytics_dashboard
    analytics_dashboard.show()

elif st.session_state.page == "ML Prediction":
    from pages import ml_prediction
    ml_prediction.show()

elif st.session_state.page == "ML Monitoring":
    from pages import ml_monitoring
    ml_monitoring.show()

elif st.session_state.page == "AI Assistant":
    from pages import ai_assistant
    ai_assistant.show()

elif st.session_state.page == "Admin Panel":
    from pages import admin_panel
    admin_panel.show()

elif st.session_state.page == "Feedback Intelligence":
    from pages import admin_feedback_intelligence
    admin_feedback_intelligence.show()