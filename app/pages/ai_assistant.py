""" 🚀 AI Assistant - Fully Dynamic Response (No Hardcoded Keyword Matching) """
import streamlit as st
from datetime import datetime
from gtts import gTTS
import tempfile
import base64
import os
from groq import Groq
from databricks import sql
import re
import pandas as pd
import json

# ---------------------------
# 🔐 CONFIG
# ---------------------------
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
DATABRICKS_SERVER_HOSTNAME = os.getenv("DATABRICKS_SERVER_HOSTNAME")
DATABRICKS_HTTP_PATH = os.getenv("DATABRICKS_HTTP_PATH")
DATABRICKS_TOKEN = os.getenv("DATABRICKS_TOKEN")

# ---------------------------
# 📜 CHAT HISTORY MANAGEMENT
# ---------------------------
def save_chat_history():
    if "messages" in st.session_state and len(st.session_state.messages) > 0:
        history_file = "chat_history.json"
        recent_messages = st.session_state.messages[-10:] if len(st.session_state.messages) > 10 else st.session_state.messages
        serializable = []
        for msg in recent_messages:
            serializable.append({"role": msg["role"], "content": msg["content"]})
        with open(history_file, 'w') as f:
            json.dump(serializable, f)

def load_chat_history():
    history_file = "chat_history.json"
    if os.path.exists(history_file):
        try:
            with open(history_file, 'r') as f:
                return json.load(f)
        except:
            return []
    return []

def clear_old_chats():
    if "messages" in st.session_state and len(st.session_state.messages) > 10:
        st.session_state.messages = st.session_state.messages[-10:]
        save_chat_history()

# ---------------------------
# 🔊 TEXT TO SPEECH
# ---------------------------
def prepare_text_for_tts(text: str) -> str:
    """Convert text to clean, natural spoken English for TTS."""
    # Fix raw long decimals like 1.000000 or 0.320000
    def fix_raw_decimal(m):
        val = float(m.group())
        if 0.0 <= val <= 1.0:
            return f"{val*100:.0f} percent"
        return f"{val:.1f}"
    text = re.sub(r'\b\d+\.\d{4,}\b', fix_raw_decimal, text)
    # "45%" -> "45 percent"
    text = re.sub(r'(\d+(?:\.\d+)?)%', r'\1 percent', text)
    # Remove markdown/symbols
    text = re.sub(r'[•*_#]', '', text)
    # Keep only speakable characters
    text = re.sub(r'[^\w\s.,!\'?%-]', ' ', text)
    text = re.sub(r'\s+', ' ', text).strip()
    return text


def speak(text):
    clean_text = prepare_text_for_tts(text)
    tts = gTTS(text=clean_text[:600], lang='en', slow=False)
    temp_file = tempfile.NamedTemporaryFile(delete=False, suffix=".mp3")
    tts.save(temp_file.name)
    return temp_file.name

def autoplay_audio(file_path):
    if not os.path.exists(file_path):
        return
    with open(file_path, "rb") as f:
        data = f.read()
    b64 = base64.b64encode(data).decode()
    md = f"""
    <audio controls autoplay style="margin-top:6px; width: 250px;">
        <source src="data:audio/mp3;base64,{b64}" type="audio/mp3">
    </audio>
    """
    st.markdown(md, unsafe_allow_html=True)

