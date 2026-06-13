import streamlit as st
import pandas as pd

def show():

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Plus+Jakarta+Sans:wght@300;400;500;600;700;800&display=swap');

    :root {
        --bg:               #f8f9fc;
        --surface:          #ffffff;
        --border:           #e4e8f0;
        --border-light:     #f0f3f8;
        --primary:          #1a56db;
        --primary-light:    #ebf0fd;
        --success:          #0e9f6e;
        --success-light:    #e8faf4;
        --warning:          #c27803;
        --warning-light:    #fef3c7;
        --danger:           #e02424;
        --danger-light:     #fdf2f2;
        --text-heading:     #111827;
        --text-body:        #374151;
        --text-muted:       #6b7280;
        --text-faint:       #9ca3af;
        --radius-sm:        8px;
        --radius-md:        12px;
        --radius-lg:        16px;
        --radius-xl:        20px;
        --shadow-xs:        0 1px 3px rgba(0,0,0,0.06), 0 1px 2px rgba(0,0,0,0.04);
        --shadow-sm:        0 4px 12px rgba(0,0,0,0.06);
        --shadow-md:        0 8px 24px rgba(0,0,0,0.08);
    }

    .stApp {
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background: var(--bg) !important;
    }
    div[data-baseweb="select"] > div, input, .stSelectbox div {
        color: var(--text-body) !important;
    }
    ul[role="listbox"] li { color: var(--text-body) !important; }

    /* ═══════════════════════════════════════════
       KEYFRAME ANIMATIONS
       ═══════════════════════════════════════════ */
    @keyframes fadeSlideDown {
        from { opacity: 0; transform: translateY(-10px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes fadeSlideUp {
        from { opacity: 0; transform: translateY(12px); }
        to   { opacity: 1; transform: translateY(0); }
    }
    @keyframes shimmer {
        0%   { background-position: -200% center; }
        100% { background-position: 200% center; }
    }
    @keyframes pulseGlow {
        0%, 100% { box-shadow: 0 0 0 0 rgba(26,86,219,0.12); }
        50%       { box-shadow: 0 0 0 6px rgba(26,86,219,0.04); }
    }
    @keyframes borderFlow {
        0%   { background-position: 0% 50%; }
        50%  { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    @keyframes chipIn {
        from { opacity: 0; transform: scale(0.82) translateY(4px); }
        to   { opacity: 1; transform: scale(1) translateY(0); }
    }
    @keyframes iconBounce {
        0%, 100% { transform: translateY(0); }
        40%       { transform: translateY(-3px); }
        60%       { transform: translateY(-1px); }
    }
    @keyframes livePulse {
        0%, 100% { opacity: 1; transform: scale(1); }
        50%       { opacity: 0.5; transform: scale(0.85); }
    }

    /* PAGE HEADER */
    .fi-header-wrap {
        padding: 28px 36px;
        margin-bottom: 28px;
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 20px;
        animation: fadeSlideDown 0.5s ease forwards;
    }
    .fi-header-left h1 {
        font-size: 2.2rem;
        font-weight: 900;
        color: #1e3a8a;
        letter-spacing: -.04em;
        line-height: 1.1;
        margin: 0;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        -webkit-text-fill-color: #1e3a8a !important;
        padding: 0 !important;
        background: none !important;
    }
    .fi-header-left p {
        font-size: 0.925rem;
        color: var(--ink-500);
        font-weight: 500;
        margin: 0;
        line-height: 1.5;
    }
    .fi-live-badge {
        display: inline-flex;
        align-items: center;
        gap: 8px;
        background: var(--success-light);
        border: 1px solid #a7f3d0;
        border-radius: 40px;
        padding: 8px 18px;
        font-size: 0.8rem;
        font-weight: 700;
        color: #065f46;
        white-space: nowrap;
    }
    .fi-live-dot {
        width: 7px; height: 7px;
        border-radius: 50%;
        background: var(--success);
        display: inline-block;
        animation: livePulse 1.8s ease-in-out infinite;
    }

    /* SECTION LABEL */
    .fi-section-label {
        display: flex;
        align-items: center;
        gap: 10px;
        font-size: 0.7rem;
        font-weight: 800;
        letter-spacing: 2px;
        text-transform: uppercase;
        color: var(--text-muted);
        margin: 28px 0 16px 0;
    }
    .fi-section-label::after {
        content: '';
        flex: 1;
        height: 1px;
        background: var(--border);
    }
    .fi-sub-heading {
        font-size: 0.92rem !important;
        font-weight: 700 !important;
        color: var(--text-heading) !important;
        margin-bottom: 14px !important;
        display: flex;
        align-items: center;
        gap: 8px;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        padding: 0 0 10px 0;
        border-bottom: 1px solid var(--border);
    }

    /* METRIC CARDS */
    .fi-metric-grid {
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 16px;
        margin-bottom: 8px;
    }
    .fi-metric {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: var(--radius-lg);
        padding: 22px 24px;
        position: relative;
        overflow: hidden;
        box-shadow: var(--shadow-xs);
        transition: box-shadow 0.2s ease, transform 0.2s ease;
    }
    .fi-metric:hover { box-shadow: var(--shadow-md); transform: translateY(-2px); }
    .fi-metric-top { display: flex; align-items: center; justify-content: space-between; margin-bottom: 14px; }
    .fi-metric-icon {
        width: 40px; height: 40px;
        border-radius: var(--radius-sm);
        display: flex; align-items: center; justify-content: center;
        font-size: 18px;
        border: 1px solid var(--border);
        background: var(--bg);
    }
    .fi-metric-delta {
        font-size: 0.72rem; font-weight: 700;
        padding: 4px 10px; border-radius: 40px;
        background: var(--border-light); color: var(--text-muted);
    }
    .fi-metric-value {
        font-size: 2rem; font-weight: 800;
        line-height: 1; letter-spacing: -1px;
        color: var(--text-heading);
        font-family: 'Plus Jakarta Sans', sans-serif;
        margin-bottom: 6px;
    }
    .fi-metric-label { font-size: 0.82rem; font-weight: 500; color: var(--text-muted); }
    .fi-metric-bar { position: absolute; bottom: 0; left: 0; width: 100%; height: 3px; }

    /* ALERTS */
    .fi-alert {
        display: flex; align-items: flex-start; gap: 12px;
        background: var(--warning-light);
        border: 1px solid #fde68a;
        border-left: 4px solid var(--warning);
        border-radius: var(--radius-md);
        padding: 14px 20px; margin-bottom: 12px;
        font-size: 0.875rem; font-weight: 500; color: #78350f;
    }
    .fi-alert-ok {
        background: var(--success-light);
        border: 1px solid #6ee7b7;
        border-left: 4px solid var(--success);
        border-radius: var(--radius-md);
        padding: 14px 20px;
        display: flex; align-items: center; gap: 12px;
        font-size: 0.875rem; font-weight: 600; color: #065f46;
    }
    .fi-alert-err {
        background: var(--danger-light);
        border: 1px solid #fca5a5;
        border-left: 4px solid var(--danger);
        border-radius: var(--radius-md);
        padding: 14px 20px;
        display: flex; align-items: center; gap: 12px;
        font-size: 0.875rem; font-weight: 600; color: #991b1b;
        margin-bottom: 16px;
    }
    .fi-info-panel-premium {
        background: var(--primary-light);
        border: 1px solid #bfdbfe;
        border-left: 4px solid var(--primary);
        border-radius: var(--radius-md);
        padding: 20px 24px;
        font-size: 0.875rem; line-height: 1.75;
        color: #1e40af; font-weight: 500;
    }
    .fi-info-panel-premium strong { color: var(--primary); font-weight: 700; }
    .fi-info-panel-premium code {
        background: #dbeafe; padding: 2px 8px;
        border-radius: 6px; font-size: 0.82rem;
        color: #1d4ed8; border: 1px solid #bfdbfe;
    }

    /* TABLES */
    .pro-table-wrap {
        border-radius: var(--radius-lg);
        overflow: auto; border: 1px solid var(--border);
        box-shadow: var(--shadow-xs); margin-bottom: 20px;
        max-height: 520px; background: var(--surface);
    }
    .pro-table { width: 100%; border-collapse: collapse; font-family: 'Plus Jakarta Sans', sans-serif; font-size: 0.85rem; }
    .pro-table-wrap-root .pro-table thead tr    { background: #0694a2; }
    .pro-table-wrap-feedback .pro-table thead tr { background: #3730a3; }
    .pro-table-wrap-ml .pro-table thead tr       { background: #b45309; }
    .pro-table-wrap-risk .pro-table thead tr     { background: #be123c; }
    .pro-table thead tr { background: #1a56db; position: sticky; top: 0; z-index: 10; }
    .pro-table thead th {
        color: #fff !important; font-weight: 700 !important;
        font-size: 0.7rem !important; letter-spacing: 1.2px !important;
        text-transform: uppercase !important; padding: 14px !important;
        text-align: left !important; white-space: nowrap;
    }
    .pro-table tbody tr { border-bottom: 1px solid var(--border-light); transition: background 0.12s; }
    .pro-table tbody tr:last-child { border-bottom: none; }
    .pro-table tbody tr:hover td { background: var(--bg) !important; }
    .pro-table tbody td {
        padding: 12px 14px !important; font-size: 0.83rem !important;
        font-weight: 500 !important; color: var(--text-body) !important;
        vertical-align: middle !important; background: transparent;
    }
    .tbl-badge {
        display: inline-block; padding: 3px 12px;
        border-radius: 40px; font-size: 0.68rem;
        font-weight: 700; letter-spacing: 0.4px; text-transform: uppercase;
    }
    .tbl-badge-green  { background: #d1fae5; color: #065f46; }
    .tbl-badge-red    { background: #fee2e2; color: #991b1b; }
    .tbl-badge-amber  { background: #fef3c7; color: #92400e; }
    .tbl-badge-blue   { background: #dbeafe; color: #1e40af; }
    .tbl-badge-gray   { background: var(--border-light); color: var(--text-muted); }
    .score-pill { display: inline-flex; align-items: center; gap: 6px; font-weight: 700; font-size: 0.83rem; }
    .score-pill.high { color: var(--success); }
    .score-pill.mid  { color: var(--warning); }
    .score-pill.low  { color: var(--danger);  }

    /* STREAMLIT OVERRIDES */
    .stSelectbox label, .stDateInput label, .stTextInput label {
        font-size: 0.8rem !important; font-weight: 700 !important;
        color: var(--text-heading) !important; letter-spacing: 0.3px;
    }
    .stSelectbox > div > div, .stTextInput input, .stDateInput input {
        border-radius: var(--radius-sm) !important;
        border: 1px solid var(--border) !important;
        font-size: 0.875rem !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        background: var(--surface) !important;
    }
    .main .stButton > button {
        border-radius: 40px !important; font-weight: 700 !important;
        background: var(--primary) !important; color: white !important;
        border: none !important; padding: 8px 24px !important;
        font-size: 0.875rem !important;
    }
    .main .stButton > button:hover { background: #1447b8 !important; }
    hr { border: none !important; border-top: 1px solid var(--border) !important; margin: 24px 0 !important; }
    .main .block-container { padding-top: 1.5rem !important; padding-bottom: 2.5rem !important; }

    /* ═══════════════════════════════════════════════════════
       SECTION 1 — DATA SOURCE  (enhanced)
       ═══════════════════════════════════════════════════════ */

    div[data-testid="stRadio"] {
        background: #ffffff !important;
        border: 1.5px solid #e2e8f5 !important;
        border-radius: 18px !important;
        padding: 0 !important;
        box-shadow:
            0 2px 8px rgba(17,24,39,0.05),
            0 0 0 0 rgba(26,86,219,0) !important;
        overflow: hidden !important;
        margin-bottom: 16px !important;
        animation: fadeSlideDown 0.45s cubic-bezier(.22,.68,0,1.2) forwards;
        transition: box-shadow 0.3s ease, border-color 0.3s ease !important;
    }
    div[data-testid="stRadio"]:hover {
        box-shadow:
            0 6px 20px rgba(26,86,219,0.08),
            0 2px 8px rgba(17,24,39,0.05) !important;
        border-color: #c7d7f8 !important;
    }
    /* Hide the default radio label */
    div[data-testid="stRadio"] > label { display: none !important; }

    /* Radio options container */
    div[data-testid="stRadio"] > div {
        display: flex !important;
        flex-direction: row !important;
        gap: 12px !important;
        padding: 18px 22px 20px 22px !important;
        flex-wrap: wrap;
        background: linear-gradient(135deg, #fafbff 0%, #ffffff 100%) !important;
    }

    /* Each radio option */
    div[data-testid="stRadio"] > div > label {
        display: inline-flex !important;
        align-items: center !important;
        gap: 10px !important;
        padding: 11px 22px !important;
        border-radius: 12px !important;
        border: 1.5px solid #e4e8f0 !important;
        background: #f8f9fc !important;
        cursor: pointer !important;
        transition: all 0.22s cubic-bezier(.22,.68,0,1.2) !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        font-size: 0.875rem !important;
        font-weight: 600 !important;
        color: #6b7280 !important;
        min-width: 200px !important;
        position: relative !important;
        overflow: hidden !important;
    }
    div[data-testid="stRadio"] > div > label::before {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(120deg, transparent 30%, rgba(255,255,255,0.6) 50%, transparent 70%);
        background-size: 200% 100%;
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    div[data-testid="stRadio"] > div > label:hover::before { opacity: 1; animation: shimmer 0.7s ease; }
    div[data-testid="stRadio"] > div > label:hover {
        border-color: #93aef5 !important;
        background: linear-gradient(135deg, #f0f5ff 0%, #e8f0ff 100%) !important;
        color: #1a56db !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 18px rgba(26,86,219,0.12) !important;
    }
    div[data-testid="stRadio"] > div > label[data-checked="true"],
    div[data-testid="stRadio"] > div > label:has(input:checked) {
        border-color: #1a56db !important;
        background: linear-gradient(135deg, #ebf0fd 0%, #dde8ff 100%) !important;
        color: #1a56db !important;
        box-shadow:
            0 6px 20px rgba(26,86,219,0.18),
            inset 0 1px 0 rgba(255,255,255,0.7) !important;
        animation: pulseGlow 2.5s ease-in-out infinite;
    }
    div[data-testid="stRadio"] > div > label > div:first-child { display: none !important; }
    div[data-testid="stRadio"] > div > label > div:last-child p {
        font-size: 0.875rem !important;
        font-weight: 600 !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        margin: 0 !important;
    }

    /* DATA SOURCE card header */
    div[data-testid="stRadio"]::before {
        content: '📂  DATA SOURCE';
        display: flex;
        align-items: center;
        padding: 14px 22px 13px 22px;
        font-size: 0.68rem;
        font-weight: 800;
        letter-spacing: 2px;
        color: #6b7280;
        border-bottom: 1px solid #f0f3f8;
        background: linear-gradient(90deg, #f4f7ff 0%, #ffffff 100%);
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* ═══════════════════════════════════════════════════════
       SECTION 2 — CONTROL PANEL  (enhanced)
       ═══════════════════════════════════════════════════════ */

    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stSelectbox"]) {
        background: linear-gradient(135deg, #fafbff 0%, #ffffff 100%) !important;
        border: 1.5px solid #e2e8f5 !important;
        border-radius: 0 0 18px 18px !important;
        padding: 20px 24px 22px 24px !important;
        box-shadow: 0 4px 16px rgba(26,86,219,0.05) !important;
        margin-bottom: 16px;
        margin-top: 0;
        animation: fadeSlideUp 0.5s 0.1s cubic-bezier(.22,.68,0,1.2) both;
        transition: box-shadow 0.3s ease, border-color 0.3s ease !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stSelectbox"]):hover {
        box-shadow: 0 8px 28px rgba(26,86,219,0.09) !important;
        border-color: #c7d7f8 !important;
    }

    /* selectbox inside control panel */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stSelectbox"]) .stSelectbox > div > div {
        border: 1.5px solid #e2e8f5 !important;
        border-radius: 12px !important;
        background: #f7f9ff !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease, background 0.2s ease !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stSelectbox"]) .stSelectbox > div > div:hover {
        border-color: #93aef5 !important;
        background: #f0f5ff !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stSelectbox"]) .stSelectbox > div > div:focus-within {
        border-color: #1a56db !important;
        box-shadow: 0 0 0 3px rgba(26,86,219,0.12) !important;
        background: #ffffff !important;
    }

    /* date input inside control panel */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stSelectbox"]) .stDateInput > div > div input {
        border: 1.5px solid #e2e8f5 !important;
        border-radius: 12px !important;
        background: #f7f9ff !important;
        padding: 10px 14px !important;
        transition: border-color 0.2s ease, box-shadow 0.2s ease !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stSelectbox"]) .stDateInput > div > div input:focus {
        border-color: #1a56db !important;
        box-shadow: 0 0 0 3px rgba(26,86,219,0.12) !important;
        background: #ffffff !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stSelectbox"]) .stSelectbox > label,
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stSelectbox"]) .stDateInput > label {
        display: none !important;
    }

    /* ═══════════════════════════════════════════════════════
       SECTION 3 — SMART FILTERS  (enhanced)
       ═══════════════════════════════════════════════════════ */

    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stCheckbox"]) {
        background: linear-gradient(135deg, #fffdf7 0%, #ffffff 100%) !important;
        border: 1.5px solid #e2e8f5 !important;
        border-bottom: none !important;
        border-radius: 0 !important;
        padding: 18px 22px 14px 22px !important;
        box-shadow: none !important;
        margin-bottom: 0;
        margin-top: 0;
        animation: fadeSlideUp 0.5s 0.2s cubic-bezier(.22,.68,0,1.2) both;
    }

    /* Individual checkbox cards */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stCheckbox"]) .stCheckbox {
        background: #f8f9fc !important;
        border: 1.5px solid #e4e8f0 !important;
        border-radius: 12px !important;
        padding: 11px 16px !important;
        margin-bottom: 0 !important;
        transition: all 0.22s cubic-bezier(.22,.68,0,1.2) !important;
        cursor: pointer;
        position: relative;
        overflow: hidden;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stCheckbox"]) .stCheckbox::after {
        content: '';
        position: absolute;
        inset: 0;
        background: linear-gradient(120deg, transparent 30%, rgba(255,255,255,0.5) 50%, transparent 70%);
        background-size: 200% 100%;
        opacity: 0;
        transition: opacity 0.3s;
        pointer-events: none;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stCheckbox"]) .stCheckbox:hover::after {
        opacity: 1; animation: shimmer 0.6s ease;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stCheckbox"]) .stCheckbox:hover {
        border-color: #c5d3f0 !important;
        box-shadow: 0 5px 16px rgba(0,0,0,0.07) !important;
        transform: translateY(-2px) !important;
        background: #f3f6ff !important;
    }

    /* Checked states — per nth-child */
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stCheckbox"]) > div:nth-child(1) .stCheckbox:has(input:checked) {
        border-color: #f87171 !important;
        background: linear-gradient(135deg, #fff5f5 0%, #fee2e2 100%) !important;
        box-shadow: 0 0 0 3px rgba(224,36,36,0.08), 0 4px 14px rgba(224,36,36,0.10) !important;
        transform: translateY(-1px) !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stCheckbox"]) > div:nth-child(2) .stCheckbox:has(input:checked) {
        border-color: #fbbf24 !important;
        background: linear-gradient(135deg, #fffdf0 0%, #fef3c7 100%) !important;
        box-shadow: 0 0 0 3px rgba(194,120,3,0.08), 0 4px 14px rgba(194,120,3,0.10) !important;
        transform: translateY(-1px) !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stCheckbox"]) > div:nth-child(3) .stCheckbox:has(input:checked) {
        border-color: #9ca3af !important;
        background: linear-gradient(135deg, #f9fafb 0%, #f3f4f6 100%) !important;
        box-shadow: 0 0 0 3px rgba(55,65,81,0.07), 0 4px 14px rgba(55,65,81,0.08) !important;
        transform: translateY(-1px) !important;
    }
    div[data-testid="stHorizontalBlock"]:has(div[data-testid="stCheckbox"]) .stCheckbox label {
        font-size: 0.82rem !important;
        font-weight: 600 !important;
        color: #374151 !important;
        font-family: 'Plus Jakarta Sans', sans-serif !important;
        cursor: pointer !important;
    }

    /* cp-field-label */
    .cp-field-label {
        font-size: 0.7rem; font-weight: 800;
        letter-spacing: 0.8px; text-transform: uppercase;
        color: #6b7280; margin-bottom: 6px;
        display: flex; align-items: center; gap: 5px;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }

    /* Active chips strip */
    .sf-active-strip {
        display: flex; gap: 8px; flex-wrap: wrap;
        min-height: 28px; align-items: center;
        margin-top: 14px; padding-top: 14px;
        border-top: 1px solid #f0f3f8;
    }
    .sf-active-chip {
        display: inline-flex; align-items: center; gap: 5px;
        padding: 5px 13px 5px 10px; border-radius: 40px;
        font-size: 0.72rem; font-weight: 700;
        animation: chipIn 0.25s cubic-bezier(.22,.68,0,1.2) forwards;
        transition: transform 0.18s ease, box-shadow 0.18s ease;
    }
    .sf-active-chip:hover {
        transform: translateY(-1px);
        box-shadow: 0 4px 12px rgba(0,0,0,0.10);
    }
    .sf-active-chip.blue  { background: linear-gradient(135deg, #ebf0fd 0%, #dde8ff 100%); color: #1a56db; border: 1px solid #bfdbfe; }
    .sf-active-chip.red   { background: linear-gradient(135deg, #fee2e2 0%, #fecaca 100%); color: #991b1b; border: 1px solid #fca5a5; }
    .sf-active-chip.amber { background: linear-gradient(135deg, #fef3c7 0%, #fde68a 100%); color: #92400e; border: 1px solid #fcd34d; }
    .sf-active-chip.dark  { background: linear-gradient(135deg, #f3f4f6 0%, #e5e7eb 100%); color: #374151; border: 1px solid #d1d5db; }
    .sf-chip-dot { width: 5px; height: 5px; border-radius: 50%; flex-shrink: 0; }
    .sf-active-chip.blue  .sf-chip-dot { background: #1a56db; }
    .sf-active-chip.red   .sf-chip-dot { background: #e02424; }
    .sf-active-chip.amber .sf-chip-dot { background: #c27803; }
    .sf-active-chip.dark  .sf-chip-dot { background: #374151; }

    /* Shared card header style used by both Control Panel & Smart Filters */
    .section-card-header {
        background: linear-gradient(90deg, #f4f7ff 0%, #fafbff 60%, #ffffff 100%);
        border: 1.5px solid #e2e8f5;
        border-bottom: 1px solid #edf0f8;
        border-radius: 18px 18px 0 0;
        padding: 14px 22px 13px 22px;
        display: flex; align-items: center; gap: 10px;
        margin-bottom: 0;
        box-shadow: 0 2px 8px rgba(26,86,219,0.04);
        position: relative; z-index: 1;
        transition: background 0.3s ease;
    }
    .section-card-header-icon {
        width: 30px; height: 30px; border-radius: 9px;
        display: flex; align-items: center; justify-content: center;
        font-size: 14px; flex-shrink: 0;
        transition: transform 0.3s ease;
    }
    .section-card-header:hover .section-card-header-icon {
        animation: iconBounce 0.6s ease;
    }
    .section-card-header-icon.teal  { background: linear-gradient(135deg, #ccfbf1 0%, #a7f3d0 100%); box-shadow: 0 2px 8px rgba(14,159,110,0.15); }
    .section-card-header-icon.amber { background: linear-gradient(135deg, #fef9c3 0%, #fef08a 100%); box-shadow: 0 2px 8px rgba(194,120,3,0.12); }
    .section-card-header-title {
        font-size: 0.68rem; font-weight: 800;
        letter-spacing: 2px; text-transform: uppercase;
        color: #6b7280; flex: 1;
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    .section-card-header-badge {
        font-size: 0.63rem; font-weight: 700;
        padding: 3px 11px; border-radius: 40px;
        background: linear-gradient(135deg, #f0f3f8 0%, #e8ecf4 100%);
        color: #9ca3af;
        border: 1px solid #e4e8f0;
        letter-spacing: 0.3px;
    }

    /* Smart Filters bottom chip strip container */
    .sf-chips-bottom {
        background: linear-gradient(135deg, #fafbff 0%, #ffffff 100%);
        border: 1.5px solid #e2e8f5;
        border-top: none;
        border-radius: 0 0 18px 18px;
        padding: 0 22px 16px 22px;
        display: flex; gap: 8px; flex-wrap: wrap;
        align-items: center;
        margin-bottom: 16px;
        box-shadow: 0 6px 20px rgba(26,86,219,0.05);
        transition: box-shadow 0.3s ease, border-color 0.3s ease;
    }
    .sf-chips-bottom:hover {
        box-shadow: 0 8px 28px rgba(26,86,219,0.08);
        border-color: #c7d7f8;
    }

    </style>
    """, unsafe_allow_html=True)

    run_query = st.session_state.run_query

    # ── HELPER: PRO TABLE ──
    def pro_table(df_in, badge_cols=None, score_cols=None, max_rows=None, table_type="default"):
        badge_cols = badge_cols or {}
        score_cols = score_cols or []
        if max_rows is not None and len(df_in) > max_rows:
            df_display = df_in.head(max_rows).copy()
            st.caption(f"✨ Showing top {max_rows} of {len(df_in)} records")
        else:
            df_display = df_in.copy()

        def badge_cell(val, col):
            mapping = badge_cols.get(col, {}).get("map", {})
            cls = mapping.get(str(val).upper(), "tbl-badge-gray")
            return f'<span class="tbl-badge {cls}">{val}</span>'

        def score_cell(val):
            try:
                v = float(val)
                cls = "high" if v >= 4 else ("mid" if v >= 3 else "low")
                star = "⭐" if v >= 4 else ("🟡" if v >= 3 else "🔴")
                return f'<span class="score-pill {cls}">{star} {val}</span>'
            except Exception:
                return str(val)

        rows_html = ""
        for _, row in df_display.iterrows():
            cells = ""
            for col in df_display.columns:
                val = row[col]
                if col in badge_cols:
                    cells += f"<td>{badge_cell(val, col)}</td>"
                elif col in score_cols:
                    cells += f"<td>{score_cell(val)}</td>"
                else:
                    cells += f"<td>{val}</td>"
            rows_html += f"<tr>{cells}</tr>"

        headers = "".join(f"<th>{c}</th>" for c in df_display.columns)
        wrapper_class = {
            "root":     "pro-table-wrap pro-table-wrap-root",
            "feedback": "pro-table-wrap pro-table-wrap-feedback",
            "ml":       "pro-table-wrap pro-table-wrap-ml",
            "risk":     "pro-table-wrap pro-table-wrap-risk",
        }.get(table_type, "pro-table-wrap")

        st.markdown(f"""
        <div class="{wrapper_class}">
          <table class="pro-table">
            <thead><tr>{headers}</tr></thead>
            <tbody>{rows_html}</tbody>
          </table>
        </div>""", unsafe_allow_html=True)

    STATUS_BADGE_MAP = {
        "COMPLETED":   "tbl-badge-green",
        "DROPPED":     "tbl-badge-red",
        "IN PROGRESS": "tbl-badge-blue",
    }

    # ── PAGE HEADER ──
    st.markdown("""
    <div class="fi-header-wrap">
      <div class="fi-header-left">
        <h1>🛰️ Feedback Intelligence Center</h1>
        <p>🚀 Real-time sentiment analysis · Root cause discovery · ML-powered alerts</p>
      </div>
      <div class="fi-live-badge">
        <span class="fi-live-dot"></span>Live · Databricks Connected
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ════════════════════════════════════════════════════════
    # 1️⃣  DATA SOURCE
    # ════════════════════════════════════════════════════════

    st.markdown("""
    <style>
    div[data-testid="stRadio"] {
        background: #ffffff !important;
        border: 1.5px solid #e2e8f5 !important;
        border-radius: 18px !important;
        padding: 0 !important;
        box-shadow: 0 2px 8px rgba(17,24,39,0.05) !important;
        overflow: hidden !important;
        margin-bottom: 16px !important;
    }
    div[data-testid="stRadio"]::before {
        content: '📂  DATA SOURCE';
        display: flex;
        align-items: center;
        padding: 14px 22px 13px 22px;
        font-size: 0.68rem;
        font-weight: 800;
        letter-spacing: 2px;
        color: #6b7280;
        border-bottom: 1px solid #edf0f8;
        background: linear-gradient(90deg, #f4f7ff 0%, #fafbff 60%, #ffffff 100%);
        font-family: 'Plus Jakarta Sans', sans-serif;
    }
    </style>
    """, unsafe_allow_html=True)

    data_source = st.radio(
        "Select Feedback Source",
        ["📊 Historical (Training Data)", "🆕 Live User Feedback"],
        horizontal=True,
        label_visibility="collapsed",
        key="fi_ds_radio"
    )
    if data_source == "📊 Historical (Training Data)":
        base_table   = "training_project.silver_performance_feedback"
        training_col = "training_id"
    else:
        base_table   = "training_project.silver_feedback"
        training_col = "training_program_name"

    # ════════════════════════════════════════════════════════
    # 2️⃣  CONTROL PANEL
    # ════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-card-header">
      <div class="section-card-header-icon teal">🧭</div>
      <span class="section-card-header-title">Control Panel</span>
      <span class="section-card-header-badge">Filters</span>
    </div>
    """, unsafe_allow_html=True)

    col1, col2 = st.columns([1, 1])
    with col1:
        st.markdown('<div class="cp-field-label">🎓 &nbsp;Training Program</div>', unsafe_allow_html=True)
        training_filter = st.selectbox(
            "Training Program",
            ["All"] + list(
                run_query(f"SELECT DISTINCT {training_col} FROM {base_table}")[training_col]
            ),
            label_visibility="collapsed",
            key="fi_training_select"
        )
    with col2:
        st.markdown('<div class="cp-field-label">📅 &nbsp;Date Range</div>', unsafe_allow_html=True)
        date_filter = st.date_input(
            "Date Range", [],
            label_visibility="collapsed",
            key="fi_date_input"
        )

    # ════════════════════════════════════════════════════════
    # 3️⃣  SMART FILTERS
    # ════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-card-header" style="margin-top:16px;">
      <div class="section-card-header-icon amber">⚙️</div>
      <span class="section-card-header-title">Smart Filters</span>
      <span class="section-card-header-badge">Toggle to filter</span>
    </div>
    """, unsafe_allow_html=True)

    cb1, cb2, cb3 = st.columns(3)
    with cb1:
        show_negative = st.checkbox("🔴 Negative Feedback", key="fi_cb_neg")
    with cb2:
        low_satisfaction = st.checkbox("🟡 Low Satisfaction (<3)", key="fi_cb_low")
    with cb3:
        failed_training = st.checkbox("⚫ Failed / Dropped Trainings", key="fi_cb_fail")

    chips_html = '<div class="sf-chips-bottom">'
    chips_html += f'<span class="sf-active-chip blue"><span class="sf-chip-dot"></span>Program: {training_filter}</span>'
    if show_negative:
        chips_html += '<span class="sf-active-chip red"><span class="sf-chip-dot"></span>Negative Feedback ON</span>'
    if low_satisfaction:
        chips_html += '<span class="sf-active-chip amber"><span class="sf-chip-dot"></span>Low Satisfaction ON</span>'
    if failed_training:
        chips_html += '<span class="sf-active-chip dark"><span class="sf-chip-dot"></span>Dropped Trainings ON</span>'
    chips_html += '</div>'
    st.markdown(chips_html, unsafe_allow_html=True)

    # ════════════════════════════════════════════════════════
    # Everything below is UNCHANGED from original
    # ════════════════════════════════════════════════════════

    # ── LOAD DATA ──
    query = f"SELECT * FROM {base_table} WHERE 1=1"
    if training_filter != "All":
        query += f" AND {training_col} = '{training_filter}'"
    df = run_query(query)

    # ── APPLY FILTERS ──
    if show_negative:
        df = df[df["satisfaction_score"] < 3]
    if low_satisfaction:
        df = df[df["satisfaction_score"] < 3]
    if failed_training:
        df = df[df["completion_status"] == "DROPPED"]

    # ── LIVE METRICS ──
    st.markdown('<div class="fi-section-label"><span class="emoji">📊</span> Live Metrics</div>', unsafe_allow_html=True)
    avg_sat   = round(df["satisfaction_score"].mean(), 2) if len(df) > 0 else 0
    total_fb  = len(df)
    alerts    = len(df[df["satisfaction_score"] < 3]) if len(df) > 0 else 0
    alert_pct = round((alerts / total_fb) * 100, 1) if total_fb > 0 else 0
    sat_color = "#0e9f6e" if avg_sat >= 4 else ("#c27803" if avg_sat >= 3 else "#e02424")

    st.markdown(f"""
    <div class="fi-metric-grid">
      <div class="fi-metric">
        <div class="fi-metric-top"><div class="fi-metric-icon">⭐</div><div class="fi-metric-delta">/ 5.0</div></div>
        <div class="fi-metric-value" style="color:{sat_color};">{avg_sat}</div>
        <div class="fi-metric-label">Avg Satisfaction Score</div>
        <div class="fi-metric-bar" style="background:linear-gradient(90deg,#1a56db,#60a5fa);"></div>
      </div>
      <div class="fi-metric">
        <div class="fi-metric-top"><div class="fi-metric-icon">💬</div><div class="fi-metric-delta">Entries</div></div>
        <div class="fi-metric-value" style="color:#0e9f6e;">{total_fb:,}</div>
        <div class="fi-metric-label">Total Feedback Records</div>
        <div class="fi-metric-bar" style="background:linear-gradient(90deg,#0e9f6e,#31c48d);"></div>
      </div>
      <div class="fi-metric">
        <div class="fi-metric-top"><div class="fi-metric-icon">🚨</div><div class="fi-metric-delta">{alert_pct}%</div></div>
        <div class="fi-metric-value" style="color:#e02424;">{alerts:,}</div>
        <div class="fi-metric-label">Negative Alerts Triggered</div>
        <div class="fi-metric-bar" style="background:linear-gradient(90deg,#e02424,#f87171);"></div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ── AI INSIGHTS ──
    st.markdown('<div class="fi-section-label"><span class="emoji">🧠</span> AI Insights Engine</div>', unsafe_allow_html=True)
    insights = []
    if len(df) > 0:
        neg_pct = (len(df[df["satisfaction_score"] < 3]) / len(df)) * 100
        if neg_pct > 30:
            insights.append(f"⚠️ <strong>{round(neg_pct,1)}% negative sentiment</strong> detected — immediate review recommended.")
        if df["satisfaction_score"].mean() < 3:
            insights.append("⚠️ <strong>Overall satisfaction is critically low</strong> — training effectiveness at risk.")
        if data_source == "🆕 Live User Feedback" and "skill_improvement" in df.columns:
            low_skill = df[df["skill_improvement"] == "LOW"]
            if len(low_skill) > len(df) * 0.3:
                insights.append("⚠️ <strong>Skill improvement rated LOW</strong> for >30% of participants.")
    if insights:
        for ins in insights:
            st.markdown(f'<div class="fi-alert"><div>⚠️</div><div>{ins}</div></div>', unsafe_allow_html=True)
    else:
        st.markdown('<div class="fi-alert-ok"><span style="font-size:1.1rem;">✅</span> No critical alerts. Feedback sentiment within healthy thresholds.</div>', unsafe_allow_html=True)

    # ── ROOT CAUSE ANALYSIS ──
    st.markdown('<div class="fi-section-label"><span class="emoji">📊</span> Root Cause Analysis</div>', unsafe_allow_html=True)
    col1, col2 = st.columns(2)
    with col1:
        st.markdown('<div class="fi-sub-heading">📉 Satisfaction by Completion Status</div>', unsafe_allow_html=True)
        ca = df.groupby("completion_status")["satisfaction_score"].mean().reset_index()
        ca.columns = ["Completion Status", "Avg Score"]
        ca["Avg Score"] = ca["Avg Score"].round(2)
        ca = ca.sort_values("Avg Score", ascending=False).reset_index(drop=True)
        pro_table(ca, badge_cols={"Completion Status": {"map": STATUS_BADGE_MAP}}, score_cols=["Avg Score"], table_type="root")
    with col2:
        if data_source == "🆕 Live User Feedback" and "recommendation" in df.columns:
            st.markdown('<div class="fi-sub-heading">👍 Recommendation Breakdown</div>', unsafe_allow_html=True)
            rec = df.groupby("recommendation").size().reset_index(name="Count")
            rec.columns = ["Recommendation", "Count"]
            pro_table(rec, table_type="root")
        else:
            st.markdown('<div class="fi-sub-heading">📋 Completion Status Distribution</div>', unsafe_allow_html=True)
            sc = df.groupby("completion_status").size().reset_index(name="Count")
            sc.columns = ["Status", "Count"]
            pro_table(sc, badge_cols={"Status": {"map": STATUS_BADGE_MAP}}, table_type="root")

    # ── FEEDBACK EXPLORER ──
    st.markdown('<div class="fi-section-label"><span class="emoji">💬</span> Feedback Explorer</div>', unsafe_allow_html=True)
    search_col, _ = st.columns([2, 1])
    with search_col:
        search = st.text_input("🔍 Search Comments", placeholder="e.g. 'too difficult', 'excellent trainer'…")
    if search:
        df = df[df["feedback_comments"].str.contains(search, case=False, na=False)]

    if data_source == "📊 Historical (Training Data)":
        display_cols = ["employee_id", "training_id", "satisfaction_score", "completion_status", "feedback_comments"]
    else:
        display_cols = ["employee_id", "training_program_name", "completion_status", "satisfaction_score", "skill_improvement", "recommendation", "feedback_comments"]
    existing_cols = [c for c in display_cols if c in df.columns]
    disp_df = df[existing_cols].reset_index(drop=True)
    pro_table(disp_df, badge_cols={"completion_status": {"map": STATUS_BADGE_MAP}}, score_cols=["satisfaction_score"], max_rows=12, table_type="feedback")

    # ── ML IMPACT PANEL ──
    st.markdown('<div class="fi-section-label"><span class="emoji">🤖</span> ML Impact Analysis</div>', unsafe_allow_html=True)
    if "prediction" in df.columns:
        st.markdown('<div class="fi-sub-heading">🔮 AI Prediction Scores</div>', unsafe_allow_html=True)
        pred_cols = ["employee_id", "prediction", "confidence_score"]
        existing_pred = [c for c in pred_cols if c in df.columns]
        pro_table(df[existing_pred].reset_index(drop=True), max_rows=12, table_type="ml")

    st.markdown("""
    <div class="fi-info-panel-premium">
      <strong>✨ How Feedback Powers ML</strong><br><br>
      The <code>satisfaction_score</code> is a primary feature in the training effectiveness model.<br>
      <strong>📉 Low satisfaction → lower prediction accuracy</strong> &nbsp;·&nbsp;
      <strong>📈 High satisfaction → higher effectiveness prediction</strong><br><br>
      🚀 Healthy feedback rates directly improve model reliability and business outcomes.
    </div>
    """, unsafe_allow_html=True)

    # ── ALERT SYSTEM ──
    st.markdown('<div class="fi-section-label"><span class="emoji">🚨</span> Risk Alerts</div>', unsafe_allow_html=True)
    try:
        risk_df = run_query("SELECT * FROM training_project.gold_high_risk_training")
        high_risk = risk_df[risk_df["risk_level"] == "HIGH"]
        if len(high_risk) > 0:
            st.markdown(f'<div class="fi-alert-err"><span style="font-size:1.1rem;">🔴</span> <strong>{len(high_risk)} High-Risk Training(s) Detected</strong> — Immediate action required.</div>', unsafe_allow_html=True)
            pro_table(high_risk.reset_index(drop=True), max_rows=12, table_type="risk")
        else:
            st.markdown('<div class="fi-alert-ok"><span style="font-size:1.1rem;">✅</span> <strong>All Clear</strong> — No high-risk trainings detected.</div>', unsafe_allow_html=True)
    except Exception:
        st.markdown("""
        <div class="fi-info-panel-premium" style="background:#f8f9fc;border-color:#e4e8f0;border-left-color:#6b7280;color:#374151;">
          ℹ️ <strong>Risk Analysis Unavailable</strong> — The gold_high_risk_training table is not accessible.
        </div>
        """, unsafe_allow_html=True)
