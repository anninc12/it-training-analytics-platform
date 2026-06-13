import streamlit as st
import pandas as pd
import joblib
from datetime import datetime

def show():
    run_query = st.session_state.run_query

    # ============================================
    # PROFESSIONAL STYLING
    # ============================================
    st.markdown("""
        <style>

        .block-container {
            padding-top: 1.5rem !important;
            background: white !important;
        }

        .feedback-header h1 {
            color: #1e3a8a !important;
            font-weight: 700;
        }

        .feedback-header p {
            color: #64748b;
            font-size: 0.95rem;
        }

        .profile-card {
            background: #e0f2fe !important;
            border-left: 6px solid #0284c7 !important;
            padding: 1rem;
            border-radius: 10px;
            margin-bottom: 1.5rem;
        }

        .section-header {
            background: #eff6ff;
            padding: 12px 18px;
            border-radius: 10px;
            color: #1e3a8a;
            font-weight: 700;
            border-left: 5px solid #3b82f6;
            margin-bottom: 15px;
            margin-top: 10px;
        }

        textarea {
            background-color: #f8fafc !important;
            border: 1px solid #cbd5f5 !important;
            border-radius: 10px !important;
            padding: 10px !important;
        }

        div[role="radiogroup"] label {
            color: #1e3a8a !important;
            font-weight: 500;
        }

        .centered-success {
            text-align: center;
            padding: 15px;
            border-radius: 10px;
            background-color: #d4edda;
            color: #155724;
            border: 1px solid #c3e6cb;
            margin-top: 15px;
        }

        /* Submit button */
        [data-testid="stFormSubmitButton"] button {
            background: linear-gradient(135deg, #3b82f6, #2563eb) !important;
            color: white !important;
            font-weight: 700 !important;
            border-radius: 10px !important;
            height: 48px !important;
            width: 100% !important;
            border: none !important;
            font-size: 1rem !important;
            letter-spacing: 0.5px !important;
            box-shadow: 0 4px 15px rgba(30, 58, 138, 0.3) !important;
        }

        [data-testid="stFormSubmitButton"] button:hover {
            background: linear-gradient(135deg, #2563eb, #1e3a8a) !important;
            transform: translateY(-2px);
            box-shadow: 0 8px 20px rgba(30, 58, 138, 0.4) !important;
        }

        /* Widget labels */
        [data-testid="stWidgetLabel"] p {
            font-size: 1rem !important;
            font-weight: 600 !important;
            color: #1e3a8a !important;
        }

        /* Style star number buttons to look minimal */
        section.main .stButton > button {
            background: transparent !important;
            border: 1px solid #e2e8f0 !important;
            border-radius: 8px !important;
            color: #1e3a8a !important;
            font-weight: 600 !important;
            padding: 4px 8px !important;
        }
        section.main .stButton > button:hover {
            background: #eff6ff !important;
            border-color: #3b82f6 !important;
        }

        /* CHANGE 1: Match border color to registration page (blue) */
        [data-testid="stVerticalBlockBorderWrapper"] {
            border: 2px solid #3b82f6 !important;
            border-radius: 15px !important;
            box-shadow: 0 15px 35px -5px rgba(59, 130, 246, 0.15) !important;
        }

        /* Remove default border/padding from the inner form
           so the outer container border is the only one shown */
        [data-testid="stForm"] {
            border: none !important;
            padding: 0 !important;
            box-shadow: none !important;
        }

        /* CHANGE 3: Skill Improvement slider — match registration page blue style */
        div[data-baseweb="slider"] > div > div {
            background-color: #1e3a8a !important;
        }
        div[data-baseweb="slider"] > div {
            margin-left: 10px;
            margin-right: 10px;
            background: transparent !important;
        }
        div[data-baseweb="slider"] > div > div {
            background: #cbd5f5 !important;
        }
        div[data-baseweb="slider"] > div > div > div {
            background: linear-gradient(90deg, #1e3a8a, #3b82f6) !important;
        }
        div[data-baseweb="slider"] > div > div > div > div {
            background: transparent !important;
        }
        div[data-baseweb="slider"] [role="slider"] {
            background-color: #1e3a8a !important;
            border: 2px solid white !important;
        }

        </style>
    """, unsafe_allow_html=True)

    # ============================================
    # HEADER
    # ============================================
    st.markdown("""
        <div class="feedback-header">
            <h1>💬 Training Feedback Portal</h1>
            <p>Share your learning experience & get AI-powered insights</p>
        </div>
    """, unsafe_allow_html=True)

    # ============================================
    # LOAD MODEL
    # ============================================
    @st.cache_resource
    def load_artifacts():
        try:
            model = joblib.load("models/training_model.pkl")
            type_encoder = joblib.load("models/type_encoder.pkl")
            diff_encoder = joblib.load("models/difficulty_encoder.pkl")
            feature_order = joblib.load("models/feature_order.pkl")
            return model, type_encoder, diff_encoder, feature_order
        except:
            return None, None, None, None

    model, type_encoder, diff_encoder, feature_order = load_artifacts()

    # ============================================
    # GET EMPLOYEE
    # ============================================
    emp_id = st.session_state.get("emp_id")

    if not emp_id:
        st.warning("⚠ Please complete registration first.")
        return

    emp_df = run_query(f"""
        SELECT *
        FROM training_project.training_registration
        WHERE employee_id_std = '{emp_id}'
        ORDER BY created_at DESC
        LIMIT 1
    """)

    if emp_df.empty:
        st.error("No registration found")
        return

    emp_data = emp_df.iloc[0]

    # ============================================
    # PROFILE CARD (outside container)
    # ============================================
    st.markdown(f"""
        <div class="profile-card">
            <b>👤 Employee:</b> {emp_data['employee_id_std']}<br>
            <b>📌 User Type:</b> {emp_data['user_type']}<br>
            <b>🏢 Department:</b> {emp_data['department']}<br>
            <b>📚 Training:</b> {emp_data['training_name']}
        </div>
    """, unsafe_allow_html=True)

    # ============================================
    # OUTER CONTAINER — Rating + Form both inside
    # ============================================
    with st.container(border=True):

        # ── SECTION 1: RATING (inside container) ───────
        st.markdown('<div class="section-header">⭐ Rate Your Experience</div>', unsafe_allow_html=True)

        if "rating" not in st.session_state:
            st.session_state.rating = 0

        rating = st.session_state.rating

        # CHANGE 2: More spacing between stars using gap in span style
        star_display = ""
        for i in range(1, 6):
            if i <= rating:
                star_display += f'<span style="font-size:44px; color:#fbbf24; margin-right:10px;">&#9733;</span>'
            else:
                star_display += f'<span style="font-size:44px; color:#d1d5db; margin-right:10px;">&#9734;</span>'

        st.markdown(f'<div>{star_display}</div>', unsafe_allow_html=True)

        st.markdown("<div style='margin-top:8px;'></div>", unsafe_allow_html=True)

        btn_cols = st.columns([1, 1, 1, 1, 1, 5])
        for i in range(5):
            with btn_cols[i]:
                if st.button(f"{i+1}✦", key=f"star_{i}"):
                    st.session_state.rating = i + 1
                    st.rerun()

        # ── FORM inside the same container ─────────────
        with st.form("feedback_form", border=False):

            selected_program = emp_data['training_name']

            # ── SECTION 2: COMPLETION STATUS ───────────
            st.markdown('<div class="section-header">📋 Completion Status</div>', unsafe_allow_html=True)

            completion_status = st.radio(
                "How far did you progress in this training?",
                ["COMPLETED", "IN PROGRESS", "DROPPED"],
                horizontal=True
            )

            # ── SECTION 3: YOUR EXPERIENCE ─────────────
            st.markdown('<div class="section-header">📝 Your Experience</div>', unsafe_allow_html=True)

            feedback_text = st.text_area(
                "Share your detailed feedback",
                height=150,
                placeholder="What did you learn? What could be improved?"
            )

            # CHANGE 3 & 4: skill_improvement full width, would_recommend below it (not same row)
            skill_improvement = st.select_slider(
                "Skill Improvement",
                options=["Low", "Moderate", "High"],
                value="Moderate"
            )

            # CHANGE 4: would_recommend moved below, full width, not in same row
            would_recommend = st.selectbox(
                "Would you recommend this training?",
                ["Yes", "Maybe", "No"]
            )

            st.write("")

            # ── SUBMIT BUTTON ───────────────────────────
            submit = st.form_submit_button("SUBMIT FEEDBACK", use_container_width=True)

    # ============================================
    # SUBMIT LOGIC (outside container)
    # ============================================
    if submit:
        satisfaction = st.session_state.rating
        prediction = 1 if satisfaction >= 4 else 0
        confidence = satisfaction / 5

        run_query(f"""
            INSERT INTO training_project.silver_feedback (
                employee_id,
                training_program_name,
                completion_status,
                satisfaction_score,
                skill_improvement,
                recommendation,
                feedback_comments,
                prediction,
                confidence_score,
                feedback_date
            )
            VALUES (
                '{emp_id}',
                '{selected_program}',
                '{completion_status}',
                {satisfaction},
                '{skill_improvement}',
                '{would_recommend}',
                '{feedback_text}',
                {prediction},
                {confidence},
                CURRENT_TIMESTAMP()
            )
        """)

        st.markdown("""
            <div class="centered-success">
                ✅ Feedback submitted successfully!
            </div>
        """, unsafe_allow_html=True)

    # ============================================
    # FOOTER
    # ============================================
    st.markdown(f"""
        <div style='text-align:center;color:#94a3b8;font-size:0.7rem;margin-top:2rem;'>
            TRAINING SYSTEM • {datetime.now().strftime("%Y-%m-%d %H:%M")}
        </div>
    """, unsafe_allow_html=True)


if __name__ == "__main__":
    show()