# ---------------------------
# 🧠 STEP 1: CONVERT QUESTION → SQL (GROQ)
# ---------------------------
def generate_sql(query: str) -> str:
    system_prompt = """You are a Databricks SQL expert. Convert the user's question to a SQL query.

Rules:
- Return ONLY the SQL query, nothing else
- Do NOT include words like "Here is" or "The SQL query"
- Do NOT include explanations
- Do NOT include markdown formatting or backticks
- Output MUST start with SELECT
- End with semicolon

Available Tables and Columns:

1. training_project.gold_trainer_performance
   Columns: trainer_name, avg_improvement, avg_satisfaction, total_trainings

2. training_project.gold_training_effectiveness
   Columns: training_id_std, training_name, user_type, total_participants, avg_improvement, avg_satisfaction, completion_rate, effectiveness_score

3. training_project.gold_high_risk_training
   Columns: training_id_std, training_name, avg_improvement, avg_satisfaction, dropout_rate, risk_score, risk_level

4. training_project.gold_productivity_impact
   Columns: avg_task_improvement, avg_time_saved, avg_error_reduction

5. training_project.gold_dropout_analysis
   Columns: completion_status, difficulty_level, user_count, avg_attendance

6. training_project.silver_final_dataset
   Columns: training_type, productivity_gain, score_improvement, satisfaction_score, completion_status, difficulty_level, user_type, training_name, trainer_name

Examples:
Q: Which trainings are high risk?
A: SELECT training_name, risk_score, risk_level, dropout_rate FROM training_project.gold_high_risk_training WHERE risk_level = 'HIGH' ORDER BY risk_score DESC;

Q: Show me top trainers
A: SELECT trainer_name, avg_improvement, avg_satisfaction, total_trainings FROM training_project.gold_trainer_performance ORDER BY avg_improvement DESC LIMIT 5;

Q: What is the dropout situation?
A: SELECT training_name, dropout_rate, risk_level FROM training_project.gold_high_risk_training ORDER BY dropout_rate DESC LIMIT 10;

Q: Compare training performance by difficulty
A: SELECT difficulty_level, AVG(score_improvement) as avg_improvement, AVG(satisfaction_score) as avg_satisfaction FROM training_project.silver_final_dataset GROUP BY difficulty_level;

Q: Which training type has highest productivity gain?
A: SELECT training_type, AVG(productivity_gain) as avg_productivity_gain FROM training_project.silver_final_dataset WHERE training_type != 'Unknown' GROUP BY training_type ORDER BY avg_productivity_gain DESC;
"""
    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0,
        max_tokens=300,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": query}
        ]
    )
    sql_query = response.choices[0].message.content.strip()
    sql_query = re.sub(r'```sql\s*', '', sql_query, flags=re.IGNORECASE)
    sql_query = re.sub(r'```\s*', '', sql_query)
    sql_query = re.sub(r'^sql\s*', '', sql_query, flags=re.IGNORECASE)
    sql_query = sql_query.strip()

    if not sql_query.upper().startswith("SELECT"):
        match = re.search(r'(SELECT.*?;)', sql_query, re.IGNORECASE | re.DOTALL)
        if match:
            sql_query = match.group(1)
        else:
            return None

    if not sql_query.endswith(';'):
        sql_query += ';'

    return sql_query

# ---------------------------
# 🧠 STEP 2: CONVERT DATAFRAME → NATURAL LANGUAGE (GROQ)
# ---------------------------
def format_dataframe_for_display(df: pd.DataFrame) -> pd.DataFrame:
    """Pre-format numeric columns so Groq and TTS see 100% not 1.000000"""
    pct_keywords = ['rate', 'completion', 'dropout', 'gain', 'improvement',
                    'reduction', 'success', 'attendance', 'productivity']
    df_fmt = df.copy()
    for col in df_fmt.columns:
        col_lower = col.lower()
        if pd.api.types.is_float_dtype(df_fmt[col]):
            is_pct = any(kw in col_lower for kw in pct_keywords)
            if is_pct:
                df_fmt[col] = df_fmt[col].apply(
                    lambda v: f"{v*100:.0f}%" if pd.notna(v) and 0 <= v <= 1
                    else (f"{v:.1f}%" if pd.notna(v) else "N/A")
                )
            else:
                df_fmt[col] = df_fmt[col].apply(
                    lambda v: f"{v:.2f}" if pd.notna(v) else "N/A"
                )
    return df_fmt


def dataframe_to_natural_language(query: str, df: pd.DataFrame) -> str:
    df_clean = format_dataframe_for_display(df)
    max_rows = 20
    if len(df_clean) > max_rows:
        data_str = df_clean.head(max_rows).to_string(index=False)
        data_str += f"\n... (showing {max_rows} of {len(df_clean)} total records)"
    else:
        data_str = df_clean.to_string(index=False)

    system_prompt = """You are a business analytics expert giving sharp, concise answers.

Rules:
- Answer in 3-6 lines MAX
- List only the key facts/numbers, no filler sentences
- No phrases like "Based on the data", "These results suggest", "Further analysis needed"
- No conclusions, no recommendations unless asked
- Do NOT use markdown bold (**), asterisks (*), or emojis
- Use plain text only
- Start directly with the answer
"""
    user_message = f"""User Question: {query}

Data:
{data_str}

Give a short, direct answer. Facts and numbers only. No filler."""

    response = client.chat.completions.create(
        model="llama-3.1-8b-instant",
        temperature=0.2,
        max_tokens=400,
        messages=[
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": user_message}
        ]
    )
    answer = response.choices[0].message.content.strip()
    # Strip any markdown that might slip through
    answer = re.sub(r'\*\*', '', answer)
    answer = re.sub(r'\*', '', answer)
    answer = re.sub(r'#+\s', '', answer)
    return answer

