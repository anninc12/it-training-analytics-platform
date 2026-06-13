"""
🚀 Enterprise Training Analytics Dashboard (Premium Industry-Level UI)
"""
import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime
import joblib
from gtts import gTTS
import tempfile
import base64
import streamlit.components.v1 as components
import pytz
from datetime import timezone

def speak(text):
    tts = gTTS(text=text, lang='en')
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(temp_file.name)
    return temp_file.name


def speak_button(text, key):
    if f"playing_{key}" not in st.session_state:
        st.session_state[f"playing_{key}"] = False

    label = "🔊 Play" if not st.session_state[f"playing_{key}"] else "⏹ Stop"

    if st.button(label, key=key):
        if not st.session_state[f"playing_{key}"]:
            audio_file = speak(text)
            with open(audio_file, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()

            st.markdown(f"""
            <audio autoplay id="audio_{key}">
                <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
            </audio>
            """, unsafe_allow_html=True)

            st.session_state[f"playing_{key}"] = True

        else:
            st.markdown(f"""
            <script>
                var audio = document.getElementById("audio_{key}");
                if(audio){{
                    audio.pause();
                    audio.currentTime = 0;
                }}
            </script>
            """, unsafe_allow_html=True)

            st.session_state[f"playing_{key}"] = False

def show():
    run_query = st.session_state.run_query


    # =====================================================
    # 🎨 ENTERPRISE-LEVEL GLOBAL STYLING
    # =====================================================
    st.markdown("""
    <style>

    /* ── Responsive base ── */
    .block-container {
        padding-left: 1rem !important;
        padding-right: 1rem !important;
        max-width: 100% !important;
    }

    @media (max-width: 640px) {
        .block-container {
            padding-left: 0.5rem !important;
            padding-right: 0.5rem !important;
        }
    }

    /* 🚨 FORCE SIDEBAR BUTTON STYLE (DO NOT OVERRIDE) */
    section[data-testid="stSidebar"] .stButton button[kind="primary"] {
    background-color: #1e3a8a !important;
    color: white !important;
    border-left: 4px solid #3b82f6 !important;
    }

    section[data-testid="stSidebar"] .stButton button[kind="secondary"] {
    background-color: #f8fafc !important;
    color: #475569 !important;
    border: 1px solid #e2e8f0 !important;
    }

    /* Fix for selectbox labels inside the card */
    div[data-testid="stVerticalBlockBorderWrapper"]:has(.filter-anchor) label {
    color: #1e40af !important;
    font-weight: 700 !important;
    font-size: 0.95rem !important;
    }

    /* Ensure dropdowns don't get cut off */
    [data-testid="stVerticalBlock"] {
    overflow: visible !important;
    }

    h1 {
        color: #1e3a8a !important;
        font-weight: 850 !important;
        font-size: clamp(1.6rem, 5vw, 2.8rem) !important;
        letter-spacing: -0.03em !important;
        margin-top: 25px !important;
        margin-bottom: 0.5rem !important;
    }

    h2 {
        font-weight: 700 !important;
        font-size: clamp(1.2rem, 3vw, 1.75rem) !important;
        letter-spacing: -0.02em;
        margin: 2rem 0 1.5rem 0 !important;
        background: linear-gradient(135deg, #1e40af 0%, #7c3aed 50%, #db2777 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    h3 {
        font-weight: 700 !important;
        font-size: clamp(1rem, 2.5vw, 1.25rem) !important;
        color: #1E293B !important;
    }

    .stCaption {
        color: #1e40af !important;
        font-size: clamp(0.9rem, 2vw, 1.15rem) !important;
        font-weight: 600 !important;
        letter-spacing: 0.01em !important;
    }

    div[data-testid="stMetric"] {
        background: linear-gradient(135deg, #ffffff 0%, #f8fafc 100%);
        padding: 12px 10px !important;
        border-radius: 16px;
        box-shadow: 0 4px 20px rgba(0,0,0,0.08), 0 1px 3px rgba(0,0,0,0.05);
        border: 2px solid #e2e8f0;
        transition: all 0.3s cubic-bezier(0.4,0,0.2,1);
        min-height: 120px !important;
        display: flex !important;
        flex-direction: column !important;
        justify-content: center !important;
        align-items: center !important;
        text-align: center !important;
        position: relative;
        overflow: hidden;
    }
    div[data-testid="stMetric"]::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 4px;
        background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%);
        border-radius: 16px 16px 0 0;
    }
    div[data-testid="stMetric"]:hover {
        transform: translateY(-4px);
        box-shadow: 0 12px 32px rgba(0,0,0,0.12), 0 2px 6px rgba(0,0,0,0.08);
        border: 2px solid #3b82f6;
    }
    div[data-testid="stMetric"] label {
        font-size: clamp(0.7rem, 1.8vw, 0.95rem) !important;
        font-weight: 700 !important;
        color: #1e40af !important;
        letter-spacing: 0.02em;
        text-transform: uppercase;
    }
    div[data-testid="stMetric"] [data-testid="stMetricValue"] {
        font-size: clamp(1.1rem, 3vw, 1.8rem) !important;
        font-weight: 800 !important;
        color: #0f172a !important;
        word-break: break-all;
    }
    div[data-testid="stMetric"] [data-testid="stMetricDelta"] {
        font-size: clamp(0.7rem, 1.5vw, 0.9rem) !important;
        font-weight: 600 !important;
    }

    div[data-testid="stPlotlyChart"] {
        background: #ffffff;
        border-radius: 16px;
        padding: clamp(12px, 3vw, 30px);
        box-shadow: 0 4px 20px rgba(0,0,0,0.08), 0 1px 3px rgba(0,0,0,0.05);
        margin-bottom: 2rem;
        border: 2px solid #e2e8f0;
        transition: all 0.3s ease;
        min-height: 350px !important;
        width: 100% !important;
        overflow: hidden !important;
    }
    div[data-testid="stPlotlyChart"]:hover {
        box-shadow: 0 8px 28px rgba(0,0,0,0.12), 0 2px 6px rgba(0,0,0,0.08);
        border: 2px solid #cbd5e1;
    }

    .stAlert { border-radius: 12px; border: none !important; font-weight: 500 !important; font-size: 0.95rem !important; }
    div[data-baseweb="notification"] { border-radius: 12px !important; box-shadow: 0 4px 16px rgba(0,0,0,0.08) !important; }
    .stSuccess { background: linear-gradient(135deg, #d1fae5 0%, #a7f3d0 100%) !important; color: #065f46 !important; border-left: 5px solid #10b981 !important; }
    .stWarning { background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%) !important; color: #78350f !important; border-left: 5px solid #f59e0b !important; }
    .stError   { background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%) !important; color: #991b1b !important; border-left: 5px solid #ef4444 !important; }
    .stInfo    { background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%) !important; color: #1e40af !important; border-left: 5px solid #3b82f6 !important; }

    .insight-card {
        background: linear-gradient(135deg, #dbeafe 0%, #bfdbfe 100%);
        padding: 20px; border-radius: 12px; border-left: 6px solid #2563eb;
        margin: 12px 0; box-shadow: 0 4px 16px rgba(37,99,235,0.12); transition: all 0.3s ease;
    }
    .insight-card:hover { transform: translateX(6px); box-shadow: 0 6px 20px rgba(37,99,235,0.18); }
    .insight-card strong { font-size: 1.05rem; font-weight: 700; color: #1e40af; }
    .insight-card span   { font-size: 0.95rem; font-weight: 500; color: #1e293b; }

    hr {
        border: none; height: 3px;
        background: linear-gradient(90deg, #3b82f6 0%, #8b5cf6 50%, #ec4899 100%);
        opacity: 0.4; margin: 2.5rem 0; border-radius: 2px;
    }
    div[data-testid="column"] { padding: 0 4px; }


    .filter-panel-heading {
        color: #1e3a8a;
        font-size: 1.05rem;
        font-weight: 700;
        margin-bottom: 16px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .unified-drilldown-panel {
        background: linear-gradient(135deg, #f8fafc 0%, #f1f5f9 100%);
        border-radius: 20px 20px 0 0;
        padding: 20px 24px 20px 24px;
        border: 2px solid #e2e8f0;
        box-shadow: 0 4px 12px rgba(0,0,0,0.05);
        margin: 1.5rem 0 0 0;
        border-bottom: none;
        justify-content: space-between;
    }
    div[data-testid="stVerticalBlock"]:has(> .drill-filter-container) {
        width: 300px !important;
    }

    div[data-testid="stDataFrame"] {
        border-radius: 0 0 20px 20px !important;
        overflow: hidden;
        border: 2px solid #c7d2fe !important;
        border-top: none !important;
        box-shadow: 0 6px 24px rgba(37,99,235,0.10) !important;
        margin-bottom: 1.5rem;
    }

    .unified-alert-panel {
        background: linear-gradient(135deg, #fff7f7 0%, #fef2f2 100%);
        border-radius: 16px; padding: clamp(14px, 3vw, 24px) clamp(16px, 4vw, 28px);
        border: 2px solid #fecaca;
        box-shadow: 0 4px 16px rgba(239,68,68,0.08); margin: 1.5rem 0;
    }
    .unified-insights-panel {
        background: linear-gradient(135deg, #fffbeb 0%, #fef3c7 100%);
        border-radius: 16px; padding: clamp(14px, 3vw, 24px) clamp(16px, 4vw, 28px);
        border: 2px solid #fde68a;
        box-shadow: 0 4px 16px rgba(245,158,11,0.08); margin: 1.5rem 0;
    }
    .unified-recommendations-panel {
        background: linear-gradient(135deg, #f0f9ff 0%, #e0f2fe 100%);
        border-radius: 16px; padding: clamp(14px, 3vw, 24px) clamp(16px, 4vw, 28px);
        border: 2px solid #bae6fd;
        box-shadow: 0 4px 16px rgba(14,165,233,0.08); margin: 1.5rem 0;
    }
    .unified-ai-panel {
        background: linear-gradient(135deg, #faf5ff 0%, #f3e8ff 100%);
        border-radius: 16px; padding: clamp(14px, 3vw, 28px);
        border: 2px solid #d8b4fe;
        box-shadow: 0 4px 16px rgba(124,58,237,0.08); margin: 1.5rem 0;
    }
    .panel-heading {
        font-size: clamp(1rem, 2.5vw, 1.35rem); font-weight: 800; margin-bottom: 20px;
        display: flex; align-items: center; gap: 10px;
    }
    .alert-item-error   { background: linear-gradient(135deg,#fee2e2,#fecaca); border-left:5px solid #ef4444; border-radius:10px; padding:14px 18px; margin-bottom:10px; font-size:0.95rem; font-weight:600; color:#991b1b; }
    .alert-item-warning { background: linear-gradient(135deg,#fef3c7,#fde68a); border-left:5px solid #f59e0b; border-radius:10px; padding:14px 18px; margin-bottom:10px; font-size:0.95rem; font-weight:600; color:#78350f; }
    .alert-item-success { background: linear-gradient(135deg,#d1fae5,#a7f3d0); border-left:5px solid #10b981; border-radius:10px; padding:14px 18px; margin-bottom:10px; font-size:0.95rem; font-weight:600; color:#065f46; }
    .alert-item-info    { background: linear-gradient(135deg,#dbeafe,#bfdbfe); border-left:5px solid #3b82f6; border-radius:10px; padding:14px 18px; margin-bottom:10px; font-size:0.95rem; font-weight:600; color:#1e40af; }

    /* AI panel grid — stacks on mobile */
    .insight-cards-grid {
        display: grid;
        grid-template-columns: 1fr 1fr 1fr;
        gap: 16px;
        margin-top: 20px;
    }
    @media (max-width: 768px) {
        .insight-cards-grid {
            grid-template-columns: 1fr;
        }
    }
    .insight-card-inner { background:linear-gradient(135deg,#dbeafe,#bfdbfe); padding:20px; border-radius:12px; border-left:6px solid #2563eb; box-shadow:0 4px 16px rgba(37,99,235,0.12); }
    .insight-card-inner strong { font-size:1.0rem; font-weight:700; color:#1e40af; display:block; margin-bottom:8px; }
    .insight-card-inner span   { font-size:0.9rem; font-weight:500; color:#1e293b; }

    /* AI panel inner grid — stacks on mobile */
    .ai-inner-grid {
        display: grid;
        grid-template-columns: 1fr 1fr;
        gap: 16px;
        margin-bottom: 20px;
    }
    @media (max-width: 640px) {
        .ai-inner-grid {
            grid-template-columns: 1fr;
        }
    }

    div[data-baseweb="select"] { border-radius: 10px !important; }

    .main .stButton > button {
        border-radius: 10px !important;
        font-weight: 600 !important;
        border: 2px solid #3b82f6 !important;
        color: #1e40af !important;
        background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%) !important;
        font-size: clamp(0.75rem, 2vw, 0.95rem) !important;
    }

    .main .stButton > button:hover {
    background: linear-gradient(135deg,#dbeafe,#bfdbfe) !important;
    box-shadow: 0 4px 12px rgba(59,130,246,0.2) !important;
    }

    .speak-btn > button {
        border-radius: 8px !important;
        font-size: 0.78rem !important;
        font-weight: 700 !important;
        padding: 0.25rem 0.75rem !important;
        border: none !important;
        color: #ffffff !important;
        background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%) !important;
        box-shadow: 0 2px 8px rgba(59,130,246,0.35) !important;
        min-height: unset !important;
        height: 32px !important;
    }
    .speak-btn > button:hover {
        background: linear-gradient(135deg, #2563eb 0%, #5b21b6 100%) !important;
        box-shadow: 0 4px 12px rgba(59,130,246,0.45) !important;
        transform: translateY(-1px) !important;
    }

    div[data-testid="stExpander"] {
        border: none !important;
        box-shadow: none !important;
        background: transparent !important;
    }
    div[data-testid="stExpander"] > details {
        border: none !important;
        background: transparent !important;
    }
    div[data-testid="stExpander"] summary {
        background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%) !important;
        border-radius: 10px !important;
        border: none !important;
        box-shadow: none !important;
        padding: 8px 16px !important;
        font-size: 0.88rem !important;
        font-weight: 700 !important;
        color: #1e40af !important;
        width: fit-content !important;
        cursor: pointer !important;
    }
    div[data-testid="stExpander"] summary::before,div[data-testid="stExpander"] summary::after {
        display: none !important;
    }
    details {
        border: none !important;
    }

    .filter-container-box {
        background: linear-gradient(135deg, #f8fafc 0%, #eef2f7 100%);
        border-radius: 14px;
        padding: clamp(16px, 3vw, 30px);
        border: 2px solid #e2e8f0;
        box-shadow: 0 4px 16px rgba(0,0,0,0.06);
        margin-bottom: 2rem;
        display: block;
        overflow: visible !important;
    }

    .filter-title {
        color: #1e3a8a;
        font-size: clamp(0.95rem, 2vw, 1.15rem);
        font-weight: 700;
        margin-bottom: 20px;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .explain-btn-wrapper {
        display: flex;
        justify-content: flex-end;
        align-items: center;
        margin-top: -10px;
        margin-bottom: 1rem;
    }

    .tab-container {
        display: flex;
        gap: 10px;
        margin-bottom: 20px;
        flex-wrap: wrap;
    }
    .tab-btn {
        padding: 8px 18px;
        border-radius: 12px;
        font-weight: 600;
        border: 1.5px solid #e2e8f0;
        background: #f1f5f9;
        color: #475569;
        cursor: pointer;
        transition: all 0.3s ease;
        display: inline-block;
    }
    .tab-btn:hover {
        background: #e0e7ff;
        color: #1e40af;
    }
    .tab-active {
        background: linear-gradient(135deg, #2563eb, #3b82f6);
        color: white !important;
        border: none;
        box-shadow: 0 4px 12px rgba(37,99,235,0.3);
    }

    /* Header subtitle responsive */
    .dash-subtitle {
        font-size: clamp(0.85rem, 2vw, 1.1rem);
        font-weight: 600;
        color: #64748b;
        margin-top: -10px;
    }
    </style>
    """, unsafe_allow_html=True)

    # =====================================================
    # HEADER SECTION
    # =====================================================
    st.markdown("<div style='padding-top: 30px;'></div>", unsafe_allow_html=True)
    col_title, col_btn, col_refresh = st.columns([3, 1, 1])
    with col_title:
        st.markdown('<h1>📊 Training Analytics Dashboard</h1>', unsafe_allow_html=True)
        st.markdown('<p class="dash-subtitle">🚀 Enterprise Training Intelligence & AI-Powered Insights</p>', unsafe_allow_html=True)
    with col_btn:
        st.markdown("<div style='margin-top: 55px;'></div>", unsafe_allow_html=True)
        if st.button("🔊 Explain Dashboard", use_container_width=True):
            explanation = "This dashboard tracks training effectiveness, trainer performance, and completion rates."

            audio_file = speak(explanation)

            with open(audio_file, "rb") as f:
                b64 = base64.b64encode(f.read()).decode()

            st.markdown(f"""
            <audio autoplay id="main_audio">
                <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
            </audio>
            """, unsafe_allow_html=True)

    with col_refresh:
        st.markdown("<div style='margin-top: 55px;'></div>", unsafe_allow_html=True)
        if st.button("🔄 Refresh Data", use_container_width=True):
            st.cache_data.clear()
            st.cache_resource.clear()
            st.rerun()

    st.markdown("<br>", unsafe_allow_html=True)

    ist = pytz.timezone("Asia/Kolkata")

    try:
        snap_df = run_query("""
            SELECT DISTINCT snapshot_time 
            FROM training_project.gold_effectiveness_snapshots 
            ORDER BY snapshot_time DESC
        """)

        def convert_to_ist(ts):
            try:
                from datetime import datetime as dt
                if isinstance(ts, str):
                    ts_dt = dt.strptime(str(ts)[:19], "%Y-%m-%d %H:%M:%S")
                else:
                    ts_dt = ts
                if ts_dt.tzinfo is None:
                    ts_dt = ts_dt.replace(tzinfo=timezone.utc)
                return ts_dt.astimezone(ist).strftime("%d %b %Y %I:%M %p IST")
            except:
                return str(ts)[:19]

        snap_display = ["Latest (Live)"] + [convert_to_ist(t) for t in snap_df["snapshot_time"].tolist()]
        snap_values  = ["Latest (Live)"] + snap_df["snapshot_time"].tolist()
        snap_options = snap_display
    except:
        snap_display = ["Latest (Live)"]
        snap_values  = ["Latest (Live)"]
        snap_options = snap_display

    selected_snap_display = st.selectbox(
        "🕒 View Historical Snapshot",
        snap_options,
        key="snap_sel"
    )
    if selected_snap_display == "Latest (Live)":
        selected_snap = "Latest (Live)"
    else:
        try:
            idx = snap_display.index(selected_snap_display)
            selected_snap = str(snap_values[idx])[:19]
        except (ValueError, IndexError):
            selected_snap = "Latest (Live)"

    display_label = selected_snap_display if selected_snap_display else "Latest (Live)"
    st.info(f"📌 Viewing Data: {display_label}")

    if selected_snap == "Latest (Live)":
        effectiveness_table = "training_project.gold_training_effectiveness"
        trainer_table = "training_project.gold_trainer_performance"
        dropout_table = "training_project.gold_dropout_analysis"
        training_type_table = "training_project.gold_training_type_analysis"
        skill_table = "training_project.gold_skill_distribution"
        risk_table = "training_project.gold_high_risk_training"
        segment_table = "training_project.gold_user_segment_analysis"
        productivity_table = "training_project.gold_productivity_impact"
        gap_table = "training_project.gold_academic_vs_industry_gap"

        snap_where = ""

    else:
        effectiveness_table = "training_project.gold_effectiveness_snapshots"
        trainer_table = "training_project.gold_trainer_performance_snapshots"
        dropout_table = "training_project.gold_dropout_analysis_snapshots"
        training_type_table = "training_project.gold_training_type_analysis_snapshots"
        skill_table = "training_project.gold_skill_distribution_snapshots"
        risk_table = "training_project.gold_high_risk_training_snapshots"
        segment_table = "training_project.gold_user_segment_analysis_snapshots"
        productivity_table = "training_project.gold_productivity_impact_snapshots"
        gap_table = "training_project.gold_academic_vs_industry_gap_snapshots"

        snap_where = f"snapshot_time = '{selected_snap}' AND"

    st.markdown("<br>", unsafe_allow_html=True)

    filter_training_df = run_query(f"""
    SELECT DISTINCT training_name 
    FROM {effectiveness_table}
    {"WHERE snapshot_time = '" + selected_snap + "'" if selected_snap != "Latest (Live)" else ""}
    """)
    filter_trainer_df = run_query(f"""
    SELECT DISTINCT trainer_name 
    FROM {trainer_table}
    """)
   
    with st.container(border=True):

        st.markdown("### Filter Insights")

        c1, c2, c3 = st.columns(3)

        with c1:
            user_type_filter = st.selectbox(
                "👤 User Type",
                ["All", "INTERN", "FRESHER", "EMPLOYEE"],
                key="ut_filt"
            )

        with c2:
            training_filter = st.selectbox(
                "📚 Training",
                ["All"] + list(filter_training_df['training_name'].unique()),
                key="tp_filt"
            )

        with c3:
            trainer_filter = st.selectbox(
                "👨‍🏫 Trainer",
                ["All"] + list(filter_trainer_df['trainer_name'].unique()),
                key="tr_filt"
            )
    st.markdown("<br>", unsafe_allow_html=True)

    # =====================================================
    # 🎯 CUSTOM TAB NAVIGATION
    # =====================================================
    if "active_tab" not in st.session_state:
        st.session_state.active_tab = "📊 Overview"

    tabs = ["📊 Overview", "🎓 Training", "👨‍🏫 Trainer", "📈 Analytics", "🤖 AI"]

    cols = st.columns(len(tabs))

    for i, tab in enumerate(tabs):
        with cols[i]:
            is_active = st.session_state.active_tab == tab
            btn_type = "primary" if is_active else "secondary"

            if st.button(tab, key=f"tab_{i}", use_container_width=True, type=btn_type):
                if st.session_state.active_tab != tab:
                    st.session_state.active_tab = tab
                    st.rerun()

    # ========== TAB 1: OVERVIEW ==========
    if st.session_state.active_tab == "📊 Overview":
        st.markdown("<h3 style='color:#1E293B;'>Executive Summary</h3>", unsafe_allow_html=True)
        
        kpi_query = f"""
        SELECT 
            COUNT(DISTINCT training_name) AS total_trainings,
            ROUND(AVG(avg_improvement),2) AS avg_improvement,
            ROUND(AVG(avg_satisfaction),2) AS avg_satisfaction,
            ROUND(AVG(effectiveness_score),2) AS effectiveness_score
        FROM {effectiveness_table}
        WHERE 
            {snap_where}
            ('{training_filter}' = 'All' OR training_name = '{training_filter}')
            AND ('{user_type_filter}' = 'All' OR user_type = '{user_type_filter}')
        """
        
        kpi_df = run_query(kpi_query)
        total = int(kpi_df.iloc[0][0] or 0)
        improvement = float(kpi_df.iloc[0][1] or 0)
        satisfaction = float(kpi_df.iloc[0][2] or 0)
        effectiveness = float(kpi_df.iloc[0][3] or 0)
        
        if selected_snap != "Latest (Live)":
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #fef3c7, #fde68a);
                border: 2px solid #f59e0b;
                border-left: 6px solid #d97706;
                border-radius: 12px;
                padding: 10px 18px;
                margin-bottom: 16px;
                display: flex;
                align-items: center;
                gap: 10px;
                font-weight: 700;
                color: #78350f;
                font-size: clamp(0.8rem, 2vw, 0.95rem);
                flex-wrap: wrap;
            ">
                🕒 <span>Showing Historical Snapshot: <b>{selected_snap_display}</b> — values below reflect data at that point in time</span>
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div style="
                background: linear-gradient(135deg, #d1fae5, #a7f3d0);
                border: 2px solid #10b981;
                border-left: 6px solid #059669;
                border-radius: 12px;
                padding: 10px 18px;
                margin-bottom: 16px;
                display: flex;
                align-items: center;
                gap: 10px;
                font-weight: 700;
                color: #065f46;
                font-size: clamp(0.8rem, 2vw, 0.95rem);
                flex-wrap: wrap;
            ">
                🟢 <span>Showing <b>Live Data</b> — values reflect the most recent pipeline run</span>
            </div>
            """, unsafe_allow_html=True)

        col1, col2, col3, col4 = st.columns(4)
        with col1: st.metric("🎯 Total Trainings", f"{total}", delta=None)
        with col2: st.metric("📈 Avg Improvement", f"{improvement}%", delta=f"+{round(improvement*0.05, 1)}%")
        with col3: st.metric("😊 Satisfaction", f"{satisfaction}%", delta="↑ Positive")
        with col4: st.metric("🏆 Effectiveness", f"{effectiveness}%", delta=None)
        
        st.markdown("---")
        
        st.markdown("<h3 style='color:#1E293B;'>🏆 Training Performance Ranking</h3>", unsafe_allow_html=True)

        ranking_query = f"""
            SELECT training_name, effectiveness_score
            FROM {effectiveness_table}
            WHERE
                {snap_where}
                ('{training_filter}' = 'All' OR training_name = '{training_filter}')
                AND ('{user_type_filter}' = 'All' OR user_type = '{user_type_filter}')
            ORDER BY effectiveness_score DESC
        """

        df = run_query(ranking_query)

        if not df.empty:
            df_top = df.sort_values("effectiveness_score", ascending=False).head(15).reset_index(drop=True)

            def get_bar_color(rank):
                if rank == 1:
                    return "#f59e0b"
                elif rank == 2:
                    return "#c0c0c0"
                elif rank == 3:
                    return "#cd7f32"
                elif rank <= 5:
                    return "#6366f1"
                elif rank <= 10:
                    return "#0ea5e9"
                else:
                    return "#10b981"

            bar_colors = [get_bar_color(i + 1) for i in range(len(df_top))]

            df_plot = df_top.iloc[::-1].reset_index(drop=True)
            bar_colors_plot = bar_colors[::-1]

            medal_map = {0: "🥇", 1: "🥈", 2: "🥉"}
            rank_prefixes = []
            for top_idx in range(len(df_top)):
                if top_idx in medal_map:
                    prefix = medal_map[top_idx]
                else:
                    prefix = f"#{top_idx + 1}"
                rank_prefixes.append(prefix)

            rank_prefixes_plot = rank_prefixes[::-1]

            y_labels = [
                f"{rank_prefixes_plot[i]}  {df_plot.loc[i, 'training_name']}"
                for i in range(len(df_plot))
            ]

            fig = go.Figure()

            fig.add_trace(go.Bar(
                x=df_plot["effectiveness_score"],
                y=y_labels,
                orientation="h",
                marker=dict(
                    color=bar_colors_plot,
                    line=dict(color="rgba(255,255,255,0.4)", width=1),
                    opacity=0.93
                ),
                text=[f"{v:.1f}%" for v in df_plot["effectiveness_score"]],
                textposition="inside",
                insidetextanchor="end",
                textfont=dict(size=12, color="white", family="Arial Black"),
                hovertemplate="<b>%{y}</b><br>Effectiveness: %{x:.1f}%<extra></extra>",
                showlegend=False
            ))

            legend_items = [
                ("🥇 Rank 1", "#f59e0b"),
                ("🥈 Rank 2", "#c0c0c0"),
                ("🥉 Rank 3", "#cd7f32"),
                ("Top 5",    "#6366f1"),
                ("Top 10",   "#0ea5e9"),
                ("Others",   "#10b981"),
            ]
            for label, color in legend_items:
                fig.add_trace(go.Bar(
                    x=[None], y=[None],
                    orientation="h",
                    name=label,
                    marker=dict(color=color, opacity=0.93),
                    showlegend=True
                ))

            fig.update_layout(
                plot_bgcolor="rgba(0,0,0,0)",
                paper_bgcolor="white",
                font=dict(family="Inter,-apple-system,sans-serif", size=12, color="#0f172a"),
                hoverlabel=dict(bgcolor="#1e293b", font_size=13, font_color="white"),
                xaxis=dict(
                    showgrid=True,
                    gridcolor="rgba(0,0,0,0.06)",
                    range=[0, df_plot["effectiveness_score"].max() * 1.18],
                    title=dict(
                        text="<b>Effectiveness Score (%)</b>",
                        font=dict(size=13, color="#1e293b")
                    ),
                    tickfont=dict(size=11, color="#475569")
                ),
                yaxis=dict(
                    showgrid=False,
                    tickfont=dict(size=10, color="#1e293b", family="Arial Black"),
                    title=dict(text=""),
                    automargin=True,
                    ticklabelposition="outside left"
                ),
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=1.02,
                    xanchor="right",
                    x=1,
                    font=dict(size=11, color="#1e293b"),
                    bgcolor="rgba(255,255,255,0.95)",
                    bordercolor="#e2e8f0",
                    borderwidth=1,
                    traceorder="normal"
                ),
                 bargap=0.38,
                margin=dict(t=55, b=40, l=260, r=60),
                height=700
            )

            st.plotly_chart(fig, use_container_width=True)
        with st.expander("🔍 Explain this chart"):
            explanation_ranking = "Training Performance Ranking shows that top programs have high effectiveness due to better engagement. Mid programs need optimization. Bottom programs require immediate improvement."

            audio_file = speak(explanation_ranking)
            with open(audio_file, "rb") as f:
                b64_audio = base64.b64encode(f.read()).decode()

            components.html(f"""
            <style>
                .insight-box {{
                    background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%);
                    border-radius: 12px;
                    border-left: 5px solid #2563eb;
                    padding: 20px 20px 16px 20px;
                    font-family: Inter, -apple-system, sans-serif;
                    position: relative;
                }}
                .insight-header {{
                    display: flex;
                    justify-content: space-between;
                    align-items: flex-start;
                    margin-bottom: 14px;
                    flex-wrap: wrap;
                    gap: 8px;
                }}
                .insight-title {{
                    color: #1e40af;
                    font-size: 1.02rem;
                    font-weight: 700;
                    margin: 0;
                }}
                .play-btn {{
                    background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%);
                    color: white;
                    border: none;
                    border-radius: 8px;
                    padding: 6px 14px;
                    font-size: 0.82rem;
                    font-weight: 700;
                    cursor: pointer;
                    box-shadow: 0 2px 8px rgba(59,130,246,0.35);
                    white-space: nowrap;
                    flex-shrink: 0;
                    margin-left: 16px;
                    margin-top: 2px;
                    transition: all 0.2s ease;
                }}
                .play-btn:hover {{
                    background: linear-gradient(135deg, #2563eb 0%, #5b21b6 100%);
                    box-shadow: 0 4px 12px rgba(59,130,246,0.45);
                    transform: translateY(-1px);
                }}
                .insight-text {{
                    color: #1e293b;
                    font-size: 0.93rem;
                    line-height: 1.65;
                    margin: 0;
                }}
            </style>

            <div class="insight-box">
                <div class="insight-header">
                    <span class="insight-title">📊 Training Performance Ranking — Insights</span>
                    <button class="play-btn" onclick="toggleAudio()" id="playBtn">🔊 Play</button>
                </div>
                <div class="insight-text">
                    • <b>Top-ranked trainings</b> have high effectiveness scores due to better content design.<br/>
                    • <b>Mid-range trainings</b> show potential but require curriculum refinement.<br/>
                    • <b>Bottom 3 programs</b> need immediate attention and trainer review.<br/>
                    • <b>Suggestion:</b> Replicate strategies from top performers.
                </div>
            </div>

            <audio id="insightAudio" src="data:audio/mp3;base64,{b64_audio}"></audio>

            <script>
                var isPlaying = false;
                var audio = document.getElementById("insightAudio");
                var btn = document.getElementById("playBtn");

                audio.onended = function() {{
                    isPlaying = false;
                    btn.innerHTML = "🔊 Play";
                }};

                function toggleAudio() {{
                    if (!isPlaying) {{
                        audio.play();
                        isPlaying = true;
                        btn.innerHTML = "⏹ Stop";
                    }} else {{
                        audio.pause();
                        audio.currentTime = 0;
                        isPlaying = false;
                        btn.innerHTML = "🔊 Play";
                    }}
                }}
            </script>
            """, height=210)
            st.markdown('<hr>', unsafe_allow_html=True)

        st.markdown("<h3 style='color:#1E293B;'>✅ Completion Overview</h3>", unsafe_allow_html=True)
        drop_df = run_query(f"""
            SELECT completion_status, SUM(user_count) as total_users
            FROM {dropout_table}
            {"WHERE snapshot_time = '" + selected_snap + "'" if selected_snap != "Latest (Live)" else ""}
            GROUP BY completion_status
        """)

        if not drop_df.empty:
            professional_colors = ["#69df25", "#9606d9", "#f79d16"] 

            fig_drop = px.pie(
                drop_df, 
                values="total_users", 
                names="completion_status", 
                hole=0.4,
                color_discrete_sequence=professional_colors
            )

            fig_drop.update_layout(
                height=400,
                margin=dict(t=10, b=10, l=10, r=10),
                legend=dict(
                    orientation="h", 
                    yanchor="bottom", 
                    y=-0.1, 
                    xanchor="center", 
                    x=0.5,
                    font=dict(size=12, color="#1e293b", weight=600)
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )
    
            fig_drop.update_traces(
                textinfo='percent+label',
                textfont=dict(size=13, color="white", family="Inter, sans-serif"),
                marker=dict(line=dict(color='#ffffff', width=2))
            )

            st.plotly_chart(fig_drop, use_container_width=True)

        with st.expander("🔍 Explain this chart"):
            explanation_completion = "Completion Overview shows how many users completed, dropped, or are in progress. High completion indicates effective training. High dropout signals issues in content or engagement."

            audio_file = speak(explanation_completion)
            with open(audio_file, "rb") as f:
                b64_audio = base64.b64encode(f.read()).decode()

            components.html(f"""
            <style>
                .insight-box {{ background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); border-radius: 12px; border-left: 5px solid #2563eb; padding: 20px 20px 16px 20px; font-family: Inter, -apple-system, sans-serif; position: relative; }}
                .insight-header {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; flex-wrap: wrap; gap: 8px; }}
                .insight-title {{ color: #1e40af; font-size: 1.02rem; font-weight: 700; margin: 0; }}
                .play-btn {{ background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%); color: white; border: none; border-radius: 8px; padding: 6px 14px; font-size: 0.82rem; font-weight: 700; cursor: pointer; box-shadow: 0 2px 8px rgba(59,130,246,0.35); white-space: nowrap; flex-shrink: 0; margin-left: 16px; margin-top: 2px; transition: all 0.2s ease; }}
                .play-btn:hover {{ background: linear-gradient(135deg, #2563eb 0%, #5b21b6 100%); box-shadow: 0 4px 12px rgba(59,130,246,0.45); transform: translateY(-1px); }}
                .insight-text {{ color: #1e293b; font-size: 0.93rem; line-height: 1.65; margin: 0; }}
            </style>
            <div class="insight-box">
                <div class="insight-header">
                    <span class="insight-title">⚠️ Completion Overview — Insights</span>
                    <button class="play-btn" onclick="toggleAudio_completion()" id="playBtn_completion">🔊 Play</button>
                </div>
                <div class="insight-text">
                    • <b>High completion rate</b> indicates effective and engaging training programs.<br/>
                    • <b>Dropouts</b> suggest issues in difficulty, delivery, or engagement.<br/>
                    • <b>In-progress users</b> reflect active participation and pipeline flow.<br/>
                    • <b>Suggestion:</b> Improve engagement strategies to reduce dropouts.
                </div>
            </div>
            <audio id="insightAudio_completion" src="data:audio/mp3;base64,{b64_audio}"></audio>
            <script>
                var isPlaying_completion = false;
                var audio_completion = document.getElementById("insightAudio_completion");
                var btn_completion = document.getElementById("playBtn_completion");
                audio_completion.onended = function() {{ isPlaying_completion = false; btn_completion.innerHTML = "🔊 Play"; }};
                function toggleAudio_completion() {{
                    if (!isPlaying_completion) {{ audio_completion.play(); isPlaying_completion = true; btn_completion.innerHTML = "⏹ Stop"; }}
                    else {{ audio_completion.pause(); audio_completion.currentTime = 0; isPlaying_completion = false; btn_completion.innerHTML = "🔊 Play"; }}
                }}
            </script>
            """, height=210)
        st.markdown('<hr>', unsafe_allow_html=True)


        # ==============================
        # DRILL DOWN HEADER
        # ==============================
        col_header_1, col_header_2 = st.columns([3, 1])

        with col_header_1:
            st.markdown("""
                <div style="display: flex; align-items: center; gap: 12px; padding: 15px 0; flex-wrap: wrap;">
                    <div>
                        <div style="color:#1E293B; font-weight:700; font-size:clamp(1rem,2.5vw,1.25rem);">
                        📊 Drill Down Insights
                        </div>
                        <div style="color:#64748b; font-size:0.85rem;">In-depth performance metrics per program</div>
                    </div>
                </div>
            """, unsafe_allow_html=True)

        with col_header_2:
            st.markdown("<div style='height: 20px;'></div>", unsafe_allow_html=True)

            program_list = df["training_name"].unique().tolist() if 'df' in locals() and not df.empty else []

            selected_training = st.selectbox(
                "Select Program",
                program_list,
                label_visibility="collapsed",
                key="drill_select_top"
            )

        # ==============================
        # DRILL DOWN TABLE
        # ==============================
        if selected_training:
            try:
                query = f"""
                    SELECT 
                        training_id_std, 
                        training_name, 
                        user_type, 
                        CAST(total_participants AS INT) as total_participants,
                        CAST(avg_satisfaction AS FLOAT) as avg_satisfaction,
                        CAST(completion_rate AS FLOAT) as completion_rate
                    FROM {effectiveness_table}
                    WHERE
                        {snap_where}
                        training_name = '{selected_training}'
                        AND ('{user_type_filter}' = 'All' OR user_type = '{user_type_filter}')
                """

                drill_df = run_query(query)

                def format_val(val, fmt="str"):
                    if pd.isna(val) or val is None:
                        return 0 if fmt == "num" else "N/A"
                    return val

                def get_status_badge(val):
                    val = format_val(val, "num")

                    if val >= 0.7:
                        color, label = "#10b981", "HIGH"
                    elif val >= 0.4:
                        color, label = "#f59e0b", "AVERAGE"
                    else:
                        color, label = "#ef4444", "LOW"

                    return f"""
                        <span style="
                            padding: 4px 8px;
                            border-radius: 50px;
                            font-size: 0.65rem;
                            font-weight: 700;
                            background-color: {color}15;
                            color: {color};
                            border: 1px solid {color}30;
                            display: inline-block;
                            text-align: center;
                            text-transform: uppercase;
                            letter-spacing: 0.3px;
                            white-space: nowrap;
                        ">
                            {label}
                        </span>
                    """

                rows = []

                if drill_df is not None and not drill_df.empty:
                    for _, row in drill_df.iterrows():

                        t_id = format_val(row['training_id_std'])
                        t_name = format_val(row['training_name'])
                        u_type = format_val(row['user_type'])
                        parts = int(format_val(row['total_participants'], "num"))
                        score = float(format_val(row['avg_satisfaction'], "num"))
                        comp_rate = float(format_val(row['completion_rate'], "num"))

                        rows.append(f"""
                            <tr>
                                <td>{t_id}</td>
                                <td>{t_name}</td>
                                <td>{u_type}</td>
                                <td>{parts}</td>
                                <td>{score:.2f} ⭐</td>
                                <td>{get_status_badge(comp_rate)}</td>
                            </tr>
                        """)

                table_rows_html = "".join(rows)

                if rows:
                    html_code = f"""
                    <style>
                        .modern-table {{
                            width: 100%;
                            border-collapse: collapse;
                            font-family: sans-serif;
                            border: 1px solid #cbd5e1;
                            min-width: 480px;
                        }}
                        .drill-wrapper {{
                            overflow-x: auto;
                            -webkit-overflow-scrolling: touch;
                            width: 100%;
                        }}
                        .modern-table th {{
                            background: #2563eb;
                            color: white;
                            padding: 12px;
                            font-size: 14px;
                            text-align: center;
                            border: 1px solid #cbd5e1;
                            white-space: nowrap;
                        }}
                        .modern-table td {{
                            padding: 12px;
                            font-size: 13px;
                            border-bottom: 1px solid #e2e8f0;
                            border: 1px solid #e2e8f0;
                            text-align: center;
                        }}
                    </style>

                    <div class="drill-wrapper">
                        <table class="modern-table">
                            <thead>
                                <tr>
                                    <th>ID</th>
                                    <th>Program</th>
                                    <th>User Type</th>
                                    <th>Participants</th>
                                    <th>Avg Score</th>
                                    <th>Status</th>
                                </tr>
                            </thead>
                            <tbody>
                                {table_rows_html}
                            </tbody>
                        </table>
                    </div>
                    """

                    components.html(html_code, height=800, scrolling=True)

                else:
                    st.info("💡 No records found")

            except Exception as e:
                st.error(f"Error: {str(e)}")
                st.markdown("<br>", unsafe_allow_html=True)

    # ========== TAB 2: TRAINING ANALYTICS ==========
    elif st.session_state.active_tab == "🎓 Training":
        st.markdown('<br>', unsafe_allow_html=True)
        st.subheader("⚙️ Training Type Performance")
        type_df = run_query(f"""
            SELECT training_type, avg_improvement, success_rate 
            FROM {training_type_table}
            {"WHERE snapshot_time = '" + selected_snap + "'" if selected_snap != "Latest (Live)" else ""}
        """)
        unique_colors = ["#ea580c","#f59e0b","#10b981","#0891b2","#3b82f6","#7c3aed","#db2777","#dc2626"]
        fig3 = go.Figure()
        for i, row in type_df.iterrows():
            fig3.add_trace(go.Bar(
                x=[row['avg_improvement']], y=[row['training_type']], orientation='h',
                name=row['training_type'],
                marker=dict(color=unique_colors[i%len(unique_colors)],line=dict(color='#1e293b',width=2),opacity=0.95),
                text=[f"{row['avg_improvement']:.1f}%"], textposition='outside',
                textfont=dict(size=13,color="#0f172a",family="Arial Black"), showlegend=False
            ))
        fig3.update_layout(
            plot_bgcolor="#fafafa", paper_bgcolor="white",
            font=dict(family="Inter,-apple-system,sans-serif",size=13,color="#0f172a",weight=600),
            hoverlabel=dict(bgcolor="#1e293b",font_size=13,font_color="white"),
            xaxis=dict(showgrid=True,gridcolor="rgba(0,0,0,0.06)",gridwidth=1,
                title=dict(text="<b>Average Improvement (%)</b>",font=dict(size=14,color="#1e293b")),
                tickfont=dict(size=11,color="#334155",weight=600)),
            yaxis=dict(showgrid=False,
                title=dict(text="<b>Training Type</b>",font=dict(size=14,color="#1e293b")),
                tickfont=dict(size=11,color="#334155",weight=600)),
            margin=dict(t=80,b=80,l=180,r=120), height=560
        )
        st.plotly_chart(fig3, use_container_width=True)
        
        with st.expander("🔍 Explain this chart"):
            explanation_type = "Training Type Performance Analysis. Technical trainings yield higher improvement scores due to measurable outcomes. Soft skills trainings show moderate improvement. Blended learning combining both types yields maximum impact."

            audio_file = speak(explanation_type)
            with open(audio_file, "rb") as f:
                b64_audio = base64.b64encode(f.read()).decode()

            components.html(f"""
            <style>
                .insight-box-type {{ background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); border-radius: 12px; border-left: 5px solid #2563eb; padding: 20px 20px 16px 20px; font-family: Inter, -apple-system, sans-serif; }}
                .insight-header-type {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; flex-wrap: wrap; gap: 8px; }}
                .insight-title-type {{ color: #1e40af; font-size: 1.02rem; font-weight: 700; margin: 0; }}
                .play-btn-type {{ background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%); color: white; border: none; border-radius: 8px; padding: 6px 14px; font-size: 0.82rem; font-weight: 700; cursor: pointer; box-shadow: 0 2px 8px rgba(59,130,246,0.35); white-space: nowrap; flex-shrink: 0; margin-left: 16px; margin-top: 2px; transition: all 0.2s ease; }}
                .play-btn-type:hover {{ background: linear-gradient(135deg, #2563eb 0%, #5b21b6 100%); box-shadow: 0 4px 12px rgba(59,130,246,0.45); transform: translateY(-1px); }}
                .insight-text-type {{ color: #1e293b; font-size: 0.93rem; line-height: 1.65; margin: 0; }}
            </style>
            <div class="insight-box-type">
                <div class="insight-header-type">
                    <span class="insight-title-type">📊 Training Type Performance Analysis — Insights</span>
                    <button class="play-btn-type" onclick="toggleAudio_type()" id="playBtn_type">🔊 Play</button>
                </div>
                <div class="insight-text-type">
                    • <b>Technical trainings</b> typically yield higher improvement scores due to measurable, skills-based outcomes.<br/>
                    • <b>Soft skills trainings</b> show moderate improvement — harder to quantify but critical for team dynamics.<br/>
                    • <b>Training types with lower bars</b> may need redesigned assessment criteria or different delivery formats.<br/>
                    • <b>Suggestion:</b> Invest in blended learning approaches combining technical and soft skills for maximum impact.
                </div>
            </div>
            <audio id="insightAudio_type" src="data:audio/mp3;base64,{b64_audio}"></audio>
            <script>
                var isPlaying_type = false;
                var audio_type = document.getElementById("insightAudio_type");
                var btn_type = document.getElementById("playBtn_type");
                audio_type.onended = function() {{ isPlaying_type = false; btn_type.innerHTML = "🔊 Play"; }};
                function toggleAudio_type() {{
                    if (!isPlaying_type) {{ audio_type.play(); isPlaying_type = true; btn_type.innerHTML = "⏹ Stop"; }}
                    else {{ audio_type.pause(); audio_type.currentTime = 0; isPlaying_type = false; btn_type.innerHTML = "🔊 Play"; }}
                }}
            </script>
            """, height=210)
        
        st.subheader("📊 Skill Improvement Distribution")
        skill_df = run_query(f"""
            SELECT improvement_category, user_count 
            FROM {skill_table}
            {"WHERE snapshot_time = '" + selected_snap + "'" if selected_snap != "Latest (Live)" else ""}
        """)

        if not skill_df.empty:
            labels = skill_df["improvement_category"].tolist()
            values = skill_df["user_count"].tolist()

            color_map = {"HIGH": "#17a812", "MEDIUM": "#faf60a", "LOW": "#f71a1a"}
            colors = [color_map.get(l, "#3b82f6") for l in labels]

            fig5 = go.Figure()

            fig5.add_trace(go.Pie(
                labels=labels,
                values=values,
                hole=0.55,
                marker=dict(
                    colors=colors,
                    line=dict(color='#ffffff', width=3)
                ),
                textinfo='label+percent+value',
                textposition='outside',
                textfont=dict(size=14, family="Inter, sans-serif", color="#1e293b"),
                hovertemplate="<b>%{label}</b><br>Users: %{value}<br>Share: %{percent}<extra></extra>",
                pull=[0.04, 0.04, 0.04],
                direction='clockwise',
                rotation=90,
            ))

            total = sum(values)
            fig5.add_annotation(
                text=f"<b>{total}</b><br><span style='font-size:11px'>Total Users</span>",
                x=0.5, y=0.5,
                font=dict(size=18, color="#0f172a", family="Inter, sans-serif"),
                showarrow=False,
                xref="paper", yref="paper"
            )

            fig5.update_layout(
                height=480,
                margin=dict(t=60, b=80, l=60, r=60),
                showlegend=True,
                legend=dict(
                    orientation="h",
                    yanchor="bottom",
                    y=-0.15,
                    xanchor="center",
                    x=0.5,
                    font=dict(size=13, color="#1e293b", family="Inter, sans-serif"),
                    bgcolor="rgba(255,255,255,0.9)",
                    bordercolor="#e2e8f0",
                    borderwidth=1
                ),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)",
            )

            st.plotly_chart(fig5, use_container_width=True)
        
        with st.expander("🔍 Explain this chart"):
            explanation_skill = "Skill Improvement Distribution. HIGH improvement participants show greatest growth and are highly engaged. MEDIUM improvement is the most common outcome and baseline training is working. LOW improvement participants need personalized learning paths."

            audio_file = speak(explanation_skill)
            with open(audio_file, "rb") as f:
                b64_audio = base64.b64encode(f.read()).decode()

            components.html(f"""
            <style>
                .insight-box-skill {{ background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); border-radius: 12px; border-left: 5px solid #2563eb; padding: 20px 20px 16px 20px; font-family: Inter, -apple-system, sans-serif; }}
                .insight-header-skill {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; flex-wrap: wrap; gap: 8px; }}
                .insight-title-skill {{ color: #1e40af; font-size: 1.02rem; font-weight: 700; margin: 0; }}
                .play-btn-skill {{ background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%); color: white; border: none; border-radius: 8px; padding: 6px 14px; font-size: 0.82rem; font-weight: 700; cursor: pointer; box-shadow: 0 2px 8px rgba(59,130,246,0.35); white-space: nowrap; flex-shrink: 0; margin-left: 16px; margin-top: 2px; transition: all 0.2s ease; }}
                .play-btn-skill:hover {{ background: linear-gradient(135deg, #2563eb 0%, #5b21b6 100%); box-shadow: 0 4px 12px rgba(59,130,246,0.45); transform: translateY(-1px); }}
                .insight-text-skill {{ color: #1e293b; font-size: 0.93rem; line-height: 1.65; margin: 0; }}
            </style>
            <div class="insight-box-skill">
                <div class="insight-header-skill">
                    <span class="insight-title-skill">📊 Skill Improvement Distribution — Insights</span>
                    <button class="play-btn-skill" onclick="toggleAudio_skill()" id="playBtn_skill">🔊 Play</button>
                </div>
                <div class="insight-text-skill">
                    • <b>HIGH improvement category</b> participants show the greatest skill growth — likely highly engaged or experienced learners.<br/>
                    • <b>MEDIUM improvement</b> is the most common outcome — baseline training is working but needs optimization.<br/>
                    • <b>LOW improvement</b> participants may need personalized learning paths or additional support.<br/>
                    • <b>Suggestion:</b> Design tiered training programs that cater to each improvement segment separately.
                </div>
            </div>
            <audio id="insightAudio_skill" src="data:audio/mp3;base64,{b64_audio}"></audio>
            <script>
                var isPlaying_skill = false;
                var audio_skill = document.getElementById("insightAudio_skill");
                var btn_skill = document.getElementById("playBtn_skill");
                audio_skill.onended = function() {{ isPlaying_skill = false; btn_skill.innerHTML = "🔊 Play"; }};
                function toggleAudio_skill() {{
                    if (!isPlaying_skill) {{ audio_skill.play(); isPlaying_skill = true; btn_skill.innerHTML = "⏹ Stop"; }}
                    else {{ audio_skill.pause(); audio_skill.currentTime = 0; isPlaying_skill = false; btn_skill.innerHTML = "🔊 Play"; }}
                }}
            </script>
            """, height=210)
    
    # ========== TAB 3: TRAINER PERFORMANCE ==========
    elif st.session_state.active_tab == "👨‍🏫 Trainer":

        st.markdown('<br>', unsafe_allow_html=True)
        
        st.subheader("Trainer Effectiveness Matrix")
        trainer_query = f"""
            SELECT trainer_name, avg_improvement, avg_satisfaction
            FROM {trainer_table}
            WHERE 
                {"snapshot_time = '" + selected_snap + "' AND" if selected_snap != "Latest (Live)" else ""}
                ('{trainer_filter}' = 'All' OR trainer_name = '{trainer_filter}')
            ORDER BY avg_improvement DESC
        """
        trainer_df = run_query(trainer_query)
        
        if not trainer_df.empty:
            fig2 = px.scatter(
                trainer_df, x="avg_satisfaction", y="avg_improvement", size="avg_improvement",
                color="trainer_name",
                color_discrete_sequence=["#2563eb","#7c3aed","#db2777","#dc2626","#ea580c","#059669","#0891b2","#4f46e5","#f59e0b","#10b981","#6366f1","#ec4899","#14b8a6","#f97316"],
                labels={"avg_satisfaction":"Average Satisfaction Score","avg_improvement":"Average Improvement Rate","trainer_name":"Trainer"},
                size_max=28,
                text="trainer_name"
            )
            fig2.update_traces(
                marker=dict(line=dict(width=2, color='white'), opacity=0.88),
                textposition="top center",
                textfont=dict(size=9, color="#334155", family="Inter"),
                mode="markers+text"
            )
            fig2.update_layout(
                plot_bgcolor="#fafafa",
                paper_bgcolor="white",
                font=dict(family="Inter,-apple-system,sans-serif", size=13, color="#0f172a", weight=600),
                hoverlabel=dict(bgcolor="#1e293b", font_size=13, font_color="white"),
                xaxis=dict(
                    showgrid=True, gridcolor="rgba(0,0,0,0.06)", gridwidth=1,
                    title=dict(text="<b>Satisfaction Score (%)</b>", font=dict(size=14, color="#1e293b")),
                    tickfont=dict(size=11, color="#334155", weight=600)
                ),
                yaxis=dict(
                    showgrid=True, gridcolor="rgba(0,0,0,0.06)", gridwidth=1,
                    title=dict(text="<b>Improvement Rate (%)</b>", font=dict(size=14, color="#1e293b")),
                    tickfont=dict(size=11, color="#334155", weight=600)
                ),
                legend=dict(
                    orientation="v",
                    yanchor="top",
                    y=0.99,
                    xanchor="left",
                    x=1.02,
                    bgcolor="rgba(255,255,255,0.95)",
                    bordercolor="#cbd5e1",
                    borderwidth=1.5,
                    font=dict(size=10, color="#1e293b", weight=600),
                    traceorder="normal",
                    itemsizing="constant",
                    itemwidth=30,
                    title=dict(text="<b>Trainer</b>", font=dict(size=11))
                ),
                margin=dict(t=60, b=80, l=80, r=200),
                height=580
            )
            st.plotly_chart(fig2, use_container_width=True)
            
            with st.expander("🔍 Explain this chart"):
                explanation_trainer = "Trainer Performance Matrix. Top-right quadrant trainers have high satisfaction and improvement — they are star performers. Bottom-left quadrant trainers need coaching. Bubble size shows learner growth magnitude."

                audio_file = speak(explanation_trainer)
                with open(audio_file, "rb") as f:
                    b64_audio = base64.b64encode(f.read()).decode()

                components.html(f"""
                <style>
                    .insight-box-trainer {{ background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); border-radius: 12px; border-left: 5px solid #2563eb; padding: 20px 20px 16px 20px; font-family: Inter, -apple-system, sans-serif; }}
                    .insight-header-trainer {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; flex-wrap: wrap; gap: 8px; }}
                    .insight-title-trainer {{ color: #1e40af; font-size: 1.02rem; font-weight: 700; margin: 0; }}
                    .play-btn-trainer {{ background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%); color: white; border: none; border-radius: 8px; padding: 6px 14px; font-size: 0.82rem; font-weight: 700; cursor: pointer; box-shadow: 0 2px 8px rgba(59,130,246,0.35); white-space: nowrap; flex-shrink: 0; margin-left: 16px; margin-top: 2px; transition: all 0.2s ease; }}
                    .play-btn-trainer:hover {{ background: linear-gradient(135deg, #2563eb 0%, #5b21b6 100%); box-shadow: 0 4px 12px rgba(59,130,246,0.45); transform: translateY(-1px); }}
                    .insight-text-trainer {{ color: #1e293b; font-size: 0.93rem; line-height: 1.65; margin: 0; }}
                </style>
                <div class="insight-box-trainer">
                    <div class="insight-header-trainer">
                        <span class="insight-title-trainer">📊 Trainer Performance Matrix — Insights</span>
                        <button class="play-btn-trainer" onclick="toggleAudio_trainer()" id="playBtn_trainer">🔊 Play</button>
                    </div>
                    <div class="insight-text-trainer">
                        • <b>Top-right quadrant</b> (high satisfaction + high improvement) represents star trainers — prioritize them for critical programs.<br/>
                        • <b>Bottom-left quadrant</b> (low on both) indicates trainers who need immediate coaching or reassignment.<br/>
                        • <b>Bubble size</b> reflects the improvement magnitude — larger bubbles mean greater learner growth.<br/>
                        • <b>Suggestion:</b> Pair low-performing trainers with mentors from the top-right quadrant for knowledge transfer.
                    </div>
                </div>
                <audio id="insightAudio_trainer" src="data:audio/mp3;base64,{b64_audio}"></audio>
                <script>
                    var isPlaying_trainer = false;
                    var audio_trainer = document.getElementById("insightAudio_trainer");
                    var btn_trainer = document.getElementById("playBtn_trainer");
                    audio_trainer.onended = function() {{ isPlaying_trainer = false; btn_trainer.innerHTML = "🔊 Play"; }};
                    function toggleAudio_trainer() {{
                        if (!isPlaying_trainer) {{ audio_trainer.play(); isPlaying_trainer = true; btn_trainer.innerHTML = "⏹ Stop"; }}
                        else {{ audio_trainer.pause(); audio_trainer.currentTime = 0; isPlaying_trainer = false; btn_trainer.innerHTML = "🔊 Play"; }}
                    }}
                </script>
                """, height=210)

            st.markdown("<br>", unsafe_allow_html=True)

            rank_df = trainer_df.sort_values('avg_improvement', ascending=False)

            rows = []

            if not rank_df.empty:
                for i, row in rank_df.iterrows():
                    trainer = row['trainer_name']
                    improvement = float(row['avg_improvement'])
                    satisfaction = float(row['avg_satisfaction'])

                    rows.append(f"""
                        <tr>
                            <td>{trainer}</td>
                            <td>{improvement:.2f}%</td>
                            <td>{satisfaction:.2f} ⭐</td>
                        </tr>
                    """)

            table_rows_html = "".join(rows)

            if rows:
                html_code = f"""
                <style>
                    .trainer-wrapper {{
                        overflow-x: auto;
                        -webkit-overflow-scrolling: touch;
                        width: 100%;
                    }}
                    .trainer-table {{
                        width: 100%;
                        min-width: 360px;
                        border-collapse: collapse;
                        font-family: sans-serif;
                        border: 1px solid #cbd5e1;
                    }}

                    .trainer-table th {{
                        background: #2563eb;
                        color: white;
                        padding: 12px;
                        font-size: 15px;
                        text-align: center;
                        border: 1px solid #cbd5e1;
                        white-space: nowrap;
                    }}

                    .trainer-table td {{
                        padding: 12px;
                        font-size: 14px;
                        border: 1px solid #e2e8f0;
                        text-align: center;
                    }}

                    .trainer-table tr:hover {{
                        background-color: #f1f5f9;
                    }}
                </style>

                <div class="trainer-wrapper">
                    <h3 style="color:#1E293B;">🏅 Trainer Ranking</h3>
                    <p style="color:#64748b;">Top performers based on improvement</p>

                    <table class="trainer-table">
                        <thead>
                            <tr>
                                <th>Trainer</th>
                                <th>Avg Improvement</th>
                                <th>Satisfaction</th>
                            </tr>
                        </thead>
                        <tbody>
                            {table_rows_html}
                        </tbody>
                    </table>
                </div>
                """

                components.html(html_code, height=500, scrolling=True)

            else:
                st.info("💡 No trainer data available")

    # ========== TAB 4: ADVANCED ANALYTICS ==========
    elif st.session_state.active_tab == "📈 Analytics":

        st.markdown('<br>', unsafe_allow_html=True)
        
        st.subheader("🔥 High Risk Training Programs")
        risk_df = run_query(f"""
            SELECT training_name, risk_level, risk_score 
            FROM {risk_table}
            {"WHERE snapshot_time = '" + selected_snap + "'" if selected_snap != "Latest (Live)" else ""}
            ORDER BY risk_score DESC
        """)

        if not risk_df.empty:
            risk_df["risk_score_abs"] = risk_df["risk_score"].abs()
            risk_df = risk_df[risk_df["training_name"].notna() & (risk_df["training_name"].str.strip() != "")]
            risk_df = risk_df.sort_values("risk_score_abs", ascending=False).head(10).reset_index(drop=True)

            def get_risk_color(level):
                if str(level).upper() == "HIGH":
                    return "#ef4444"
                elif str(level).upper() == "MEDIUM":
                    return "#f59e0b"
                else:
                    return "#10b981"

            risk_df["color"] = risk_df["risk_level"].apply(get_risk_color)

            fig6 = go.Figure()

            fig6.add_shape(
                type="line", x0=-0.5, x1=len(risk_df) - 0.5,
                y0=0, y1=0, line=dict(color="#e2e8f0", width=2)
            )

            for i, row in risk_df.iterrows():
                fig6.add_shape(
                    type="line",
                    x0=i, x1=i,
                    y0=0, y1=row["risk_score_abs"],
                    line=dict(color=row["color"], width=3, dash="dot")
                )

            fig6.add_trace(go.Scatter(
                x=list(range(len(risk_df))),
                y=risk_df["risk_score_abs"],
                mode="markers+text",
                marker=dict(
                    size=risk_df["risk_score_abs"].apply(lambda v: max(30, min(v * 3.2, 58))),
                    color=risk_df["color"],
                    line=dict(color="white", width=3),
                    opacity=0.93
                ),
                text=risk_df["risk_score_abs"].round(1).astype(str),
                textposition="middle center",
                textfont=dict(size=10, color="white", family="Arial Black"),
                customdata=risk_df[["risk_level", "training_name"]].values,
                hovertemplate="<b>%{customdata[1]}</b><br>Risk Score: %{y:.1f}<br>Level: %{customdata[0]}<extra></extra>",
                showlegend=False
            ))

            for level, color in [("HIGH", "#ef4444"), ("MEDIUM", "#f59e0b"), ("LOW", "#10b981")]:
                fig6.add_trace(go.Scatter(
                    x=[None], y=[None], mode="markers",
                    marker=dict(size=12, color=color),
                    name=level, showlegend=True
                ))

            def wrap_label(name, max_len=14):
                words = str(name).split()
                lines, current = [], ""
                for w in words:
                    if len(current) + len(w) + 1 <= max_len:
                        current = (current + " " + w).strip()
                    else:
                        if current:
                            lines.append(current)
                        current = w
                if current:
                    lines.append(current)
                return "<br>".join(lines)

            wrapped_labels = [wrap_label(n) for n in risk_df["training_name"].tolist()]

            fig6.update_layout(
                plot_bgcolor="#fafafa",
                paper_bgcolor="white",
                font=dict(family="Inter,-apple-system,sans-serif", size=12, color="#0f172a"),
                hoverlabel=dict(bgcolor="#1e293b", font_size=13, font_color="white"),
                xaxis=dict(
                    tickmode="array",
                    tickvals=list(range(len(risk_df))),
                    ticktext=wrapped_labels,
                    tickangle=0,
                    tickfont=dict(size=10, color="#334155", weight=600),
                    showgrid=False,
                    title=dict(text="<b>Training Program</b>", font=dict(size=13, color="#1e293b"))
                ),
                yaxis=dict(
                    showgrid=True,
                    gridcolor="rgba(0,0,0,0.06)",
                    title=dict(text="<b>Risk Score</b>", font=dict(size=13, color="#1e293b")),
                    tickfont=dict(size=11, color="#334155"),
                    zeroline=False,
                    range=[0, risk_df["risk_score_abs"].max() * 1.35]
                ),
                legend=dict(
                    orientation="h", yanchor="bottom", y=1.02,
                    xanchor="right", x=1,
                    font=dict(size=12, color="#1e293b", weight=700),
                    bgcolor="rgba(255,255,255,0.95)",
                    bordercolor="#e2e8f0", borderwidth=1,
                    title=dict(text="Risk Level", font=dict(size=12))
                ),
                margin=dict(t=80, b=120, l=60, r=60),
                height=480
            )

            st.plotly_chart(fig6, use_container_width=True)
        
        with st.expander("🔍 Explain this chart"):
            explanation_risk = "High Risk Training Programs. Programs with high risk scores have concerning dropout, low completion, and poor satisfaction. Top risk programs require immediate review of content difficulty, trainer performance, and logistics. Assign dedicated program managers to high-risk trainings."

            audio_file = speak(explanation_risk)
            with open(audio_file, "rb") as f:
                b64_audio = base64.b64encode(f.read()).decode()

            components.html(f"""
            <style>
                .insight-box-risk {{ background: linear-gradient(135deg, #fff7f7 0%, #fee2e2 100%); border-radius: 12px; border-left: 5px solid #ef4444; padding: 20px 20px 16px 20px; font-family: Inter, -apple-system, sans-serif; }}
                .insight-header-risk {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; flex-wrap: wrap; gap: 8px; }}
                .insight-title-risk {{ color: #991b1b; font-size: 1.02rem; font-weight: 700; margin: 0; }}
                .play-btn-risk {{ background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%); color: white; border: none; border-radius: 8px; padding: 6px 14px; font-size: 0.82rem; font-weight: 700; cursor: pointer; box-shadow: 0 2px 8px rgba(59,130,246,0.35); white-space: nowrap; flex-shrink: 0; margin-left: 16px; margin-top: 2px; transition: all 0.2s ease; }}
                .play-btn-risk:hover {{ background: linear-gradient(135deg, #2563eb 0%, #5b21b6 100%); box-shadow: 0 4px 12px rgba(59,130,246,0.45); transform: translateY(-1px); }}
                .insight-text-risk {{ color: #1e293b; font-size: 0.93rem; line-height: 1.65; margin: 0; }}
            </style>
            <div class="insight-box-risk">
                <div class="insight-header-risk">
                    <span class="insight-title-risk">📊 High Risk Training Programs — Insights</span>
                    <button class="play-btn-risk" onclick="toggleAudio_risk()" id="playBtn_risk">🔊 Play</button>
                </div>
                <div class="insight-text-risk" style="text-align: left;">
                    • <b>High risk score</b> programs have concerning dropout, low completion, and poor satisfaction indicators.<br/>
                    • <b>Top risk programs</b> require immediate review — content difficulty, trainer performance, and logistics should be audited.<br/>
                    • <b>Programs with moderate risk</b> need monitoring and incremental improvements before escalation.<br/>
                    • <b>Suggestion:</b> Assign dedicated program managers to high-risk trainings and schedule quarterly reviews.
                </div>
            </div>
            <audio id="insightAudio_risk" src="data:audio/mp3;base64,{b64_audio}"></audio>
            <script>
                var isPlaying_risk = false;
                var audio_risk = document.getElementById("insightAudio_risk");
                var btn_risk = document.getElementById("playBtn_risk");
                audio_risk.onended = function() {{ isPlaying_risk = false; btn_risk.innerHTML = "🔊 Play"; }};
                function toggleAudio_risk() {{
                    if (!isPlaying_risk) {{ audio_risk.play(); isPlaying_risk = true; btn_risk.innerHTML = "⏹ Stop"; }}
                    else {{ audio_risk.pause(); audio_risk.currentTime = 0; isPlaying_risk = false; btn_risk.innerHTML = "🔊 Play"; }}
                }}
            </script>
            """, height=210)
        
        st.subheader("🎓 Learning Gap Analysis: Before vs After")
        gap_df = run_query(f"""
            SELECT education_level, avg_pre_score, avg_post_score 
            FROM {gap_table}
            {"WHERE snapshot_time = '" + selected_snap + "'" if selected_snap != "Latest (Live)" else ""}
        """)
        fig8 = go.Figure()
        fig8.add_trace(go.Bar(x=gap_df["education_level"],y=gap_df["avg_pre_score"],name="Before Training",
            marker=dict(color='#7c3aed',line=dict(color='#1e293b',width=2),opacity=0.95),
            text=gap_df["avg_pre_score"],texttemplate='<b>%{text:.1f}</b>',textposition='outside',
            textfont=dict(size=13,color="#5b21b6",family="Arial Black")))
        fig8.add_trace(go.Bar(x=gap_df["education_level"],y=gap_df["avg_post_score"],name="After Training",
            marker=dict(color='#059669',line=dict(color='#1e293b',width=2),opacity=0.95),
            text=gap_df["avg_post_score"],texttemplate='<b>%{text:.1f}</b>',textposition='outside',
            textfont=dict(size=13,color="#065f46",family="Arial Black")))
        fig8.update_layout(
            barmode="group",plot_bgcolor="#fafafa",paper_bgcolor="white",
            font=dict(family="Inter,-apple-system,sans-serif",size=13,color="#0f172a",weight=600),
            hoverlabel=dict(bgcolor="#1e293b",font_size=13,font_color="white"),
            xaxis=dict(showgrid=False,
                title=dict(text="<b>Education Level</b>",font=dict(size=14,color="#1e293b")),
                tickangle=-40,tickfont=dict(size=11,color="#334155",weight=600)),
            yaxis=dict(showgrid=True,gridcolor="rgba(0,0,0,0.06)",gridwidth=1,
                title=dict(text="<b>Average Score</b>",font=dict(size=14,color="#1e293b")),
                tickfont=dict(size=11,color="#334155",weight=600)),
            legend=dict(orientation="h",yanchor="bottom",y=1.02,xanchor="right",x=1,
                bgcolor="rgba(255,255,255,0.98)",bordercolor="#cbd5e1",borderwidth=2,
                font=dict(size=12,color="#1e293b",weight=600)),
            margin=dict(t=140,b=140,l=80,r=80), height=640
        )
        st.plotly_chart(fig8, use_container_width=True)
        
        with st.expander("🔍 Explain this chart"):
            explanation_gap = "Learning Gap Analysis before and after training. All education levels show significant post-training score improvement validating training effectiveness. BCA and BE graduates show the largest score jump. Pre-training scores are consistently in the 50 to 55 range indicating uniform baseline across education levels."

            audio_file = speak(explanation_gap)
            with open(audio_file, "rb") as f:
                b64_audio = base64.b64encode(f.read()).decode()

            components.html(f"""
            <style>
                .insight-box-gap {{ background: linear-gradient(135deg, #f0fdf4 0%, #dcfce7 100%); border-radius: 12px; border-left: 5px solid #059669; padding: 20px 20px 16px 20px; font-family: Inter, -apple-system, sans-serif; }}
                .insight-header-gap {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; flex-wrap: wrap; gap: 8px; }}
                .insight-title-gap {{ color: #065f46; font-size: 1.02rem; font-weight: 700; margin: 0; }}
                .play-btn-gap {{ background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%); color: white; border: none; border-radius: 8px; padding: 6px 14px; font-size: 0.82rem; font-weight: 700; cursor: pointer; box-shadow: 0 2px 8px rgba(59,130,246,0.35); white-space: nowrap; flex-shrink: 0; margin-left: 16px; margin-top: 2px; transition: all 0.2s ease; }}
                .play-btn-gap:hover {{ background: linear-gradient(135deg, #2563eb 0%, #5b21b6 100%); box-shadow: 0 4px 12px rgba(59,130,246,0.45); transform: translateY(-1px); }}
                .insight-text-gap {{ color: #1e293b; font-size: 0.93rem; line-height: 1.65; margin: 0; }}
            </style>
            <div class="insight-box-gap">
                <div class="insight-header-gap">
                    <span class="insight-title-gap">📊 Learning Gap Analysis: Before vs After — Insights</span>
                    <button class="play-btn-gap" onclick="toggleAudio_gap()" id="playBtn_gap">🔊 Play</button>
                </div>
                <div class="insight-text-gap">
                    • <b>All education levels</b> show significant post-training score improvement — validating training effectiveness.<br/>
                    • <b>BCA and BE</b> graduates show the largest score jump, suggesting strong aptitude and content alignment.<br/>
                    • <b>Pre-training scores</b> are consistently in the 50-55 range, indicating a uniform baseline across education levels.<br/>
                    • <b>Suggestion:</b> Leverage post-training success metrics to design advanced continuation programs for high scorers.
                </div>
            </div>
            <audio id="insightAudio_gap" src="data:audio/mp3;base64,{b64_audio}"></audio>
            <script>
                var isPlaying_gap = false;
                var audio_gap = document.getElementById("insightAudio_gap");
                var btn_gap = document.getElementById("playBtn_gap");
                audio_gap.onended = function() {{ isPlaying_gap = false; btn_gap.innerHTML = "🔊 Play"; }};
                function toggleAudio_gap() {{
                    if (!isPlaying_gap) {{ audio_gap.play(); isPlaying_gap = true; btn_gap.innerHTML = "⏹ Stop"; }}
                    else {{ audio_gap.pause(); audio_gap.currentTime = 0; isPlaying_gap = false; btn_gap.innerHTML = "🔊 Play"; }}
                }}
            </script>
            """, height=210)
        
        st.subheader("👥 User Segment Analysis")
        seg_df = run_query(f"""
            SELECT user_type, avg_improvement, avg_productivity_gain 
            FROM {segment_table}
            {"WHERE snapshot_time = '" + selected_snap + "'" if selected_snap != "Latest (Live)" else ""}
        """)
        fig7 = go.Figure()
        unique_segment_colors = ["#06b6d4","#a855f7","#f43f5e","#84cc16","#f97316","#6366f1"]
        for i, row in seg_df.iterrows():
            fig7.add_trace(go.Barpolar(
                r=[row['avg_improvement']], theta=[row['user_type']], name=row['user_type'],
                marker=dict(color=unique_segment_colors[i%len(unique_segment_colors)],
                    line=dict(color='white',width=3),opacity=0.9),
                hovertemplate=f"<b>{row['user_type']}</b><br>Improvement: {row['avg_improvement']:.1f}%<br>Productivity Gain: {row['avg_productivity_gain']:.1f}%<extra></extra>"
            ))
            fig7.add_annotation(x=0.5,y=1-(i*0.1),xref="paper",yref="paper",
                text=f"{row['user_type']}: {row['avg_improvement']:.1f}%",showarrow=False,
                font=dict(size=12,color="#0f172a",weight="bold"),
                bgcolor="rgba(255,255,255,0.8)",bordercolor="#cbd5e1",borderwidth=1,borderpad=4,opacity=0)
        fig7.update_layout(
            polar=dict(
                radialaxis=dict(visible=True,showgrid=True,gridcolor="rgba(0,0,0,0.08)",
                    range=[0,max(seg_df['avg_improvement'])*1.2],
                    tickfont=dict(size=11,color="#334155",weight=600),
                    title=dict(text="Improvement (%)",font=dict(size=12,color="#1e293b"))),
                angularaxis=dict(tickfont=dict(size=13,color="#0f172a",weight=700),rotation=90,direction="clockwise"),
                bgcolor="#fafafa"),
            paper_bgcolor="white",
            font=dict(family="Inter,-apple-system,sans-serif",size=13,color="#0f172a",weight=600),
            showlegend=False, margin=dict(t=60, b=60, l=60, r=60), 
            height=450
        )
        st.plotly_chart(fig7, use_container_width=True)
        
        with st.expander("🔍 Explain this chart"):
            explanation_seg = "User Segment Analysis. EMPLOYEE segment shows highest improvement due to prior work experience. INTERN segment has lower baseline but improves rapidly with guidance. FRESHER segment benefits most from foundational onboarding programs. Role-based learning paths yield 30 to 40 percent better outcomes."

            audio_file = speak(explanation_seg)
            with open(audio_file, "rb") as f:
                b64_audio = base64.b64encode(f.read()).decode()

            components.html(f"""
            <style>
                .insight-box-seg {{ background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%); border-radius: 12px; border-left: 5px solid #2563eb; padding: 20px 20px 16px 20px; font-family: Inter, -apple-system, sans-serif; }}
                .insight-header-seg {{ display: flex; justify-content: space-between; align-items: flex-start; margin-bottom: 14px; flex-wrap: wrap; gap: 8px; }}
                .insight-title-seg {{ color: #1e40af; font-size: 1.02rem; font-weight: 700; margin: 0; }}
                .play-btn-seg {{ background: linear-gradient(135deg, #3b82f6 0%, #7c3aed 100%); color: white; border: none; border-radius: 8px; padding: 6px 14px; font-size: 0.82rem; font-weight: 700; cursor: pointer; box-shadow: 0 2px 8px rgba(59,130,246,0.35); white-space: nowrap; flex-shrink: 0; margin-left: 16px; margin-top: 2px; transition: all 0.2s ease; }}
                .play-btn-seg:hover {{ background: linear-gradient(135deg, #2563eb 0%, #5b21b6 100%); box-shadow: 0 4px 12px rgba(59,130,246,0.45); transform: translateY(-1px); }}
                .insight-text-seg {{ color: #1e293b; font-size: 0.93rem; line-height: 1.65; margin: 0; }}
            </style>
            <div class="insight-box-seg">
                <div class="insight-header-seg">
                    <span class="insight-title-seg">📊 User Segment Analysis — Insights</span>
                    <button class="play-btn-seg" onclick="toggleAudio_seg()" id="playBtn_seg">🔊 Play</button>
                </div>
                <div class="insight-text-seg">
                    • <b>EMPLOYEE</b> segment typically shows the highest improvement owing to prior work experience and context.<br/>
                    • <b>INTERN</b> segment may have lower baseline but shows rapid improvement with guided training.<br/>
                    • <b>FRESHER</b> segment benefits most from foundational and onboarding-type training programs.<br/>
                    • <b>Suggestion:</b> Customize training content per user segment — role-based learning paths yield 30-40% better outcomes.
                </div>
            </div>
            <audio id="insightAudio_seg" src="data:audio/mp3;base64,{b64_audio}"></audio>
            <script>
                var isPlaying_seg = false;
                var audio_seg = document.getElementById("insightAudio_seg");
                var btn_seg = document.getElementById("playBtn_seg");
                audio_seg.onended = function() {{ isPlaying_seg = false; btn_seg.innerHTML = "🔊 Play"; }};
                function toggleAudio_seg() {{
                    if (!isPlaying_seg) {{ audio_seg.play(); isPlaying_seg = true; btn_seg.innerHTML = "⏹ Stop"; }}
                    else {{ audio_seg.pause(); audio_seg.currentTime = 0; isPlaying_seg = false; btn_seg.innerHTML = "🔊 Play"; }}
                }}
            </script>
            """, height=210)
        
        st.markdown("<br>", unsafe_allow_html=True)

    # ========== TAB 5: AI INSIGHTS & RECOMMENDATIONS ==========
    elif st.session_state.active_tab == "🤖 AI":

        st.markdown('<br>', unsafe_allow_html=True)

        ai_kpi_query = f"""
            SELECT 
                ROUND(AVG(effectiveness_score),2) AS effectiveness,
                ROUND(AVG(avg_satisfaction),2) AS satisfaction,
                ROUND(AVG(avg_improvement),2) AS improvement
            FROM {effectiveness_table}
            {"WHERE snapshot_time = '" + selected_snap + "'" if selected_snap != "Latest (Live)" else ""}
        """

        ai_kpi_df = run_query(ai_kpi_query)

        eff = float(ai_kpi_df.iloc[0]["effectiveness"] or 0)
        sat = float(ai_kpi_df.iloc[0]["satisfaction"] or 0)
        impr = float(ai_kpi_df.iloc[0]["improvement"] or 0)

        st.subheader("🚀 Productivity Impact Metrics")
        prod_df = run_query(f"""
            SELECT avg_task_improvement, avg_time_saved, avg_error_reduction 
            FROM {productivity_table}
            {"WHERE snapshot_time = '" + selected_snap + "'" if selected_snap != "Latest (Live)" else ""}
        """)
        p1, p2, p3 = st.columns(3)
        with p1:
            st.metric("📌 Task Improvement", f"{round(prod_df['avg_task_improvement'][0] or 0,2)}%", delta="↑ Strong")
        with p2:
            st.metric("⏱️ Time Saved", f"{round(prod_df['avg_time_saved'][0] or 0,2)}%", delta="↑ Positive")
        with p3:
            st.metric("🐞 Error Reduction", f"{round(prod_df['avg_error_reduction'][0] or 0,2)}%", delta="↓ Improved", delta_color="inverse")
        
        st.markdown("---")
        alert_items_html = ""
        if eff < 60:
            alert_items_html += '<div class="alert-item-error">🚨 ALERT: Training effectiveness is critically low!</div>'
        if sat < 50:
            alert_items_html += '<div class="alert-item-warning">⚠️ ALERT: User satisfaction is dropping!</div>'
        if eff >= 60 and sat >= 50:
            alert_items_html += '<div class="alert-item-success">✅ All systems operating within normal parameters.</div>'
        st.markdown(f"""
        <div class="unified-alert-panel">
            <div class="panel-heading" style="color:#991b1b;">🚨 System Alerts</div>
            {alert_items_html}
        </div>""", unsafe_allow_html=True)
        
        insight_items_html = ""
        if eff < 60:
            insight_items_html += '<div class="alert-item-warning">⚠️ Overall training effectiveness is low. Immediate action needed.</div>'
        if impr < 50:
            insight_items_html += '<div class="alert-item-warning">📉 Improvement rate is low → training content may be weak.</div>'
        if sat < 60:
            insight_items_html += '<div class="alert-item-warning">😡 Low satisfaction → trainer or delivery issue.</div>'
        if not insight_items_html:
            insight_items_html = '<div class="alert-item-success">✅ No critical insights flagged. All metrics are within healthy range.</div>'
        st.markdown(f"""
        <div class="unified-insights-panel">
            <div class="panel-heading" style="color:#92400e;">🧠 Smart Insights (Auto Generated)</div>
            {insight_items_html}
        </div>""", unsafe_allow_html=True)
        
        rec_items_html = ""
        if eff < 60:
            rec_items_html += '<div class="alert-item-error">👉 Improve training design and reassign trainers</div>'
        if sat < 70:
            rec_items_html += '<div class="alert-item-info">👉 Focus on trainer communication &amp; engagement</div>'
        if impr < 50:
            rec_items_html += '<div class="alert-item-warning">👉 Reduce difficulty level or extend training duration</div>'
        if eff >= 60 and sat >= 70 and impr >= 50:
            rec_items_html = '<div class="alert-item-success">👉 All metrics healthy — continue current training strategies.</div>'
        st.markdown(f"""
        <div class="unified-recommendations-panel">
            <div class="panel-heading" style="color:#0c4a6e;">🎯 Recommended Actions</div>
            {rec_items_html}
        </div>""", unsafe_allow_html=True)
        
        if eff > 80:
            ai_status_html = '<div class="alert-item-success">✅ <b>Outstanding Performance</b>: Training programs are achieving exceptional effectiveness scores. Continue current strategies.</div>'
        elif eff > 60:
            ai_status_html = '<div class="alert-item-warning">⚠️ <b>Room for Improvement</b>: Training effectiveness is moderate. Consider reviewing underperforming programs and trainer assignments.</div>'
        else:
            ai_status_html = '<div class="alert-item-error">❌ <b>Critical Attention Required</b>: Training programs need significant improvement. Immediate action recommended.</div>'
        st.markdown(f"""
        <div class="unified-ai-panel">
            <div class="panel-heading" style="color:#5b21b6;">🧠 AI-Powered Insights &amp; Recommendations</div>
            <div class="ai-inner-grid">
                <div>{ai_status_html}</div>
                <div class="alert-item-info">
                    💡 <b>Strategic Recommendations</b><br/><br/>
                    • Focus resources on high-risk training programs<br/>
                    • Invest in top-performing trainers<br/>
                    • Optimize learning paths based on user segments
                </div>
            </div>
            <div class="insight-cards-grid">
                <div class="insight-card-inner"><strong>🎯 Key Focus Area</strong><span>Monitor dropout rates in high-difficulty programs</span></div>
                <div class="insight-card-inner"><strong>📈 Growth Opportunity</strong><span>Scale successful training methodologies across teams</span></div>
                <div class="insight-card-inner"><strong>🔍 Next Steps</strong><span>Conduct deeper analysis on productivity correlations</span></div>
            </div>
        </div>""", unsafe_allow_html=True)
    
    # Footer
    st.markdown("---")
    ist = pytz.timezone("Asia/Kolkata")
    st.caption(f"🔄 Dashboard refreshed at {datetime.now(ist).strftime('%d %b %Y, %I:%M %p IST')}")