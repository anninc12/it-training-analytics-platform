""" Home Page - Dashboard with KPIs and Recent Activity """

import streamlit as st
import pandas as pd
from datetime import datetime
from streamlit_autorefresh import st_autorefresh

def show():
    st_autorefresh(interval=30000, key="dashboard_refresh")
    run_query = st.session_state.run_query

    # ============================================
    # 🎯 KPI 1: TOTAL PARTICIPANTS
    # ============================================
    total_query = """
        SELECT COUNT(*) AS total_users
        FROM training_project.silver_final_dataset
    """
    total_df = run_query(total_query)
    total_users = int(total_df.iloc[0]["total_users"] or 0)

    # ============================================
    # 🎯 KPI 2: AVG IMPROVEMENT
    # ============================================
    improvement_query = """
        SELECT ROUND(AVG(score_improvement),2) AS avg_improvement
        FROM training_project.silver_final_dataset
    """
    imp_df = run_query(improvement_query)
    avg_improvement = float(imp_df.iloc[0]["avg_improvement"] or 0)

    # ============================================
    # 🎯 KPI 3: AVG SATISFACTION
    # ============================================
    satisfaction_query = """
        SELECT ROUND(AVG(satisfaction_score),2) AS avg_satisfaction
        FROM training_project.silver_final_dataset
    """
    sat_df = run_query(satisfaction_query)
    avg_satisfaction = float(sat_df.iloc[0]["avg_satisfaction"] or 0)

    # ============================================
    # 🎯 KPI 4: PRODUCTIVITY GAIN
    # ============================================
    productivity_query = """
        SELECT ROUND(AVG(avg_task_improvement),2) AS productivity_gain
        FROM training_project.gold_productivity_impact
    """
    prod_df = run_query(productivity_query)
    productivity_gain = float(prod_df.iloc[0]["productivity_gain"] or 0)

    # ==============================
    # GLOBAL PROFESSIONAL STYLING
    # ==============================
    st.markdown("""
        <style>
        /* ── Responsive base ── */
        .block-container {
            padding-left: 1rem !important;
            padding-right: 1rem !important;
            max-width: 100% !important;
        }

        /* KPI Card Styling - 3D Effect */
        .kpi-card {
            background: white;
            padding: 1.2rem 0.8rem;
            border-radius: 15px;
            border-bottom: 4px solid #3b82f6;
            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1);
            text-align: center;
            transition: transform 0.3s ease;
        }
        .kpi-card:hover { transform: translateY(-5px); }
        .kpi-title {
            font-size: clamp(0.65rem, 2vw, 0.85rem);
            color: #64748b;
            text-transform: uppercase;
            letter-spacing: 1px;
            margin-bottom: 8px;
            font-weight: 600;
        }
        .kpi-value {
            font-size: clamp(1.3rem, 4vw, 2rem);
            font-weight: 800;
            color: #1e3a8a;
            word-break: break-all;
        }

        /* ANIMATED ARCHITECTURE CARD */
        .arch-outer-card {
            background: white;
            padding: 2rem;
            border-radius: 1rem;
            border: 1px solid #e5e7eb;
            box-shadow: 0 4px 20px rgba(0,0,0,0.05);
            position: relative;
            overflow: hidden;
            z-index: 1;
        }
        
        .arch-outer-card::before {
            content: "";
            position: absolute;
            top: -50%; left: -50%; width: 200%; height: 200%;
            background: conic-gradient(transparent, #bfdbfe, transparent, #ddd6fe, transparent);
            animation: rotate 8s linear infinite;
            z-index: -1;
        }
        
        .arch-inner-bg {
            background: white;
            padding: 2rem;
            border-radius: 0.9rem;
            position: relative;
            z-index: 2;
        }

        @keyframes rotate {
            100% { transform: rotate(360deg); }
        }

        /* Architecture grid – stacks on mobile */
        .arch-grid {
            display: grid;
            grid-template-columns: 1fr 1fr 1fr;
            gap: 1rem;
        }

        @media (max-width: 640px) {
            .arch-grid {
                grid-template-columns: 1fr;
            }
        }

        .arch-card {
            transition: transform 0.2s ease, box-shadow 0.2s ease;
        }
        .arch-card:hover {
            transform: translateY(-2px);
            box-shadow: 0 8px 12px rgba(0,0,0,0.15) !important;
        }

        /* TABLE CUSTOM STYLING */
        .custom-table-container {
            background: white;
            padding: clamp(14px, 3vw, 24px);
            border-radius: 18px;
            box-shadow: 0 4px 20px rgba(0, 0, 0, 0.05);
            margin-top: 2rem;
            border: 1px solid #f1f5f9;
            overflow-x: auto;          /* horizontal scroll on small screens */
            -webkit-overflow-scrolling: touch;
        }
        
        .modern-table {
            width: 100%;
            min-width: 560px;          /* prevents extreme squishing */
            border-collapse: collapse;
            margin-top: 15px;
            font-family: 'Inter', sans-serif;
        }
        
        .modern-table thead th {
            background: #1e3a8a !important;
            color: #ffffff !important;
            padding: 12px 14px;
            text-align: left;
            font-size: clamp(0.65rem, 1.5vw, 0.75rem);
            text-transform: uppercase;
            letter-spacing: 1px;
            font-weight: 700;
            border: none;
            white-space: nowrap;
        }
        .modern-table thead th:nth-last-child(1), 
        .modern-table thead th:nth-last-child(2) {
            text-align: center;
        }
        
        .modern-table td {
            padding: 12px 14px;
            border-bottom: 1px solid #f1f5f9;
            font-size: clamp(0.75rem, 1.8vw, 0.88rem);
            color: #334155;
            background: transparent !important;
        }

        .modern-table td:nth-child(1) { font-weight: 700; color: #1e40af; }
        .modern-table td:nth-last-child(1), 
        .modern-table td:nth-last-child(2) { text-align: center; }

        .modern-table tbody tr { transition: background 0.2s; }
        .modern-table tbody tr:hover {
            background-color: #f8faff !important;
        }

        /* Duration Tag */
        .tag-duration {
            background: #f1f5f9;
            padding: 4px 10px;
            border-radius: 6px;
            font-weight: 600;
            color: #475569;
            font-size: 0.8rem;
            white-space: nowrap;
        }
        .modern-table tbody tr:nth-child(even) {
            background-color: #f9fbff;
        }

        /* Header responsive text */
        .dash-header h1 {
            font-size: clamp(1.3rem, 5vw, 2.2rem) !important;
        }
        .dash-header p {
            font-size: clamp(0.85rem, 2.5vw, 1.1rem) !important;
        }

        @media (max-width: 640px) {
            .block-container {
                padding-left: 0.5rem !important;
                padding-right: 0.5rem !important;
            }
            .arch-inner-bg {
                padding: 1rem !important;
            }
        }
        </style>
    """, unsafe_allow_html=True)

    # ==============================
    # HEADER 
    # ==============================
    st.markdown("""
        <div class="dash-header" style='background: linear-gradient(135deg, #3b82f6 0%, #1e40af 100%);
                    padding: clamp(1.2rem, 4vw, 2.5rem);
                    border-radius: 1rem;
                    margin-bottom: 2rem;
                    box-shadow: 0 10px 25px rgba(59, 130, 246, 0.2);'>
            <h1 style='color: white; font-weight: 800; margin-top:0; font-family: "Inter", sans-serif;'>
                🎓 Training Intelligence Platform
            </h1>
            <p style='color: rgba(255,255,255,0.85); margin-top: 0.5rem;'>
                Professional Analytics Dashboard & Enterprise Insights
            </p>
        </div>
    """, unsafe_allow_html=True)

    # ==============================
    # KPI CARDS
    # ==============================
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown(f'<div class="kpi-card"><div class="kpi-title">Total Users</div><div class="kpi-value">{total_users}</div></div>', unsafe_allow_html=True)
    with col2:
        st.markdown(f'<div class="kpi-card"><div class="kpi-title">Avg Improvement</div><div class="kpi-value">{avg_improvement}</div></div>', unsafe_allow_html=True)
    with col3:
        st.markdown(f'<div class="kpi-card"><div class="kpi-title">Satisfaction</div><div class="kpi-value">{avg_satisfaction}</div></div>', unsafe_allow_html=True)
    with col4:
        st.markdown(f'<div class="kpi-card"><div class="kpi-title">Productivity Gain</div><div class="kpi-value">{productivity_gain}</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='margin-top:40px;'></div>", unsafe_allow_html=True)

    # ======================
    # SYSTEM ARCHITECTURE
    # ======================
    architecture_html = """
    <div class="arch-outer-card" style="background: linear-gradient(135deg, #e6f0ff 0%, #f0e6ff 100%); padding:1.5rem; border-radius:1rem; margin-bottom:1rem; border:1px solid rgba(91,134,229,0.2);">
        <div class="arch-inner-bg">
            <h2 style="margin-bottom:1.5rem; color:#334155; font-weight:700; display:flex; align-items:center; gap:12px; margin-top:0; font-size:clamp(1rem,3vw,1.5rem);">
                <span>📦</span> System Architecture
            </h2>
            <div class="arch-grid">
                <div class="arch-card" style="background: linear-gradient(135deg, #5B86E5 0%, #36D1DC 100%); padding:1.2rem; border-radius:0.75rem; border:none; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <h4 style="color:white; margin:0 0 8px 0; font-weight:700;">🗄️ Data Layer</h4>
                    <p style="font-size:0.85rem; color:white; font-weight:500; opacity:0.9; margin:0;">Bronze & Silver Delta Tables</p>
                </div>
                <div class="arch-card" style="background: linear-gradient(135deg, #FF6B6B 0%, #FF8E53 100%); padding:1.2rem; border-radius:0.75rem; border:none; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <h4 style="color:white; margin:0 0 8px 0; font-weight:700;">⚙️ Processing</h4>
                    <p style="font-size:0.85rem; color:white; font-weight:500; opacity:0.9; margin:0;">ML Models & Analytics</p>
                </div>
                <div class="arch-card" style="background: linear-gradient(135deg, #11998e 0%, #38ef7d 100%); padding:1.2rem; border-radius:0.75rem; border:none; box-shadow: 0 4px 6px rgba(0,0,0,0.1);">
                    <h4 style="color:white; margin:0 0 8px 0; font-weight:700;">🚀 Application</h4>
                    <p style="font-size:0.85rem; color:white; font-weight:500; opacity:0.9; margin:0;">Streamlit UI & AI Agent</p>
                </div>
            </div>
        </div>
    </div>
    """
    st.markdown(architecture_html, unsafe_allow_html=True)

    # ==============================
    # RECENT ACTIVITY TABLE
    # ==============================
    activity_query = """
        SELECT 
            employee_id_std,
            training_name,
            training_type,
            trainer_name,
            duration_days,
            completion_status AS training_outcome,
            feedback_date,
            'HISTORICAL' AS data_source
        FROM training_project.silver_final_dataset

        UNION ALL

        SELECT 
            r.employee_id_std,
            r.training_name,
            r.training_type,
            r.trainer_name,
            r.duration_days,
            'IN PROGRESS' AS training_outcome,
            r.created_at AS feedback_date,
            'LIVE' AS data_source
        FROM training_project.training_registration r

        -- 🔥 IMPORTANT: REMOVE DUPLICATES
        WHERE NOT EXISTS (
            SELECT 1
            FROM training_project.silver_final_dataset s
            WHERE s.employee_id_std = r.employee_id_std
              AND s.training_name = r.training_name
        )

        ORDER BY data_source DESC, feedback_date DESC
        LIMIT 10
    """

    recent_activity = run_query(activity_query)

    # Color Mapping Logic
    outcome_colors = {
        "COMPLETED": "#10b981",     # Green
        "PASSED": "#10b981",        # Green
        "FAILED": "#ef4444",        # Red
        "FAIL": "#ef4444",          # Red
        "DROPPED": "#ef4444",       # Red
        "IN PROGRESS": "#f59e0b",   # Orange
        "INCOMPLETE": "#f59e0b"     # Orange
    }
    rows = []
    for _, row in recent_activity.iterrows():
        outcome = str(row['training_outcome']).strip().upper()
        source = str(row['data_source']).strip().upper()
        source_color = "#10b981" if source == "LIVE" else "#64748b"
        text_color = outcome_colors.get(outcome, "#2563eb") 
        
        # Outcome Badge Logic with industry-standard "Soft Pill" look
        bg_opacity = "15" # Hex for roughly 8% opacity
        border_opacity = "30" # Hex for roughly 20% opacity
        
        rows.append(f"""
            <tr>
                <td>{row['employee_id_std']}</td>
                <td>
                    {row['training_name']} 
                    <br>
                    <span style="font-size:10px; color:{source_color}; font-weight:600;">
                        {source}
                    </span>
                </td>
                <td>{row['training_type']}</td>
                <td>{row['trainer_name']}</td>
                <td><span class='tag-duration'>{row['duration_days']} Days</span></td>
                <td>
                    <span style="
                        padding: 5px 12px;
                        border-radius: 50px;
                        font-size: 0.72rem;
                        font-weight: 700;
                        background-color: {text_color}{bg_opacity};
                        color: {text_color};
                        border: 1px solid {text_color}{border_opacity};
                        display: inline-block;
                        min-width: 90px;
                        text-transform: uppercase;
                        letter-spacing: 0.5px;
                        white-space: nowrap;
                    ">
                        {outcome}
                    </span>
                </td>
            </tr>""")
    
    table_rows_html = "".join(rows)

    st.markdown(f"""
    <div class="custom-table-container">
        <h3 style="color:#334155; margin-top:0; font-weight:700; display:flex; align-items:center; gap:10px; font-size:clamp(1rem,3vw,1.25rem);">
            <span>📊</span> Recent Training Activity (Live Feed)
        </h3>
        <p style="color:#64748b; font-size:0.9rem;">
            Showing latest {len(recent_activity)} records
        </p>
        <table class="modern-table">
            <thead>
                <tr>
                    <th>Emp ID</th>
                    <th>Program</th>
                    <th>Type</th>
                    <th>Trainer</th>
                    <th>Duration</th>
                    <th>Outcome</th>
                </tr>
            </thead>
            <tbody>{table_rows_html}</tbody>
        </table>
    </div>
    """, unsafe_allow_html=True)

    # ==============================
    # FOOTER
    # ==============================
    st.markdown(f"""
        <div style='margin-top: 2rem; text-align: right; color: #94a3b8; font-size: 0.75rem; font-weight:600; letter-spacing: 0.5px;'>
            SYSTEM STATUS: <span style="color:#10b981;">ONLINE</span> • LAST UPDATED: {datetime.now().strftime("%H:%M:%S")}
        </div>
    """, unsafe_allow_html=True)