# ---------------------------
# 🚀 MAIN AI FUNCTION
# ---------------------------
def generate_ai_response(query: str) -> str:
    connection = None
    cursor = None
    try:
        # Step 1: Generate SQL
        sql_query = generate_sql(query)
        if not sql_query:
            return "I could not generate a valid SQL query for your question. Please try rephrasing."

        print(f"✅ SQL: {sql_query}")

        # Step 2: Connect to Databricks & Execute
        connection = sql.connect(
            server_hostname=DATABRICKS_SERVER_HOSTNAME,
            http_path=DATABRICKS_HTTP_PATH,
            access_token=DATABRICKS_TOKEN
        )
        cursor = connection.cursor()
        cursor.execute(sql_query)
        rows = cursor.fetchall()
        columns = [col[0] for col in cursor.description]

        if not rows:
            return "No data found for your question. The query ran successfully but returned no results."

        df = pd.DataFrame(rows, columns=columns)

        # Step 3: Dynamically format response using Groq
        answer = dataframe_to_natural_language(query, df)
        return answer

    except Exception as e:
        error_msg = str(e)
        print(f"❌ Error: {error_msg}")
        # Store real error in session state for debug visibility
        st.session_state["last_error"] = error_msg
        # Surface the real cause to the user instead of a generic message
        if "AnalysisException" in error_msg or "ParseException" in error_msg:
            return "The query could not be executed on the database. Please try rephrasing your question."
        elif "AuthenticationError" in error_msg or "Unauthorized" in error_msg:
            return "Database authentication failed. Please check your credentials."
        elif not DATABRICKS_SERVER_HOSTNAME or not DATABRICKS_HTTP_PATH or not DATABRICKS_TOKEN:
            return "Databricks environment variables are not set. Please check DATABRICKS_SERVER_HOSTNAME, DATABRICKS_HTTP_PATH, and DATABRICKS_TOKEN."
        elif "ConnectionError" in error_msg or "connect" in error_msg.lower():
            return f"Could not connect to Databricks: {error_msg}"
        elif "RateLimitError" in error_msg or "rate_limit" in error_msg.lower():
            return "Groq API rate limit reached. Please wait a moment and try again."
        elif "groq" in error_msg.lower() or "api key" in error_msg.lower():
            return f"Groq API error: {error_msg}"
        else:
            return f"Error: {error_msg}"

    finally:
        try:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
        except:
            pass

