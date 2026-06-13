import streamlit as st
import re

@st.cache_data(ttl=30)
def run_cached_query(query):
    return st.session_state.run_query(query)

def show():

    # ---------------------------
    # PAGE STYLE
    # ---------------------------
    st.markdown("""
    <style>
    [data-testid="stSidebar"]{display:none;}
    header{visibility:hidden;}
    footer{visibility:hidden;}

    .block-container{
        padding-top:2rem;
        padding-left:1rem !important;
        padding-right:1rem !important;
        max-width:100% !important;
    }

    .stApp{
        background: #f8faff;
        animation: gradientShift 15s ease infinite;
        background-size: 200% 200%;
    }

    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }

    .login-title{
        font-size:clamp(26px, 6vw, 42px);
        font-weight:800;
        color:#1e293b !important;
        margin-bottom:5px;
        text-align:center;
        animation: slideDown 0.8s ease-out;
        letter-spacing:1px;
    }

    .login-sub{
        background:#2563eb !important;
        padding:8px 20px;
        border-radius:40px;
        display:block;
        width:fit-content;
        max-width:90%;
        margin:0 auto 25px auto;
        color:#ffffff !important;
        font-size:clamp(13px, 3vw, 16px);
        font-weight:600;
        box-shadow:0 4px 15px rgba(0,0,0,0.1);
        animation: fadeIn 1s ease-out;
        text-align:center;
        word-break:break-word;
    }

    .stTextInput input {
        border-radius:12px;
        border:1px solid #cbd5e1 !important;
        background-color:#ffffff !important;
        padding:12px 14px;
        color:#0f172a !important;
        font-size:clamp(13px, 3vw, 16px) !important;
        width:100% !important;
        box-sizing:border-box;
    }

    .stButton>button{
        background: linear-gradient(135deg, #2563eb, #3b82f6, #60a5fa) !important;
        color:white !important;
        border:none;
        border-radius:12px;
        padding:14px !important;
        font-weight:600;
        font-size:clamp(13px, 3vw, 16px) !important;
        text-transform:uppercase;
        margin-top:10px;
        transition: all 0.3s ease-in-out !important;
        width:100% !important;
    }

    div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlock"]{
        background:#ffffff !important;
        border-radius:20px;
        padding:clamp(18px, 4vw, 35px);
        box-shadow:0 15px 35px rgba(0,0,0,0.2);
        border:3px solid #1d4ed8 !important;
        box-sizing:border-box;
        width:100%;
    }

    .stTabs [data-baseweb="tab-list"]{
        gap:6px;
        justify-content:center;
        margin-bottom:20px;
        flex-wrap:wrap;
    }

    .stTabs [data-baseweb="tab"]{
        font-size:clamp(13px, 3vw, 18px) !important;
        font-weight:700 !important;
        padding:10px 16px !important;
        border-radius:12px 12px 0 0 !important;
        background-color:#f1f5f9 !important;
        color:#334155 !important;
        white-space:nowrap;
    }

    .stTabs [aria-selected="true"]{
        background:linear-gradient(135deg,#2563eb,#3b82f6) !important;
        color:white !important;
    }

    /* Responsive column layout — on small screens use full width */
    @media (max-width: 640px) {
        /* Force the middle column to take full width */
        [data-testid="column"]:first-child,
        [data-testid="column"]:last-child {
            display: none !important;
        }
        [data-testid="column"]:nth-child(2) {
            width: 100% !important;
            flex: 1 1 100% !important;
            min-width: 100% !important;
        }

        .stTabs [data-baseweb="tab"]{
            padding:8px 10px !important;
            font-size:12px !important;
        }

        div[data-testid="stVerticalBlock"] > div[data-testid="stVerticalBlock"]{
            padding:16px !important;
            border-radius:14px;
        }
    }

    @media (max-width: 768px) {
        .block-container{
            padding-left:0.5rem !important;
            padding-right:0.5rem !important;
        }
    }
    </style>
    """, unsafe_allow_html=True)

    col1, col2, col3 = st.columns([1,2,1])

    with col2:

        st.markdown('<div class="login-title">🔐 Login</div>', unsafe_allow_html=True)
        st.markdown('<div class="login-sub">IT Training Analytics Platform</div>', unsafe_allow_html=True)

        with st.container(border=True):

            tab1, tab2, tab3 = st.tabs(["🔐 Login", "🆕 New User", "🔎 Check Status"])

            # LOGIN TAB
            with tab1:

                username = st.text_input("Username")
                password = st.text_input("Password", type="password")
                role = st.selectbox("Login As", ["User", "Admin"])

                if st.button("Login", use_container_width=True, key="login_btn"):

                    if username == "" or password == "":
                        st.warning("Please enter username and password")

                    elif not re.match("^[a-zA-Z0-9_]+$", username):
                        st.error("Invalid username format")

                    else:

                        query = f"""
                        SELECT username,password,role
                        FROM training_project.users
                        WHERE username='{username}'
                        """

                        df = run_cached_query(query)

                        if df.empty:
                            st.error("User not found")

                        else:

                            db_password = df.iloc[0]["password"]
                            db_role = df.iloc[0]["role"]
                            
                            if db_password is None:

                                update_query=f"""
                                UPDATE training_project.users
                                SET password='{password}'
                                WHERE username='{username}'
                                """
                                st.session_state.run_query(update_query)

                                # ✅ ADD THIS BLOCK (IMPORTANT)
                                emp_query = f"""
                                SELECT emp_id
                                FROM training_project.users
                                WHERE username='{username}'
                                """
                                emp_df = run_cached_query(emp_query)
                                emp_id = emp_df.iloc[0]['emp_id'] if not emp_df.empty else None

                                st.session_state.logged_in=True
                                st.session_state.role = db_role.lower()
                                st.session_state.username=username
                                st.session_state.emp_id = emp_id   # ✅ THIS IS THE FIX
                                st.session_state.page="Home"

                                st.success("Account activated. Password created successfully!")
                                st.rerun()

                            if password == db_password:

                                if role.lower() == db_role.lower():

                                    # Fetch Emp ID
                                    emp_query = f"""
                                    SELECT emp_id
                                    FROM training_project.users
                                    WHERE username='{username}'
                                    """
                                    emp_df = run_cached_query(emp_query)
                                    emp_id = emp_df.iloc[0]['emp_id'] if not emp_df.empty else None

                                    st.session_state.logged_in=True
                                    st.session_state.role = db_role.lower()
                                    st.session_state.username=username
                                    st.session_state.emp_id = emp_id  # <<< STORE EMP ID
                                    st.session_state.page="Home"

                                    st.success(f"Login successful. Your Emp ID: {emp_id}")
                                    st.rerun()

                                else:
                                    st.error("Role mismatch. Select correct login role.")

                            else:
                                st.error("Incorrect password")

            # NEW USER TAB
            with tab2:

                req_username = st.text_input("Request Username")
                req_role = st.selectbox("Request Role",["User"],key="request_role")

                if st.button("Request Access", key="request_access_btn"):

                    with st.spinner("Processing..."):

                        if req_username == "":
                            st.warning("Enter username")

                        else:

                            check_user=f"""
                            SELECT username
                            FROM training_project.users
                            WHERE username='{req_username}'
                            """

                            user_df=st.session_state.run_query(check_user)

                            if not user_df.empty:
                                st.error("Username already exists")

                            else:

                                check_request=f"""
                                SELECT username
                                FROM training_project.user_requests
                                WHERE username='{req_username}'
                                """

                                req_df=st.session_state.run_query(check_request)

                                if not req_df.empty:
                                    st.warning("Request already sent")

                                else:

                                    query=f"""
                                    INSERT INTO training_project.user_requests
                                    (username,requested_role,request_time)
                                    VALUES ('{req_username}','user',current_timestamp())
                                    """

                                    run_cached_query(query)

                                    st.success("Access request sent to admin")

            # CHECK STATUS TAB
            with tab3:

                st.markdown("### 🔎 Check Request Status")
                st.caption("Check whether your access request has been approved by admin")

                check_username = st.text_input("Enter Username")

                if st.button("Check Status", key="check_status_btn"):

                    with st.spinner("Checking status..."):

                        if check_username == "":
                            st.warning("Enter username")

                        else:

                            approved_query=f"""
                            SELECT username
                            FROM training_project.users
                            WHERE username='{check_username}'
                            """

                            approved_df=st.session_state.run_query(approved_query)

                            if not approved_df.empty:
                                # Fetch Emp ID
                                emp_id_query=f"""
                                SELECT emp_id
                                FROM training_project.users
                                WHERE username='{check_username}'
                                """
                                emp_id_df = st.session_state.run_query(emp_id_query)
                                emp_id = emp_id_df.iloc[0]['emp_id'] if not emp_id_df.empty else "N/A"

                                st.success(f"✅ Your account has been approved. Emp ID: {emp_id}. Please login and set your password.")

                            else:

                                pending_query=f"""
                                SELECT username
                                FROM training_project.user_requests
                                WHERE username='{check_username}'
                                """

                                pending_df=st.session_state.run_query(pending_query)

                                if not pending_df.empty:
                                    st.info("⏳ Your request is still pending approval.")

                                else:
                                    notif_query = f"""
                                    SELECT status, message FROM training_project.user_notifications
                                    WHERE username='{check_username}'
                                    ORDER BY created_at DESC LIMIT 1
                                    """
                                    notif_df = st.session_state.run_query(notif_query)
                                    if not notif_df.empty:
                                        status = notif_df.iloc[0]['status']
                                        message = notif_df.iloc[0]['message']
                                        if status == 'rejected':
                                            st.error(f"❌ {message}")
                                        else:
                                            st.info(f"ℹ️ {message}")
                                    else:
                                        st.error("❌ No request found for this username.")

if __name__ == "__main__":
    show()