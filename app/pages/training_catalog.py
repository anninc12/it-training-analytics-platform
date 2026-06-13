""" Training Catalog - Professional Real-Time UI """

import streamlit as st
import pandas as pd

def show():
    if 'run_query' not in st.session_state:
        st.error("Database connection not found.")
        return
        
    run_query = st.session_state.run_query

    # ==============================
    # STYLING: Professional & Dynamic
    # ==============================
    st.markdown("""
        <style>
        .main { 
            background-color: #f8fafc;
        }
        
        /* Hide default Streamlit elements for cleaner look */
        #root > div:nth-child(1) > div.withScreencast > div > div {
            background-color: #f8fafc;
        }
        
        /* Professional Card Styling - Enhanced */
        .catalog-card {
            background: #ffffff;
            padding: 20px 20px 18px 20px;
            border-radius: 16px;
            border: 1px solid #eef2f6;
            border-top: 4px solid #e2e8f0;
            box-shadow: 0 4px 6px -2px rgba(0,0,0,0.03), 0 2px 4px -1px rgba(0,0,0,0.02);
            transition: all 0.25s ease;
            height: 200px;
            display: flex;
            flex-direction: column;
            justify-content: space-between;
            margin-bottom: 30px;
            position: relative;
        }
        
        .catalog-card:hover {
            box-shadow: 0 12px 20px -8px rgba(0,0,0,0.08), 0 4px 8px -2px rgba(0,0,0,0.04);
            transform: translateY(-2px);
            border-color: #e9edf2;
        }

        /* Dynamic Border Colors - Subtle & Professional */
        .border-customer-service { border-top-color: #0e7b9e; border-top-width: 4px; }
        .border-communication { border-top-color: #6d4f9e; border-top-width: 4px; }
        .border-project-management { border-top-color: #a05e2c; border-top-width: 4px; }
        .border-technical { border-top-color: #0f7663; border-top-width: 4px; }
        .border-leadership { border-top-color: #b13e3e; border-top-width: 4px; }
        .border-sales { border-top-color: #a63d6f; border-top-width: 4px; }
        .border-analytics { border-top-color: #2b5f9e; border-top-width: 4px; }
        .border-default { border-top-color: #5e6c84; border-top-width: 4px; }

        .program-title {
            font-size: 1.1rem;
            font-weight: 700;
            color: #1e2b3c;
            line-height: 1.4;
            margin: 0 0 14px 0;
            letter-spacing: -0.01em;
            display: -webkit-box;
            -webkit-line-clamp: 2;
            -webkit-box-orient: vertical;
            overflow: hidden;
            text-overflow: ellipsis;
            min-height: 48px;
        }
        
        .trainer-name {
            font-size: 0.95rem;
            color: #4a5b6f;
            display: flex;
            align-items: center;
            gap: 8px;
            font-weight: 500;
            margin: 0;
            padding-bottom: 4px;
        }
        
        .trainer-name i, .trainer-emoji {
            font-size: 1rem;
            color: #7f8fa4;
            opacity: 0.9;
        }
        
        .stats-row {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-top: 14px;
            padding-top: 10px;
            border-top: 1px dashed #edf2f7;
        }
        
        .badge {
            padding: 6px 14px;
            border-radius: 30px;
            font-size: 0.8rem;
            font-weight: 600;
            letter-spacing: 0.02em;
            box-shadow: 0 1px 2px rgba(0,0,0,0.02);
        }
        
        .badge-blue { 
            background: #ecf3fa; 
            color: #1f5090; 
        }
        
        .badge-green { 
            background: #eaf6ef; 
            color: #1b7340; 
            font-size: 0.8rem; 
        }
        
        /* Enhanced Select Box Styling */
        div[data-testid="stSelectbox"] > label {
            display: none !important;
        }
        
        div[data-testid="stSelectbox"] > div {
            border: none !important;
            width: 100% !important;
        }
        
        div[data-testid="stSelectbox"] > div > div {
            background: linear-gradient(135deg, #eef2ff, #e0f2fe);
            border: 1px solid #e2e8f0;
            border-radius: 30px;
            padding: 0px 4px;
            transition: all 0.3s ease;
            min-width: 140px;    
            max-width: 180px;
            margin: auto;
            box-shadow: 0 2px 4px rgba(0,0,0,0.02);
        }
        
        div[data-testid="stSelectbox"] > div > div:hover {
            border-color: #3b82f6;
            box-shadow: 0 8px 12px -4px rgba(59, 130, 246, 0.15);
            background: linear-gradient(135deg, #ffffff 0%, #f0f9ff 100%);
        }
        
        div[data-testid="stSelectbox"] > div > div:focus-within {
            border: 1px solid #3b82f6 !important; 
            box-shadow: 0 0 0 1px #3b82f6 !important;
            outline: none !important;
        }
        .stTextInput > div > div {
            border: none !important; /* Removes the red container border */
        }
        div[data-testid="stSelectbox"] select {
            background: transparent !important;
            font-weight: 700;
            color: #1e3a8a;
            padding: 6px 28px 6px 12px !important;
            cursor: pointer;
            font-size: 0.9rem;   /* ADDED: Slightly smaller font */
            width: 100%;          /* ADDED: Takes full width of container */
            min-width: 130px;     /* ADDED: Minimum width for options */
            text-align-last: center;
        }
        
        div[data-testid="stSelectbox"] select option {
            background: white;
            color: #1e2b3c;
            font-weight: 500;
            padding: 12px;
        }
        
        div[data-testid="stSelectbox"] select option:checked {
            background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%);
            color: white;
        }
        
        div[data-testid="stSelectbox"] select option:hover {
            background: #f1f5f9 !important;
        }
        
        div[data-testid="stSelectbox"] svg {
            color: #3b82f6 !important;
            stroke-width: 2;
            margin-right: 8px;
        }
        
        /* Section header styling */
        .section-header {
            font-size: 1.5rem;
            font-weight: 600;
            color: #1e2b3c;
            margin: 20px 0 16px 0;
            letter-spacing: -0.01em;
        }
        
        /* Search input styling */
        .stTextInput > div > div > input {
            background-color: white;
            border: 2px solid #e2e8f0;
            border-radius: 50px;
            padding: 6px 16px;
            font-size: 0.95rem;
            height: 38px; 
            transition: all 0.3s ease;
            width: 100% !important; 
            max-width: none !important;
        }
        
        .stTextInput > div > div > input:focus {
            border-color: #3b82f6;
            box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.1);
        }
        
        /* Button styling */
        .stButton > button {
            background: white;
            border: 2px solid #e2e8f0;
            border-radius: 30px;
            padding: 6px 12px;
            font-size: 0.9rem;
            font-weight: 600;
            color: #2c3e50;
            transition: all 0.3s ease;
            box-shadow: 0 4px 6px -2px rgba(0,0,0,0.03);
        }
        
        .stButton > button:hover {
            background: #f1f5f9;
            border-color: #3b82f6;
            color: #1e3a8a;
            box-shadow: 0 8px 12px -4px rgba(59, 130, 246, 0.15);
            transform: translateY(-1px);
        }
        
        .stButton > button:disabled {
            opacity: 0.5;
            cursor: not-allowed;
            border-color: #e2e8f0;
            background: #f8fafc;
        }
        
        /* Caption styling */
        .stCaption {
            color: #7f8fa4;
            font-size: 0.8rem;
            padding-top: 20px;
        }
        
        /* Divider styling */
        hr {
            margin: 30px 0 10px 0;
            border: none;
            border-top: 1px solid #e6edf4;
        }

        div.stButton > button {
            max-width: 220px;
            margin: auto;
            display: block;
        }
        </style>
    """, unsafe_allow_html=True)

    # ==============================
    # PAGINATION STATE (NEW)
    # ==============================
    if "catalog_limit" not in st.session_state:
        st.session_state.catalog_limit = 9

    if "catalog_offset" not in st.session_state:
        st.session_state.catalog_offset = 0

    # ==============================
    # DATA RETRIEVAL (Silver Layer)
    # ==============================
    try:
        df = run_query("SELECT * FROM training_project.silver_training_programs")
    except Exception as e:
        st.warning("Could not fetch real-time data. Showing demo mode.")
        df = pd.DataFrame({
            'training_name': ['COMMUNICATION SKILLS', 'PYSPARK ADVANCED', 'LEADERSHIP 101'],
            'training_type': ['TECHNICAL', 'SOFT SKILLS'],
            'trainer_name': ['JOSE BOYD', 'MEGHA V', 'SARAH CONNOR'],
            'difficulty_level':['BEGINNER','ADVANCED','INTERMEDIATE'],
            'duration_days': [2, 5, 3]
        })

    # ==============================
    # SEARCH & FILTER SECTION
    # ==============================
    st.markdown("<h1 style='color:#1e3a8a; margin-bottom: 30px;'>📚 Training Catalog</h1>", unsafe_allow_html=True)
    
    col_s1, col_spacer, col_s2 = st.columns([1.5, 1, 1.2])
    with col_s1:
        search_query = st.text_input("", placeholder="Search programs by name......", label_visibility="collapsed")
    with col_s2:
        filter_type = st.selectbox("", ["All programs"] + list(df['training_type'].dropna().unique()), label_visibility="collapsed")

    # Apply Logic (adjust filter logic for "All programs" option)
    filtered_df = df.copy()
    if search_query:
        filtered_df = filtered_df[filtered_df['training_name'].str.contains(search_query, case=False, na=False)]
    if filter_type != "All programs":
        filtered_df = filtered_df[filtered_df['training_type'] == filter_type]

    # ==============================
    # CATALOG GRID
    # ==============================
    st.markdown("<div class='section-header'>🔥 Trending Programs</div>", unsafe_allow_html=True)
    
    if filtered_df.empty:
        st.info("No programs match your search criteria.")
    else:
        # Apply pagination to filtered dataframe
        start_idx = st.session_state.catalog_offset
        end_idx = start_idx + st.session_state.catalog_limit
        paginated_df = filtered_df.iloc[start_idx:end_idx]
        
        # Create a 3-column grid
        rows = [paginated_df[i:i + 3] for i in range(0, paginated_df.shape[0], 3)]
        
        for row in rows:
            cols = st.columns(3, gap="medium")
            for i, (index, prog) in enumerate(row.iterrows()):
                # Determine Dynamic Border Class based on program name
                prog_name_lower = str(prog.get('training_name') or "").lower()
                
                if 'customer service' in prog_name_lower:
                    b_class = "border-customer-service"
                elif 'communication' in prog_name_lower:
                    b_class = "border-communication"
                elif 'project management' in prog_name_lower:
                    b_class = "border-project-management"
                elif 'technical' in prog_name_lower or 'pyspark' in prog_name_lower or 'python' in prog_name_lower:
                    b_class = "border-technical"
                elif 'leadership' in prog_name_lower:
                    b_class = "border-leadership"
                elif 'sales' in prog_name_lower:
                    b_class = "border-sales"
                elif 'analytics' in prog_name_lower or 'data' in prog_name_lower:
                    b_class = "border-analytics"
                else:
                    b_class = "border-default"
                
                with cols[i]:
                    st.markdown(f"""
                        <div class="catalog-card {b_class}">
                            <div>
                                <div class="program-title">{prog['training_name']}</div>
                                <div class="trainer-name">
                                    <span class="trainer-emoji">👤</span> {prog['trainer_name']}
                                </div>
                            </div>
                            <div class="stats-row">
                                <span class="badge badge-blue">{prog['training_type']}</span>
                                <span class="badge badge-green">⏱ {prog['duration_days']} days</span>
                            </div>
                        </div>
                    """, unsafe_allow_html=True)

    # ==============================
    # LOAD MORE (REAL-TIME APP BEHAVIOR)
    # ==============================
    if not filtered_df.empty:
        col_load, col_spacer, col_info = st.columns([2, 4, 2])
        with col_load:
            if st.button("⬇ Load more programs"):
                st.session_state.catalog_offset += 9
                st.rerun()
        with col_info:
            showing = min(len(filtered_df), st.session_state.catalog_offset + st.session_state.catalog_limit)
            total = len(filtered_df)
            st.markdown(
                f"<p style='color:#1e3a8a; font-size: 0.95rem; font-weight:600; margin-top: 12px; white-space: nowrap;'>Showing {showing} of {total} programs</p>",unsafe_allow_html=True)
        # ==============================
        # PAGINATION CONTROLS (NEW)
        # ==============================
        col_prev, col_prev_spacer, col_next_spacer, col_next = st.columns([2, 2, 2, 2])

        with col_prev:
            prev_disabled = st.session_state.catalog_offset < 9
            if st.button("← Previous", disabled=prev_disabled):
                if st.session_state.catalog_offset >= 9:
                    st.session_state.catalog_offset -= 9
                    st.rerun()

        with col_next:
            next_disabled = end_idx >= len(filtered_df)
            if st.button("Next →", disabled=next_disabled, use_container_width=True):
                st.session_state.catalog_offset += 9
                st.rerun()

    st.markdown("---")
    st.markdown("<p style='color: #7f8fa4; font-size: 0.85rem; text-align: center;'>v2.1 | Connected to Databricks Silver Layer • Training Intelligence Platform</p>", unsafe_allow_html=True)