# ---------------------------
# 📊 DYNAMIC CARDS — fetch live data from Databricks
# ---------------------------
def fetch_dynamic_cards() -> dict:
    """
    Runs three lightweight queries to power the AI Insights and
    Recommended Actions cards.  Returns a dict with safe fallbacks
    so the UI never crashes even if Databricks is unreachable.
    """
    result = {
        "high_risk_training": "N/A",
        "high_risk_dropout": "N/A",
        "top_productivity_type": "N/A",
        "top_productivity_gain": "N/A",
        "top_trainer": "N/A",
        "top_trainer_improvement": "N/A",
        "high_difficulty_training": "N/A",
        "low_completion_training": "N/A",
        "low_satisfaction_trainer": "N/A",
    }
    connection = None
    cursor = None
    try:
        connection = sql.connect(
            server_hostname=DATABRICKS_SERVER_HOSTNAME,
            http_path=DATABRICKS_HTTP_PATH,
            access_token=DATABRICKS_TOKEN
        )
        cursor = connection.cursor()

        # 1️⃣ Highest-risk training (for Insights card)
        cursor.execute("""
            SELECT training_name, dropout_rate
            FROM training_project.gold_high_risk_training
            WHERE risk_level = 'HIGH'
            ORDER BY dropout_rate DESC
            LIMIT 1;
        """)
        row = cursor.fetchone()
        if row:
            dropout_pct = f"{row[1]*100:.0f}%" if row[1] <= 1 else f"{row[1]:.0f}%"
            result["high_risk_training"] = row[0]
            result["high_risk_dropout"] = dropout_pct

        # 2️⃣ Top training type by productivity gain (for Insights card)
        cursor.execute("""
            SELECT training_type, AVG(productivity_gain) as avg_gain
            FROM training_project.silver_final_dataset
            GROUP BY training_type
            ORDER BY avg_gain DESC
            LIMIT 1;
        """)
        row = cursor.fetchone()
        if row:
            gain_pct = f"+{row[1]*100:.0f}%" if row[1] <= 1 else f"+{row[1]:.0f}%"
            result["top_productivity_type"] = row[0]
            result["top_productivity_gain"] = gain_pct

        # 3️⃣ Top trainer by avg_improvement (for Insights card)
        cursor.execute("""
            SELECT trainer_name, avg_improvement
            FROM training_project.gold_trainer_performance
            ORDER BY avg_improvement DESC
            LIMIT 1;
        """)
        row = cursor.fetchone()
        if row:
            imp_pct = f"+{row[1]*100:.0f}%" if row[1] <= 1 else f"+{row[1]:.0f}%"
            result["top_trainer"] = row[0]
            result["top_trainer_improvement"] = imp_pct

        # 4️⃣ Training with highest difficulty needing reduction (for Actions card)
        cursor.execute("""
            SELECT training_name
            FROM training_project.gold_high_risk_training
            ORDER BY dropout_rate DESC
            LIMIT 1;
        """)
        row = cursor.fetchone()
        if row:
            result["high_difficulty_training"] = row[0]

        # 5️⃣ Training with lowest completion rate (for Actions card)
        cursor.execute("""
            SELECT training_name
            FROM training_project.gold_training_effectiveness
            ORDER BY completion_rate ASC
            LIMIT 1;
        """)
        row = cursor.fetchone()
        if row:
            result["low_completion_training"] = row[0]

        # 6️⃣ Trainer with lowest avg_satisfaction (for Actions card)
        cursor.execute("""
            SELECT trainer_name
            FROM training_project.gold_trainer_performance
            ORDER BY avg_satisfaction ASC
            LIMIT 1;
        """)
        row = cursor.fetchone()
        if row:
            result["low_satisfaction_trainer"] = row[0]

    except Exception as e:
        print(f"❌ Card fetch error: {e}")
    finally:
        try:
            if cursor:
                cursor.close()
            if connection:
                connection.close()
        except:
            pass

    return result

