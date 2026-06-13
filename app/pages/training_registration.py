import streamlit as st
import pandas as pd
import joblib
import random
from datetime import datetime

# ============================================
# LOAD MODEL (KEPT BUT NOT USED)
# ============================================
@st.cache_resource
def load_artifacts():
    model = joblib.load("models/training_model.pkl")
    type_encoder = joblib.load("models/type_encoder.pkl")
    diff_encoder = joblib.load("models/difficulty_encoder.pkl")
    feature_order = joblib.load("models/feature_order.pkl")
    return model, type_encoder, diff_encoder, feature_order

model, type_encoder, diff_encoder, feature_order = load_artifacts()

# ============================================
# UI & STYLING
# ============================================
def show():
    st.markdown("""
        <style>
        /* 1. MOVE TO TOP */
        .block-container {
            padding-top: 0.5rem !important;
        }

        /* 2. SIDEBAR BUTTONS (STRICTLY UNTOUCHED) */
        [data-testid="stSidebar"] .stButton > button {
            width: 100%;
            border-radius: 10px;
            border: 1px solid #e2e8f0;
            background-color: white;
            color: #475569;
            text-align: left;
            padding: 10px 15px;
            font-weight: 500;
        }
        [data-testid="stSidebar"] .stButton > button:hover {
            background-color: #f1f5f9;
            border-color: #3b82f6;
            color: #1e3a8a;
        }

        /* 3. MAIN FORM BORDER & ATTRACTIVE CARD */
        [data-testid="stForm"] {
            border: 2px solid #3b82f6 !important;
            border-radius: 15px !important;
            padding: 30px !important;
            background-color: #ffffff;
            box-shadow: 0 15px 35px -5px rgba(59, 130, 246, 0.15);
            margin-bottom: 30px !important;
        }

        /* 4. PERFECT BLUE SLIDER (REPLACED RED) */
        div[data-baseweb="slider"] > div > div {
            background-color: #1e3a8a !important;
        }
        div[data-baseweb="slider"] > div {
            margin-left: 10px;
            margin-right: 10px;
        }
        /* This colors the actual active progress bar */
        div[data-baseweb="slider"] div[style*="left: 0%"] {
            background: linear-gradient(90deg, #1e3a8a, #3b82f6) !important;
        }

        /* 🔥 REMOVE LEFT & RIGHT BLUE EDGE BLOCKS (FINAL FIX) */
        div[data-baseweb="slider"] > div {
            background: transparent !important;
        }

        /* Track line */
        div[data-baseweb="slider"] > div > div {
            background: #cbd5f5 !important;
        }

        /* Active progress */
        div[data-baseweb="slider"] > div > div > div {
            background: linear-gradient(90deg, #1e3a8a, #3b82f6) !important;
        }

        /* REMOVE EDGE BLOCKS (REAL TARGET) */
        div[data-baseweb="slider"] > div > div > div > div {
            background: transparent !important;
        }

        /* Slider thumb */
        div[data-baseweb="slider"] [role="slider"] {
            background-color: #1e3a8a !important;
            border: 2px solid white !important;
        }
        
        /* 5. LIGHTER SECTION HEADERS */
        .section-header {
            background: #eff6ff;
            padding: 12px 18px;
            border-radius: 10px;
            color: #1e3a8a;
            font-weight: 700;
            border-left: 5px solid #3b82f6;
            margin-bottom: 15px;
            display: flex;
            align-items: center;
            gap: 10px;
        }

        /* 🔥 FORCE BUTTON COLOR (FINAL FIX) */
        [data-testid="stFormSubmitButton"] button {
            background-color: #3b82f6 !important;
            color: white !important;
            border: none !important;
            padding: 18px !important;
            border-radius: 12px !important;
            font-weight: 800 !important;
            font-size: 1rem !important;
            letter-spacing: 0.5px !important;
            box-shadow: 0 4px 15px rgba(30, 58, 138, 0.3) !important;
        }

        /* HOVER */
        [data-testid="stFormSubmitButton"] button:hover {
            background-color: #1e3a8a !important;
            transform: translateY(-3px);
            box-shadow: 0 10px 20px rgba(30, 58, 138, 0.4);
        }

        /* CLICK */
        [data-testid="stFormSubmitButton"] button:active {
            background-color: #1e40af !important;
            transform: scale(0.98);
        }
        }
        @keyframes slideInUp {
            from {
                transform: translateY(50px);
                opacity: 0;
            }
            to {
                transform: translateY(0);
                opacity: 1;
            }
        }

        /* Status Message Styling */
        .status-high {
            background:rgba(35, 226, 162, 0.877);
            border: 1px solid rgba(16, 185, 129, 0.5);
            border-radius: 50px;
            padding: 15px 25px;
            color: #000000;
            font-weight: 700;
            font-size: 1.2rem;
            backdrop-filter: blur(10px);
            margin-bottom: 20px;
            text-align: center;
        }
        
        .status-moderate {
            background: rgba(245, 159, 11, 0.89);
            border: 1px solid rgba(245, 158, 11, 0.5);
            border-radius: 50px;
            padding: 15px 25px;
            color: #ffffff;
            font-weight: 700;
            font-size: 1.2rem;
            backdrop-filter: blur(10px);
            margin-bottom: 20px;
            text-align: center;
        }
        
        .status-low {
            background: rgba(240, 83, 83, 0.856);
            border: 1px solid rgba(239, 68, 68, 0.5);
            border-radius: 50px;
            padding: 15px 25px;
            color: #ffffff;
            font-weight: 700;
            font-size: 1.2rem;
            backdrop-filter: blur(10px);
            margin-bottom: 20px;
            text-align: center;
        }
        
        @keyframes pulse {
            0% { box-shadow: 0 0 0 0 rgba(255,255,255,0.4); }
            70% { box-shadow: 0 0 0 10px rgba(255,255,255,0); }
            100% { box-shadow: 0 0 0 0 rgba(255,255,255,0); }
        }

        /* Custom Progress Bar */
        .stProgress > div > div > div > div {
            background-image: linear-gradient(90deg, #4facfe 0%, #00f2fe 100%) !important;
            height: 12px !important;
            border-radius: 10px !important;
        }

        /* 8. KPI CARD STYLING - PROFESSIONAL VARIATIONS */
        .kpi-card {
            background: rgba(255,255,255,0.1);
            backdrop-filter: blur(10px);
            padding: 18px;
            border-radius: 16px;
            border: 1px solid rgba(255,255,255,0.2);
            box-shadow: 0 2px 6px rgba(0,0,0,0.08);
            text-align: center;
            transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
            height: 130px;
            display: flex;
            flex-direction: column;
            justify-content: center;
            align-items: center;
        }
        .kpi-card:hover {
            transform: translateY(-3px);
            box-shadow: 0 20px 30px rgba(0,0,0,0.2);
            border-color: rgba(255,255,255,0.4);
        }
        
        /* Different colors for each KPI card */
        .kpi-card-1 {
            background: linear-gradient(135deg, #4665f0 0%, #764ba2 100%);
        }
        .kpi-card-2 {
            background:linear-gradient(135deg, #d04fdf 0%, #f5576c 100%);
        }
        .kpi-card-3 {
            background: linear-gradient(135deg, #3498f0 0%,rgba(44, 179, 154, 0.89)100%);
        }
        .kpi-card-4 {
            background: linear-gradient(135deg, #05b43f 0%, #2db49be3 100%);
        }
        
        .kpi-title {
            font-size: 0.75rem;
            color: rgba(255,255,255,0.8);
            font-weight: 700;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 8px;
        }
        
        .kpi-value {
            font-size: 1.2rem;
            font-weight: 800;
            color: #ffffff;
            text-align: center;
            word-wrap: break-word;
        }

        .status-pill {
            padding: 5px 14px;
            border-radius: 30px;
            font-size: 0.75rem;
            font-weight: 800;
        }
        
        /* Forecast Insights Title */
        .forecast-title {
            color: #000000;
            font-size: 1.3rem;
            font-weight: 700;
            margin-bottom: 20px;
            text-transform: uppercase;
            letter-spacing: 2px;
            text-align: center;
        }
        
        @keyframes glow {
            from { text-shadow: 0 0 10px #fff, 0 0 20px #fff; }
            to { text-shadow: 0 0 20px #fff, 0 0 30px #00f2fe; }
        }

        .success-msg {
            background: #ecfdf5;
            color: #065f46;
            padding: 12px 18px;
            border-radius: 10px;
            font-weight: 600;
            margin-bottom: 20px;
            border: 1px solid #a7f3d0;
            text-align: center;
        }
        /* 1. Style the Select User Type Label */
        [data-testid="stWidgetLabel"] p {
            font-size: 1.1rem !important;
            font-weight: 700 !important;
            color: #1e3a8a !important; /* Professional Dark Blue */
            margin-bottom: 8px
        }

        /* 2. Center the text inside the Selectbox (e.g., INTERN) */
        div[data-baseweb="select"] > div {
            text-align: center !important;
            display: flex;
            justify-content: center;
        }
        div[data-baseweb="select"] [data-testid="stSelectboxVirtualFocus"] {
            text-align: center !important;
            padding-left: 35px !important; /* Offsets the arrow space to keep text truly centered */
        }
        </style>
    """, unsafe_allow_html=True)

    # 1. HEADER
    col_title, col_status = st.columns([2, 1])
    with col_title:
        st.markdown("<h1 style='color:#1e3a8a; margin-top:0;'>🎓 Training Enrollment</h1>", unsafe_allow_html=True)
        st.markdown("<p style='color:#64748b; font-size:1.0rem; margin-top:-5px;'>Enterprise Registration & Performance Forecasting</p>", unsafe_allow_html=True)

    model, type_encoder, diff_encoder, feature_order = load_artifacts()
    with col_status:
        st.markdown("<div style='height:15px;'></div>", unsafe_allow_html=True)
        if model is not None:
            st.markdown('<span class="status-pill" style="background:#dcfce7; color:#166534; font-size:0.88rem;">● ML ENGINE ONLINE</span>', unsafe_allow_html=True)
        else:
            st.markdown('<span class="status-pill" style="background:#fee2e2; color:#991b1b; font-size:0.88rem;">● OFFLINE MODE</span>', unsafe_allow_html=True)

    st.write("")
    # ============================================
    # 💡 TRAINING CATALOG TIP (NEW - PROFESSIONAL)
    # ============================================
    st.markdown("""
        <div style='
            background: linear-gradient(135deg, #eff6ff, #e0f2fe);
            border-left: 5px solid #3b82f6;
            padding: 14px 18px;
            border-radius: 10px;
            margin-bottom: 20px;
            display: flex;
            align-items: center;
            gap: 12px;
            box-shadow: 0 4px 12px rgba(59,130,246,0.08);
        '>
        <div style='font-size:1.4rem;'>💡</div>
            <div>
                <div style='font-weight:720; color:#1e3a8a; font-size:0.95rem;'>
                    Smart Tip
                </div>
                <div style='color:#475569; font-size:0.88rem; margin-top:2px;'>
                    Before submitting your registration, explore the Training Catalog to select the most relevant program aligned with your role and skill level.
                </div>
            </div>
        </div>
    """, unsafe_allow_html=True)
    # 🔥 TOP ROW: User Type (left) + Employee ID (right)
    top1, top2 = st.columns([0.5, 1.5])

    with top1:
        user_type = st.selectbox(
            "Select User Type",
            ["INTERN", "FRESHER", "EMPLOYEE"],
            key="user_type",
            label_visibility="visible"
        )

    with top2:
        employee_id_std = st.session_state.get("emp_id", "N/A")
    
        st.markdown(f"""
            <div style="
            border:1px solid #e2e8f0;
            padding:10px 12px;
            border-radius:8px;
            background-color:#f8fafc;
            font-weight:600;
            color:#1e3a8a;
            height:42px;
            display: inline-block;
            float: right;
            margin-top:28px;
        ">
            Employee ID: {employee_id_std}
        </div>
        """, unsafe_allow_html=True)
    # 2. MAIN REGISTRATION CARD
    with st.form("registration_form", border=True):
        # ✅ FIX: Section header appears first, then Employee ID below it
        st.markdown('<div class="section-header">👤 Personnel Information</div>', unsafe_allow_html=True)
        
        # ADDED: Full Name input field
        name = st.text_input("Full Name", placeholder="Enter your full name")
        
        c1, c2 = st.columns(2)
        with c1:
            # ✅ Store user_type in session_state
        
            gender = st.selectbox("Gender", ["MALE", "FEMALE", "OTHER"])
            age = st.number_input("Age", 20, 60, 25)
        with c2:
            dept = st.selectbox("Department", ["IT", "HR", "FINANCE", "SALES"])
        
        # ✅ ADD THIS BLOCK IMMEDIATELY AFTER (conditional inputs moved inside form)
        role = None
        experience_years = None
        
        if user_type == "EMPLOYEE":
            st.markdown('<div class="section-header" style="margin-top:20px;">🧾 Employee Details</div>',unsafe_allow_html=True)
            role = st.text_input("Job Role")
            experience_years = st.number_input("Years at Company", 0, 40, 1)
        
        st.markdown('<div class="section-header" style="margin-top:20px;">📘 Program Specifications</div>', unsafe_allow_html=True)
        c3, c4 = st.columns(2)
        with c3:
            training_name = st.text_input("Program Title", placeholder="Ex: Databricks Medallion Architecture")
            training_type = st.selectbox("Category", ["TECHNICAL", "SOFT SKILLS"])
        with c4:
            # REMOVED: training_mode = st.selectbox("Delivery Mode", ["ONLINE", "OFFLINE"])
            difficulty_level = st.selectbox("Skill Proficiency", ["BEGINNER", "INTERMEDIATE", "ADVANCED"])

        st.write("")
        training_days = st.slider(
            "Anticipated Training Duration (Days)",
            min_value=1,
            max_value=30,
            value=5,
            step=1
        )

        st.caption(f"Selected Duration: {training_days} days")
        
        # Action Button
        submit = st.form_submit_button("REGISTER FOR TRAINING", use_container_width=True)
    
    # 3. RESULTS DISPLAY (OUTSIDE THE CARD NOW)
    if submit:
        training_hours = min(training_days * 8, 120)
        
        # ADDED: Default values for new fields
        education = "BACHELOR"
        specialization = "GENERAL"
        college_name = "N/A"
        
        training_id = f"TR{random.randint(100,999)}"
        registration_date = datetime.today().date()
        
        # RENAMED: Using new variable names
        experience_years = experience_years if experience_years is not None else 1
        role = role if role is not None else "NA"
        
        # ===============================
        # 🔥 FETCH TRAINER FROM DATABRICKS
        # ===============================
        try:
            query = f"""
                SELECT trainer_name 
                FROM training_project.silver_training_programs
                WHERE UPPER(training_program_name) LIKE UPPER('%{training_name}%')
                LIMIT 1
            """
            trainer_df = st.session_state.run_query(query)
            trainer_name = trainer_df.iloc[0]["trainer_name"] if not trainer_df.empty else "Assigned by L&D Team"
        except:
            trainer_name = "Assigned by L&D Team"

        # ============================================
        # 💾 SAVE TO DELTA TABLE (UPDATED QUERY)
        # ============================================
        try:
            insert_query = f"""
                INSERT INTO training_project.training_registration (
                employee_id_std,
                training_id_std,
                name,
                age,
                gender,
                education_level,
                specialization,
                user_type,
                college_name,
                experience_years,
                department,
                role,
                registration_date,
                training_name,
                training_type,
                difficulty_level,
                duration_days,
                trainer_name,
                created_at
                )
            VALUES (
            '{employee_id_std}',
            '{training_id}',
            '{name}',
            {age},
            '{gender}',
            '{education}',
            '{specialization}',
            '{user_type}',
            '{college_name}',
            {experience_years},
            '{dept}',
            '{role}',
            CURRENT_DATE(),
            '{training_name}',
            '{training_type}',
            '{difficulty_level}',
            {training_days},
            '{trainer_name}',
            CURRENT_TIMESTAMP()
            )
            """

            st.session_state.run_query(insert_query)

            st.toast("Record saved to system successfully!", icon="✅")

        except Exception as e:
            st.error(f"❌ System Sync Failed: {e}")

        # ===============================
        # 🎯 PROFESSIONAL RESULT CARD
        # ===============================

        # ✅ THANK YOU MESSAGE
        st.markdown(f"""
        <div class="success-msg">
            ✅ Thank you for registering! Your training request has been successfully submitted.
        </div>
        """, unsafe_allow_html=True)

        # ✅ KPI ROW
        k1, k2, k3, k4 = st.columns([1,1,1,1], gap="large")

        with k1:
            st.markdown(f"""
            <div class="kpi-card kpi-card-1">
                <div class="kpi-title">REGISTRATION ID</div>
                <div class="kpi-value">{employee_id_std}</div>
            </div>
            """, unsafe_allow_html=True)

        with k2:
            st.markdown(f"""
            <div class="kpi-card kpi-card-2">
                <div class="kpi-title">TRAINING HOURS</div>
                <div class="kpi-value">{training_hours} Hrs</div>
            </div>
            """, unsafe_allow_html=True)

        with k3:
            st.markdown(f"""
            <div class="kpi-card kpi-card-3">
                <div class="kpi-title">TRAINER</div>
                <div class="kpi-value">{trainer_name}</div>
            </div>
            """, unsafe_allow_html=True)

        with k4:
            st.markdown(f"""
            <div class="kpi-card kpi-card-4">
                <div class="kpi-title">CATEGORY</div>
                <div class="kpi-value">{training_type}</div>
            </div>
            """, unsafe_allow_html=True)

        # CLOSE CARD
        st.markdown('</div>', unsafe_allow_html=True)

    st.markdown(f"<p style='text-align:center; color:#94a3b8; font-size:0.7rem; margin-top:40px; font-weight:500;'>INTERNAL IT ANALYTICS SYSTEM • {datetime.now().year}</p>", unsafe_allow_html=True)

if __name__ == "__main__":
    show()