# ---------------------------
# 🎨 MAIN PAGE
# ---------------------------
def show():
    st.markdown("""
    <style>
    .main { background-color: #f8fafc; }
    h1 {
        color: #1e3a8a !important;
        font-weight: 850 !important;
        font-size: 2.8rem !important;
        letter-spacing: -0.03em !important;
        margin-top: 25px !important;
        margin-bottom: 0.5rem !important;
    }
    .insight-card {
        background: #dde3f5;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #6366f1;
        color: #1e1b4b;
    }
    .action-card {
        background: #d1fae5;
        padding: 1rem;
        border-radius: 10px;
        border-left: 4px solid #10b981;
        color: #064e3b;
    }
    .chat-user {
        background: #4f46e5;
        color: white;
        padding: 0.7rem 1rem;
        border-radius: 12px;
        display: inline-block;
        max-width: 70%;
        white-space: pre-wrap;
        word-wrap: break-word;
        line-height: 1.5;
        border: 1px solid #e2e8f0;
    }
    .chat-ai {
        background: #f1f5f9;
        color: #1e293b;
        padding: 0.7rem 1rem;
        border-radius: 12px;
        display: inline-block;
        max-width: 70%;
        white-space: pre-wrap;
        word-wrap: break-word;
        line-height: 1.5;
        border: 1px solid #c7d2fe;
    }
    .chat-row { display: flex; margin-bottom: 12px; }
    .chat-row.user { justify-content: flex-end; }
    .chat-row.ai { justify-content: flex-start; }
    .stTextInput > div > div > input {
        background-color: #eef2ff !important;
        border: 2px solid #6366f1 !important;
        border-radius: 10px !important;
        color: #1e1b4b !important;
        font-size: 0.95rem !important;
        padding: 0.5rem 0.8rem !important;
    }
    .stTextInput > div > div > input:focus {
        background-color: #e0e7ff !important;
        border-color: #4f46e5 !important;
        box-shadow: 0 0 0 2px rgba(99,102,241,0.2) !important;
    }
    .stTextInput > div > div > input::placeholder {
        color: #818cf8 !important;
    }
    button[kind="primary"] {
        background-color: #4f46e5 !important;
        color: white !important;
        border-radius: 10px !important;
        height: 45px !important;
        font-weight: 600 !important;
        border: none !important;
    }
    button[kind="primary"]:hover {
        background-color: #44a2ef !important;
        transform: scale(1.05);
    }
    </style>
    """, unsafe_allow_html=True)

    st.markdown('<h1>&#129302; AI Decision Assistant</h1>', unsafe_allow_html=True)
    st.markdown('<p style="font-size:1.1rem; font-weight:600; color:#64748b; margin-top:-10px;">🚀 AI-powered insights, recommendations & intelligent decision support</p>', unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── DYNAMIC CARDS (fetched once per session) ──────────────────────────────
    if "card_data" not in st.session_state:
        with st.spinner("Loading live insights..."):
            st.session_state.card_data = fetch_dynamic_cards()

    cards = st.session_state.card_data

    col1, col2 = st.columns(2)
    with col1:
        st.markdown("### 🧠 AI Insights")
        st.markdown(f"""
        <div class="insight-card">
        ⚠ {cards['high_risk_training']} risk increased (Dropout {cards['high_risk_dropout']})<br><br>
        📈 {cards['top_productivity_type']} highest productivity gain ({cards['top_productivity_gain']})<br><br>
        👨‍🏫 Trainer {cards['top_trainer']} {cards['top_trainer_improvement']} outcomes
        </div>
        """, unsafe_allow_html=True)
    with col2:
        st.markdown("### 🎯 Recommended Actions")
        st.markdown(f"""
        <div class="action-card">
        ✔ Reduce {cards['high_difficulty_training']} difficulty<br><br>
        ✔ Add beginner modules for {cards['low_completion_training']}<br><br>
        ✔ Improve engagement for trainer {cards['low_satisfaction_trainer']}
        </div>
        """, unsafe_allow_html=True)

    st.markdown("---")

    if "messages" not in st.session_state:
        st.session_state.messages = load_chat_history()

    if "input_key" not in st.session_state:
        st.session_state.input_key = 0

    # Display chat history
    for msg in st.session_state.messages:
        if msg["role"] == "user":
            st.markdown(f"""
            <div class="chat-row user">
                <div class="chat-user">{msg['content']}</div>
            </div>
            """, unsafe_allow_html=True)
        else:
            formatted = msg['content'].replace('\n', '<br>')
            st.markdown(f"""
            <div class="chat-row ai">
                <div class="chat-ai">{formatted}</div>
            </div>
            """, unsafe_allow_html=True)

        if "audio" in msg:
            autoplay_audio(msg["audio"])

    st.markdown("---")

    col1, col2 = st.columns([4, 1])
    with col1:
        user_input = st.text_input(
            "",
            placeholder="Ask anything: Which trainings are failing? Who are top trainers?",
            label_visibility="collapsed",
            key=f"user_input_{st.session_state.input_key}"
        )
    with col2:
        send = st.button("Send", use_container_width=True, type="primary")

    st.markdown("<br>", unsafe_allow_html=True)

    col_left, col_center, col_right = st.columns([2, 2, 2])
    with col_center:
        clear_clicked = st.button("🗑️ Clear History", key="clear_history_btn", use_container_width=True, type="primary")

    if clear_clicked:
        st.session_state.messages = []
        if os.path.exists("chat_history.json"):
            os.remove("chat_history.json")
        st.rerun()

    if send and user_input and user_input.strip():
        st.session_state.messages.append({
            "role": "user",
            "content": user_input.strip()
        })

        with st.spinner("Fetching data and generating answer..."):
            ai_response = generate_ai_response(user_input.strip())

        audio_file = speak(ai_response)

        st.session_state.messages.append({
            "role": "assistant",
            "content": ai_response,
            "audio": audio_file
        })

        clear_old_chats()
        save_chat_history()
        st.session_state.input_key += 1
        st.rerun()


if __name__ == "__main__":
    show()