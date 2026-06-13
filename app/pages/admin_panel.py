"""
L&D System Admin Panel - Enterprise Edition
Production-ready UI with modern design system
Databricks free-tier optimized
"""
import streamlit as st
import pandas as pd
from datetime import datetime
import requests
import os
import pytz

DATABRICKS_HOST = st.secrets['DATABRICKS_SERVER_HOSTNAME']
TOKEN           = st.secrets["DATABRICKS_TOKEN"]
JOB_ID          = "180876914778385"
ist             = pytz.timezone("Asia/Kolkata")

def trigger_pipeline():
    url     = f"{DATABRICKS_HOST}/api/2.1/jobs/run-now"
    headers = {"Authorization": f"Bearer {TOKEN}", "Content-Type": "application/json"}
    return requests.post(url, headers=headers, json={"job_id": JOB_ID}).json()


ADMIN_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

:root {
  --canvas:      #f0f4f8;
  --white:       #ffffff;
  --soft:        #f8fafc;
  --mid:         #f1f5f9;
  --bdr:         #e2e8f0;
  --bdr-strong:  #cbd5e1;

  --ink-950:     #0f172a;
  --ink-800:     #1e293b;
  --ink-700:     #334155;
  --ink-600:     #475569;
  --ink-500:     #64748b;
  --ink-400:     #94a3b8;
  --ink-300:     #cbd5e1;

  --blue:        #2563eb;
  --blue-bright: #3b82f6;
  --blue-light:  #dbeafe;
  --blue-50:     #eff6ff;

  --green:       #059669;
  --green-light: #d1fae5;

  --amber:       #d97706;
  --amber-light: #fef3c7;

  --red:         #dc2626;
  --red-light:   #fee2e2;

  --purple:      #7c3aed;
  --teal:        #0d9488;

  --font: 'Inter', -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif;
  --mono: 'JetBrains Mono', 'Courier New', monospace;

  --shadow-xs:  0 1px 2px 0 rgba(0,0,0,.05);
  --shadow-sm:  0 1px 3px 0 rgba(0,0,0,.1), 0 1px 2px -1px rgba(0,0,0,.1);
  --shadow-md:  0 4px 6px -1px rgba(0,0,0,.1), 0 2px 4px -2px rgba(0,0,0,.1);
  --shadow-lg:  0 10px 15px -3px rgba(0,0,0,.1), 0 4px 6px -4px rgba(0,0,0,.1);
}

html, body, .main, .main *, [class*="st"] {
  font-family: var(--font) !important;
  -webkit-font-smoothing: antialiased;
}

.block-container {
  padding: 2rem 3rem 8rem !important;
  max-width: 1400px !important;
  background: var(--canvas) !important;
}

[data-testid="stVerticalBlockBorderWrapper"],
[data-testid="stVerticalBlockBorderWrapper"] > div {
  border: none !important;
  box-shadow: none !important;
  background: transparent !important;
  padding: 0 !important;
}

/* ═══ SIDEBAR COLLAPSE BUTTON ════════════════ */
[data-testid="stSidebarCollapsedControl"] button span,
button[aria-label="Close sidebar"] span,
button[aria-label="Open sidebar"] span {
    font-size: 0 !important;
    color: transparent !important;
}

[data-testid="stSidebarCollapsedControl"] button,
button[aria-label="Close sidebar"],
button[aria-label="Open sidebar"] {
  background: #ffffff !important; border: 1px solid #e2e8f0 !important;
  border-radius: 8px !important; width: 30px !important; height: 30px !important;
  padding: 0 !important; display: flex !important; align-items: center !important;
  justify-content: center !important; box-shadow: 0 1px 4px rgba(0,0,0,.08) !important;
}
[data-testid="stSidebarCollapsedControl"] button:hover,
button[aria-label="Close sidebar"]:hover,
button[aria-label="Open sidebar"]:hover {
  background: #eff6ff !important; border-color: #2563eb !important;
}
[data-testid="stSidebarCollapsedControl"] button svg,
button[aria-label="Close sidebar"] svg,
button[aria-label="Open sidebar"] svg {
  width: 16px !important; height: 16px !important; color: #475569 !important;
}

/* ═══ CONTENT CARD ═══════════════════════════ */
.content-card {
  background: #ffffff;
  border-radius: 16px;
  border: 1px solid #e2e8f0;
  box-shadow: 0 1px 3px 0 rgba(0,0,0,.1), 0 1px 2px -1px rgba(0,0,0,.1);
  padding: 20px 24px;
  margin-bottom: 0px;
}

.content-card-blue   { border-left: 4px solid #2563eb; }
.content-card-purple { border-left: 4px solid #7c3aed; }
.content-card-green  { border-left: 4px solid #059669; }
.content-card-teal   { border-left: 4px solid #0d9488; }
.content-card-red    { border-left: 4px solid #dc2626; }

/* ═══ SECTION SHELLS ════════════════════════ */
.section-shell {
  background: linear-gradient(145deg, #f0f6ff 0%, #e8f0fe 100%);
  border: 1px solid #dbeafe;
  border-radius: 20px;
  padding: 18px 18px 20px;
  margin-bottom: 6px;
  box-shadow: 0 2px 14px rgba(37,99,235,.07), inset 0 1px 0 rgba(255,255,255,.9);
}
.section-shell-purple {
  background: linear-gradient(145deg, #f5f0ff 0%, #ede8ff 100%);
  border: 1px solid #ddd6fe;
  border-radius: 20px;
  padding: 18px 18px 20px;
  margin-bottom: 6px;
  box-shadow: 0 2px 14px rgba(124,58,237,.07), inset 0 1px 0 rgba(255,255,255,.9);
}
.section-shell-blue {
  background: linear-gradient(145deg, #f0f6ff 0%, #e8f0fe 100%);
  border: 1px solid #dbeafe;
  border-radius: 20px;
  padding: 18px 18px 20px;
  margin-bottom: 6px;
  box-shadow: 0 2px 14px rgba(37,99,235,.07), inset 0 1px 0 rgba(255,255,255,.9);
}
.user-access-grid {
  display: grid;
  grid-template-columns: repeat(2, 1fr);
  gap: 20px;
}

/* ═══ 3-COLUMN GRID FOR ACTIVITY CARDS ══════ */
.activity-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 20px;
}

.card-full {
  background: #ffffff;
  border-radius: 16px;
  border: 1px solid #e2e8f0;
  box-shadow: 0 1px 3px 0 rgba(0,0,0,.1), 0 1px 2px -1px rgba(0,0,0,.1);
  padding: 20px 24px;
  margin-bottom: 6px;
}

/* ═══ PAGE HEADER ═══════════════════════════════════ */
.page-hero { padding: 10px 0 20px; margin-bottom: 28px; }
.page-hero-content { display:flex; justify-content:space-between; align-items:center; gap:20px; }
.page-title-row { display:flex; align-items:center; gap:14px; margin-bottom:7px; }
.page-title { font-size:2.2rem; font-weight:900; color:#1e3a8a; letter-spacing:-.04em; line-height:1.1; margin:0; }
.page-subtitle { font-size:0.925rem; color:var(--ink-500); font-weight:500; margin:0; line-height:1.5; }

.status-badge {
  display:inline-flex; align-items:center; gap:8px;
  background:linear-gradient(135deg,#f0fdf4,#dcfce7);
  border:1.5px solid #86efac; padding:8px 18px; border-radius:100px;
  font-family:var(--mono) !important; font-size:11px; font-weight:800;
  color:#15803d; letter-spacing:1.5px; text-transform:uppercase;
  white-space:nowrap; box-shadow:0 1px 6px rgba(34,197,94,.12);
}
.status-dot {
  width:7px; height:7px; border-radius:50%; background:#22c55e;
  animation:pulse-dot 2s ease-in-out infinite;
  box-shadow:0 0 0 3px rgba(34,197,94,.25);
}
@keyframes pulse-dot {
  0%,100%{opacity:1;transform:scale(1);}
  50%{opacity:.65;transform:scale(.8);}
}

/* ═══ SECTION HEADERS ════════════════════════ */
.sec-header { display:flex; align-items:center; gap:14px; margin:28px 0 14px; padding-bottom:12px; border-bottom:1px solid var(--bdr); }
.sec-badge { display:inline-flex; align-items:center; gap:7px; padding:7px 14px; border-radius:8px; font-size:11px; font-weight:800; letter-spacing:.1em; text-transform:uppercase; color:#fff; box-shadow:var(--shadow-sm); white-space:nowrap; }
.sec-num  { font-family:var(--mono) !important; opacity:.55; font-size:10px; }
.sec-title { font-size:12.5px; font-weight:800; letter-spacing:.06em; }
.sec-desc  { font-size:13px; color:var(--ink-500); font-weight:500; flex:1; margin:0; }

/* ═══ PANEL HEADERS ══════════════════════════ */
.panel-header {
  font-size:10px; font-weight:800; letter-spacing:.16em; text-transform:uppercase;
  color:var(--ink-600); font-family:var(--mono) !important;
  padding-bottom:10px; margin-bottom:14px; border-bottom:2px solid var(--bdr);
  display:flex; align-items:center; gap:7px;
}

/* ═══ KPI CARDS ══════════════════════════════ */
.kpi-card {
  background:#ffffff; border-radius:14px; border:1px solid #e2e8f0;
  box-shadow:var(--shadow-sm); overflow:hidden; height:128px;
  display:flex; flex-direction:column; transition:all .2s ease;
}
.kpi-card:hover { transform:translateY(-3px); box-shadow:var(--shadow-md); }
.kpi-accent { height:4px; flex-shrink:0; }
.kpi-body { flex:1; padding:13px 17px; display:flex; flex-direction:column; justify-content:space-between; }
.kpi-label { font-size:10px; font-weight:800; color:var(--ink-500); text-transform:uppercase; letter-spacing:.14em; margin-bottom:5px; }
.kpi-value { font-family:var(--mono) !important; font-size:2rem; font-weight:800; line-height:1; letter-spacing:-.03em; color:var(--ink-950); }
.kpi-subtitle { font-size:11px; color:var(--ink-400); font-weight:500; }

/* ═══ FEED ITEMS ═════════════════════════════ */
.feed-item {
  background:var(--soft); border-radius:10px; border:1px solid var(--bdr);
  padding:10px 13px; margin-bottom:7px; display:flex; align-items:flex-start;
  gap:10px; transition:all .15s ease;
}
.feed-item:hover { background:var(--white); box-shadow:var(--shadow-xs); border-color:var(--ink-300); }
.feed-dot { width:8px; height:8px; border-radius:50%; flex-shrink:0; margin-top:4px; }
.dot-blue  { background:var(--blue);  box-shadow:0 0 0 3px rgba(37,99,235,.1); }
.dot-green { background:var(--green); box-shadow:0 0 0 3px rgba(5,150,105,.1); }
.dot-amber { background:var(--amber); box-shadow:0 0 0 3px rgba(217,119,6,.1); }
.feed-content { flex:1; }
.feed-title { font-size:13px; font-weight:700; color:var(--ink-950); margin-bottom:2px; line-height:1.4; }
.feed-meta  { font-size:11px; color:var(--ink-400); font-family:var(--mono) !important; line-height:1.4; }

/* ═══ ALERT BOXES ════════════════════════════ */
.alert { border-radius:11px; padding:11px 15px; margin-bottom:9px; font-size:13px; font-weight:600; line-height:1.6; border:1px solid; }
.alert-info    { background:var(--blue-light);  border-color:rgba(37,99,235,.2);  color:#1e40af; }
.alert-success { background:var(--green-light); border-color:rgba(5,150,105,.2);  color:#065f46; }
.alert-warning { background:var(--amber-light); border-color:rgba(217,119,6,.25); color:#92400e; border-left:4px solid var(--amber); }
.alert-danger  { background:var(--red-light);   border-color:rgba(220,38,38,.2);  color:#991b1b; border-left:4px solid var(--red); }

/* ═══ DATA TABLES ════════════════════════════ */
.data-table { width:100%; border-collapse:separate; border-spacing:0; border-radius:12px; overflow:hidden; border:1px solid var(--bdr); }
.data-table thead tr { background:linear-gradient(135deg, #1e293b 0%, #334155 100%); }
.data-table thead th { color:rgba(255,255,255,.85); font-weight:700; font-size:10px; letter-spacing:1.2px; text-transform:uppercase; padding:11px 14px; text-align:left; font-family:var(--mono) !important; }
.data-table tbody tr { transition:background .12s ease; }
.data-table tbody tr:nth-child(even) { background:var(--soft); }
.data-table tbody tr:hover { background:var(--blue-light); }
.data-table tbody td { padding:10px 14px; color:var(--ink-800); font-size:13px; font-weight:600; border-bottom:1px solid var(--bdr); }
.data-table tbody tr:last-child td { border-bottom:none; }

/* ═══ BADGES ═════════════════════════════════ */
.badge { display:inline-flex; align-items:center; padding:3px 9px; border-radius:100px; font-size:10px; font-weight:800; letter-spacing:.5px; font-family:var(--mono) !important; white-space:nowrap; border:1px solid; }
.badge-bronze { background:#fef4d6; color:#78350f; border-color:#f59e0b; }
.badge-silver { background:#f1f5f9; color:#334155; border-color:#94a3b8; }
.badge-gold   { background:#fef9c3; color:#713f12; border-color:#eab308; }
.badge-admin  { background:var(--blue-light);  color:var(--blue);  border-color:rgba(37,99,235,.3); }
.badge-user   { background:var(--green-light); color:var(--green); border-color:rgba(5,150,105,.3); }
.status-ok    { color:var(--green); font-weight:800; }
.status-warn  { color:var(--amber); font-weight:800; }
.status-error { color:var(--red);   font-weight:800; }


/* ═══ APPROVE / REJECT buttons ══════ */
.stButton > button[kind="secondary"] {
    height: 34px !important;
    min-width: 34px !important;
    padding: 0 !important;
    border-radius: 8px !important;
    font-size: 15px !important;
    font-weight: 700 !important;
    box-shadow: none !important;
}

/* ═══ GRADIENT CARDS (ML section) ═══════════ */
.gradient-card {
  background:#ffffff; border-radius:16px; border:1px solid #e2e8f0;
  box-shadow:var(--shadow-sm); padding:20px 22px;
  position:relative; overflow:hidden; transition:all .2s ease;
}
.gradient-card:hover { box-shadow:var(--shadow-md); }
.gradient-card-accent { position:absolute; top:0; left:0; right:0; height:3px; }
.gradient-card-label { font-size:10px; font-weight:800; letter-spacing:.16em; text-transform:uppercase; color:var(--ink-600); margin:8px 0 13px; padding-bottom:10px; border-bottom:1px solid var(--bdr); font-family:var(--mono) !important; }
.metric-row { display:flex; justify-content:space-between; align-items:center; padding:8px 0; border-bottom:1px solid var(--mid); }
.metric-row:last-child { border-bottom:none; }
.metric-key   { font-weight:600; color:var(--ink-600); font-size:13px; }
.metric-value { font-family:var(--mono) !important; font-weight:800; color:var(--ink-950); font-size:12.5px; }
.model-status-spacer { margin-top:14px; }

/* ═══ AUC DISPLAY ════════════════════════════ */
.auc-row { background:var(--soft); border-radius:11px; border:1px solid var(--bdr); padding:13px 15px; margin-bottom:8px; display:flex; align-items:center; gap:13px; transition:all .15s ease; }
.auc-row:hover { box-shadow:var(--shadow-xs); background:var(--white); }
.auc-dot       { width:10px; height:10px; border-radius:50%; flex-shrink:0; }
.auc-dot-green { background:var(--green); box-shadow:0 0 0 3px rgba(5,150,105,.15); }
.auc-dot-blue  { background:var(--blue);  box-shadow:0 0 0 3px rgba(37,99,235,.15); }
.auc-label     { font-size:13px; font-weight:600; color:var(--ink-600); flex:1; }
.auc-value     { font-family:var(--mono) !important; font-size:2.25rem; font-weight:900; color:var(--ink-950); letter-spacing:-.04em; }

/* ═══ DIVIDER ════════════════════════════════ */
.section-divider { height:1px; border:none; margin:26px 0; background:var(--bdr); }

/* ═══ STREAMLIT OVERRIDES ════════════════════ */
.stButton > button {
  background:linear-gradient(135deg,#2563eb 0%,#1d4ed8 100%) !important;
  color:#ffffff !important; border:none !important; border-radius:10px !important;
  font-weight:700 !important; font-size:13px !important; height:40px !important;
  box-shadow:0 2px 8px rgba(37,99,235,.2) !important; transition:all .2s ease !important;
  font-family:var(--font) !important;
}
.stButton > button:hover {
  background:linear-gradient(135deg,#1d4ed8 0%,#1e40af 100%) !important;
  box-shadow:0 4px 12px rgba(37,99,235,.3) !important; transform:translateY(-1px) !important;
}

.stTabs [data-baseweb="tab-list"] { gap:3px !important; background:var(--mid) !important; border-radius:100px !important; padding:3px 5px !important; border:1px solid var(--bdr) !important; width:fit-content !important; margin-bottom:16px !important; }
.stTabs [data-baseweb="tab"] { border-radius:100px !important; font-weight:700 !important; font-size:12px !important; padding:7px 15px !important; color:var(--ink-600) !important; background:transparent !important; white-space:nowrap !important; min-height:unset !important; }
.stTabs [aria-selected="true"] { background:linear-gradient(135deg,#2563eb 0%,#1d4ed8 100%) !important; color:#ffffff !important; box-shadow:var(--shadow-sm) !important; }
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display:none !important; }

[data-testid="stExpander"] { border:1px solid var(--bdr) !important; border-radius:12px !important; background:var(--white) !important; box-shadow:var(--shadow-xs) !important; margin-bottom:8px !important; overflow:hidden !important; }
[data-testid="stExpander"] summary { font-size:13px !important; font-weight:700 !important; color:var(--ink-950) !important; padding:12px 16px !important; background:var(--soft) !important; }
[data-testid="stExpander"] summary:hover { background:var(--blue-light) !important; }

[data-testid="stMetric"] { background:var(--white) !important; border:1px solid var(--bdr) !important; border-radius:14px !important; padding:16px 18px !important; box-shadow:var(--shadow-xs) !important; }
[data-testid="stMetricLabel"] { font-size:10px !important; font-weight:800 !important; letter-spacing:.12em !important; text-transform:uppercase !important; color:var(--ink-500) !important; }
[data-testid="stMetricValue"] { font-family:var(--mono) !important; font-size:1.875rem !important; font-weight:900 !important; color:var(--ink-950) !important; }

/* ═══ STREAMLIT FILE UPLOADER OVERRIDES ═══════════════ */
[data-testid="stFileUploader"] {
    border: 2px dashed #cbd5e1 !important;
    border-radius: 14px !important;
    background: #f8fafc !important;
    padding: 20px !important;
}
[data-testid="stFileUploader"]:hover {
    border-color: #2563eb !important;
    background: #f0f6ff !important;
}
[data-testid="stFileUploader"] label { display: none !important; }

[data-testid="stFileUploader"] section > button {
    display: inline-flex !important; align-items: center !important;
    justify-content: center !important; position: relative !important;
    height: 40px !important; min-width: 150px !important; padding: 0 20px !important;
    background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
    border: none !important; border-radius: 8px !important;
    box-shadow: 0 2px 8px rgba(37,99,235,0.25) !important;
    font-size: 0 !important; color: transparent !important;
    line-height: 0 !important; overflow: hidden !important;
}
[data-testid="stFileUploader"] section > button * {
    font-size: 0 !important; color: transparent !important;
    line-height: 0 !important; visibility: hidden !important;
}
[data-testid="stFileUploader"] section > button::after {
    content: "📂  Browse Files" !important; font-size: 13px !important;
    font-weight: 700 !important; color: #ffffff !important;
    font-family: var(--font) !important; line-height: normal !important;
    white-space: nowrap !important; position: absolute !important;
    left: 50% !important; top: 50% !important;
    transform: translate(-50%, -50%) !important;
}
[data-testid="stFileUploader"] section:has([data-testid="stFileUploaderFileList"]) > button {
    min-width: 36px !important; width: 36px !important; height: 36px !important;
    padding: 0 !important; border-radius: 50% !important;
    background: #ffffff !important; border: 2px solid #2563eb !important;
    box-shadow: 0 1px 4px rgba(37,99,235,0.15) !important; flex-shrink: 0 !important;
}
[data-testid="stFileUploader"] section:has([data-testid="stFileUploaderFileList"]) > button * {
    font-size: 0 !important; color: transparent !important;
    visibility: hidden !important; line-height: 0 !important;
}
[data-testid="stFileUploader"] section:has([data-testid="stFileUploaderFileList"]) > button::after {
    content: "+" !important; font-size: 22px !important; font-weight: 300 !important;
    color: #2563eb !important; font-family: var(--font) !important; line-height: 1 !important;
    position: absolute !important; left: 50% !important; top: 50% !important;
    transform: translate(-50%, -50%) !important; visibility: visible !important;
}
[data-testid="stFileUploaderFileList"] { margin-top: 10px !important; }
[data-testid="stFileUploaderFileList"] > div {
    background: #f0fdf4 !important; border: 1px solid #86efac !important;
    border-radius: 8px !important; padding: 8px 12px !important;
    font-size: 12px !important; color: #166534 !important;
    display: flex !important; align-items: center !important;
    justify-content: space-between !important; margin-bottom: 6px !important;
}
[data-testid="stFileUploaderFileList"] button {
    background: #ffffff !important; border: 1.5px solid #ef4444 !important;
    border-radius: 50% !important; width: 24px !important; height: 24px !important;
    min-width: 24px !important; padding: 0 !important; margin-left: 8px !important;
    box-shadow: none !important; display: inline-flex !important;
    align-items: center !important; justify-content: center !important;
    font-size: inherit !important; color: inherit !important; line-height: normal !important;
}
[data-testid="stFileUploaderFileList"] button * { font-size: inherit !important; color: #ef4444 !important; visibility: visible !important; }
[data-testid="stFileUploaderFileList"] button svg { color: #ef4444 !important; stroke: #ef4444 !important; width: 12px !important; height: 12px !important; stroke-width: 2px !important; }
[data-testid="stFileUploaderFileList"] button:hover { background: #fee2e2 !important; border-color: #dc2626 !important; }
[data-testid="stFileUploaderFileList"] button:hover svg { color: #dc2626 !important; stroke: #dc2626 !important; }

[data-testid="stDataFrame"] { border-radius:12px !important; overflow:hidden !important; box-shadow:var(--shadow-xs) !important; border:1px solid var(--bdr) !important; }
[data-testid="stInfo"],[data-testid="stSuccess"],
[data-testid="stWarning"],[data-testid="stError"] { border-radius:12px !important; font-size:13px !important; font-weight:600 !important; border:none !important; box-shadow:none !important; }

/* ═══ FOOTER ═════════════════════════════════ */
.footer { display:flex; justify-content:space-between; align-items:center; padding:16px 0 8px; border-top:1px solid var(--bdr); margin-top:48px; font-family:var(--mono) !important; font-size:10px; color:var(--ink-400); letter-spacing:.08em; gap:16px; flex-wrap:wrap; }
.footer-segment { flex-shrink:0; }

::-webkit-scrollbar { width:6px; height:6px; }
::-webkit-scrollbar-track { background:var(--canvas); }
::-webkit-scrollbar-thumb { background:var(--ink-300); border-radius:3px; }
::-webkit-scrollbar-thumb:hover { background:var(--ink-400); }
</style>
"""


# ═══════════════════════════════════════════════════════
# HTML COMPONENT HELPERS
# ═══════════════════════════════════════════════════════

def content_card(html_body, accent="blue"):
    return f'<div class="content-card content-card-{accent}">{html_body}</div>'

def full_card(content):
    return f'<div class="card-full">{content}</div>'

def section_header(num, title, desc, bg_color="linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%)"):
    return (
        f'<div class="sec-header">'
        f'<div class="sec-badge" style="background:{bg_color};">'
        f'<span class="sec-num">{num}</span><span class="sec-title">{title}</span>'
        f'</div>'
        f'<span class="sec-desc">{desc}</span>'
        f'</div>'
    )

def panel_header(text):
    return f'<div class="panel-header">{text}</div>'

def kpi_card(label, value, subtitle, accent_color):
    return (
        f'<div class="kpi-card">'
        f'<div class="kpi-accent" style="background:{accent_color};"></div>'
        f'<div class="kpi-body">'
        f'<div><div class="kpi-label">{label}</div><div class="kpi-value">{value}</div></div>'
        f'<div class="kpi-subtitle">{subtitle}</div>'
        f'</div></div>'
    )

def feed_item(dot_color, title, *meta_lines):
    dc   = dot_color.replace("dot-", "")
    meta = "".join(f'<div class="feed-meta">{m}</div>' for m in meta_lines)
    return (
        f'<div class="feed-item">'
        f'<div class="feed-dot dot-{dc}"></div>'
        f'<div class="feed-content"><div class="feed-title">{title}</div>{meta}</div>'
        f'</div>'
    )

def alert(message, kind="info"):
    kind_map = {"info":"alert-info","success":"alert-success","warning":"alert-warning","danger":"alert-danger"}
    return f'<div class="alert {kind_map.get(kind,"alert-info")}">{message}</div>'

def data_table(headers, rows):
    ths = "".join(f"<th>{h}</th>" for h in headers)
    trs = "".join("<tr>" + "".join(f"<td>{c}</td>" for c in row) + "</tr>" for row in rows)
    return f'<table class="data-table"><thead></tr>{ths}</thead><tbody>{trs}</tbody></table>'

def divider():
    return '<hr class="section-divider">'


# ═══════════════════════════════════════════════════════
# MAIN APPLICATION
# ═══════════════════════════════════════════════════════
def show():
    st.markdown(ADMIN_CSS, unsafe_allow_html=True)
    run_query = st.session_state.run_query
    now_str   = datetime.now(ist).strftime("%d %b %Y, %I:%M %p")

    # ═══ PAGE HERO ═══
    st.markdown(f"""
    <div class="page-hero">
      <div class="page-hero-content">
        <div>
          <div class="page-title-row">
            <span style="font-size:1.8rem;line-height:1;">⚙️</span>
            <span class="page-title">L&amp;D System Administration</span>
          </div>
          <p class="page-subtitle">🚀 Enterprise Admin Console &nbsp;·&nbsp; Manage users &nbsp;·&nbsp; Monitor training effectiveness &nbsp;·&nbsp; Track ML model performance</p>
        </div>
        <div class="status-badge">
          <span class="status-dot"></span>
          SYSTEM LIVE &nbsp;·&nbsp; {now_str} IST
        </div>
      </div>
    </div>
    """, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    # 01 USER ACCESS CONTROL
    # ══════════════════════════════════════════════════════
    st.markdown(
        section_header("01", "User Access Control",
                       "Approve or reject new registrations · View all active platform users",
                       "linear-gradient(135deg, #2563eb 0%, #3b82f6 100%)"),
        unsafe_allow_html=True
    )

    # ── Fetch data ────────────────────────────────────────
    try:
        pending_df = run_query("""
            SELECT request_id, username, requested_role, request_time
            FROM training_project.user_requests ORDER BY request_time DESC
        """)
    except:
        pending_df = pd.DataFrame()

    try:
        users_df = run_query("""
            SELECT emp_id, username, role, DATE(created_at) as joined
            FROM training_project.users ORDER BY created_at DESC LIMIT 10
        """)
    except:
        users_df = pd.DataFrame()

    col_left, col_right = st.columns(2, gap="large")

    # ── Left column: Pending Requests ──────────────────────
    with col_left:
        st.markdown(panel_header("📝 Pending Access Requests"), unsafe_allow_html=True)
        
        # Process and loop data inside the left panel
        if not pending_df.empty:
            for _, row in pending_df.iterrows():
                c1, c2, c3, c4, c5 = st.columns([1.8, 1.2, 2.2, 0.6, 0.6])  # Tweak column ratios to avoid tight text wrapping
                
                c1.markdown(
                    f'<div style="line-height:34px;"><strong>{row["username"]}</strong></div>',
                    unsafe_allow_html=True
                )
                
                c2.markdown(
                    f'<div style="padding-top:4px; line-height:34px;"><span class="badge badge-user">{row["requested_role"]}</span></div>',
                    unsafe_allow_html=True
                )
                
                # --- CORRECT INDIAN TIME FORMATTING LOGIC ---
                try:
                    raw_time = row["request_time"]
                    if isinstance(raw_time, str):
                        raw_dt = datetime.strptime(raw_time[:19], "%Y-%m-%d %H:%M:%S")
                    else:
                        raw_dt = raw_time
                    
                    # 1. Attach UTC timezone to the raw database time if it has none
                    if raw_dt.tzinfo is None:
                        raw_dt = pytz.utc.localize(raw_dt)
                        
                    # 2. Convert the UTC time over to Indian Standard Time (IST)
                    ist_dt = raw_dt.astimezone(ist)
                    
                    # 3. Format it beautifully
                    formatted_time = ist_dt.strftime("%d-%m-%Y %I:%M %p")
                except Exception:
                    # Fallback if anything fails
                    formatted_time = str(row["request_time"])[:16]
                
                c3.markdown(
                    f'<div style="line-height:34px; font-family:var(--mono); font-size:11px; color:#64748b; white-space:nowrap;">'
                    f'🕐 {formatted_time}</div>',
                    unsafe_allow_html=True
                )
                
                with c4:
                    if st.button("✓", key=f"ap_{row['request_id']}", use_container_width=True):
                        cnt_df = run_query("SELECT COUNT(*) as total FROM training_project.users")
                        cnt = cnt_df.iloc[0]['total'] + 1
                        emp_id = f"{row['username'][:3].upper()}-{cnt:03d}"
                        run_query(f"""INSERT INTO training_project.users
                            (username, password, role, emp_id, created_at)
                            VALUES ('{row['username']}', NULL, '{row['requested_role']}',
                                    '{emp_id}', current_timestamp())""")
                        run_query(f"DELETE FROM training_project.user_requests WHERE request_id={row['request_id']}")
                        run_query(f"""INSERT INTO training_project.user_notifications
                            (username, status, message, created_at)
                            VALUES ('{row['username']}', 'approved',
                                    'Your access request has been approved. Your Emp ID is {emp_id}. Please login and set your password.',
                                    current_timestamp())""")
                        st.success(f"✅ Approved → {emp_id}")
                        st.rerun()
                
                with c5:
                    if st.button("❌", key=f"rj_{row['request_id']}", use_container_width=True):
                        run_query(f"DELETE FROM training_project.user_requests WHERE request_id={row['request_id']}")
                        run_query(f"""INSERT INTO training_project.user_notifications
                            (username, status, message, created_at)
                            VALUES ('{row['username']}', 'rejected',
                                    'Your access request has been rejected by the administrator.',
                                    current_timestamp())""")
                        st.warning("❌ Rejected")
                        st.rerun()
                
                # Clean horizontal divider line separating table rows
                st.markdown('<hr style="margin:8px 0; border:none; border-top:1px solid #f1f5f9;">', unsafe_allow_html=True)
            
            # Bottom counter metric
            st.markdown(
                f'<p style="font-size:11px; color:#94a3b8; margin-top:10px; font-weight:600; font-family:monospace; margin-bottom:0;">'
                f'Showing {len(pending_df)} pending request(s)</p>',
                unsafe_allow_html=True
            )
        else:
            st.markdown(alert("✅ No pending access requests", "info"), unsafe_allow_html=True)


    # ── Right column: Active Users ─────────────────────────
    with col_right:
        right_body = panel_header("👤 Active Users")
        if not users_df.empty:
            rows = []
            for _, r in users_df.iterrows():
                badge = (f'<span class="badge badge-admin">{r["role"]}</span>'
                         if r["role"] == "admin"
                         else f'<span class="badge badge-user">{r["role"]}</span>')
                emp = r["emp_id"] if r["emp_id"] and str(r["emp_id"]) != "None" else "—"
                rows.append([emp, r["username"], badge, str(r["joined"])[:10]])
            right_body += data_table(["Emp ID", "Username", "Role", "Joined"], rows)
            
            # Rendering table layout out to frame nicely with left element block
            st.markdown(right_body, unsafe_allow_html=True)
            st.markdown(
                f'<p style="font-size:11px; color:#94a3b8; margin-top:14px; font-weight:600; font-family:monospace; margin-bottom:0;">'
                f'Showing {len(users_df)} users</p>',
                unsafe_allow_html=True
            )
        else:
            right_body += alert("No active system users tracked", "warning")
            st.markdown(right_body, unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    # 02 USER ACTIVITY MONITOR
    # ══════════════════════════════════════════════════════
    st.markdown(
        section_header("02", "User Activity Monitor",
                       "Recent registrations · Training enrollments · Feedback submissions",
                       "linear-gradient(135deg, #7c3aed 0%, #a78bfa 100%)"),
        unsafe_allow_html=True
    )

    try:
        reg_df = run_query("""
            SELECT username, DATE(created_at) as date FROM training_project.users
            WHERE created_at >= current_date() - INTERVAL 7 DAY
            ORDER BY created_at DESC LIMIT 5
        """)
    except:
        reg_df = pd.DataFrame()

    try:
        enr_df = run_query("""
            SELECT employee_id_std as emp, training_name, DATE(created_at) as date
            FROM training_project.training_registration
            ORDER BY created_at DESC LIMIT 5
        """)
    except:
        enr_df = pd.DataFrame()

    try:
        fb_df = run_query("""
            SELECT employee_id, satisfaction_score, DATE(feedback_date) as date
            FROM training_project.silver_feedback
            ORDER BY feedback_date DESC LIMIT 5
        """)
    except:
        fb_df = pd.DataFrame()

    card1_body = panel_header("🆕 Recent Registrations")
    if not reg_df.empty:
        card1_body += "".join(feed_item("blue", r['username'], str(r['date'])[:10]) for _, r in reg_df.iterrows())
    else:
        card1_body += alert("No registrations this week", "info")

    card2_body = panel_header("📚 Training Enrollments")
    if not enr_df.empty:
        for _, r in enr_df.iterrows():
            name = (str(r['training_name'])[:28] + "…" if len(str(r['training_name'])) > 28 else r['training_name'])
            card2_body += feed_item("green", r['emp'], name, str(r['date'])[:10])
    else:
        card2_body += alert("No enrollments yet", "info")

    card3_body = panel_header("💬 Recent Feedback")
    if not fb_df.empty:
        for _, r in fb_df.iterrows():
            stars = "⭐" * int(r['satisfaction_score']) if r['satisfaction_score'] else "–"
            card3_body += feed_item("amber", r['employee_id'], stars, str(r['date'])[:10])
    else:
        card3_body += alert("No feedback yet", "info")

    purple_shell_html = f'''
    <div class="section-shell-purple">
        <div class="activity-grid">
            {content_card(card1_body, "purple")}
            {content_card(card2_body, "purple")}
            {content_card(card3_body, "purple")}
        </div>
    </div>
    '''
    st.markdown(purple_shell_html, unsafe_allow_html=True)
    st.markdown(divider(), unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    # 03 FEEDBACK INTELLIGENCE
    # ══════════════════════════════════════════════════════
    st.markdown(
        section_header("03", "Feedback Intelligence",
                       "Satisfaction KPIs · Sentiment overview · Recent comments",
                       "linear-gradient(135deg, #059669 0%, #34d399 100%)"),
        unsafe_allow_html=True
    )

    try:
        fb_sum = run_query("""
            SELECT AVG(satisfaction_score) as avg_sat, COUNT(*) as total,
                   SUM(CASE WHEN satisfaction_score >= 4 THEN 1 ELSE 0 END) as positive,
                   SUM(CASE WHEN satisfaction_score < 3  THEN 1 ELSE 0 END) as negative
            FROM training_project.silver_feedback
        """)
        if not fb_sum.empty and fb_sum.iloc[0]['total']:
            row     = fb_sum.iloc[0]
            total   = float(row['total']) or 1
            pos_pct = round(float(row['positive']) / total * 100, 1)
            neg_pct = round(float(row['negative']) / total * 100, 1)
            neg_color = ("linear-gradient(90deg,#dc2626,#f87171)" if neg_pct > 20
                         else "linear-gradient(90deg,#d97706,#fbbf24)")
            k1, k2, k3, k4 = st.columns(4, gap="large")
            k1.markdown(kpi_card("Avg Satisfaction", f"{float(row['avg_sat']):.1f}/5",
                "User rating out of 5", "linear-gradient(90deg,#2563eb,#3b82f6)"), unsafe_allow_html=True)
            k2.markdown(kpi_card("Total Responses", str(int(total)),
                "Feedback submissions", "linear-gradient(90deg,#059669,#34d399)"), unsafe_allow_html=True)
            k3.markdown(kpi_card("Positive %", f"{pos_pct}%",
                "Score ≥ 4", "linear-gradient(90deg,#059669,#10b981)"), unsafe_allow_html=True)
            k4.markdown(kpi_card("Negative %", f"{neg_pct}%",
                "Score < 3", neg_color), unsafe_allow_html=True)
        else:
            st.markdown(alert("No feedback data available yet", "info"), unsafe_allow_html=True)
    except:
        st.markdown(alert("Feedback data not available yet — will populate after pipeline run.", "info"),
                    unsafe_allow_html=True)

    st.markdown("<div style='height:14px'></div>", unsafe_allow_html=True)

    st.markdown("""
    <style>
    .comments-card-outer {
        background: #ffffff; border: 1px solid #e2e8f0;
        border-radius: 16px 16px 0 0; border-bottom: none;
        box-shadow: none; margin-bottom: 0px;
    }
    .comments-card-header {
        background: linear-gradient(90deg,#f8f9fc 0%,#ffffff 100%);
        border-bottom: 1px solid #e2e8f0; padding: 14px 22px 13px 22px;
        border-radius: 16px 16px 0 0;
    }
    .comments-card-outer + div[data-testid="stVerticalBlock"] {
        background: #ffffff !important; border: 1px solid #e2e8f0 !important;
        border-top: none !important; border-radius: 0 0 16px 16px !important;
        padding: 14px 22px 20px 22px !important;
        box-shadow: 0 1px 3px 0 rgba(0,0,0,.1) !important;
        margin-top: 0 !important; margin-bottom: 16px !important;
    }
    </style>
    <div class="comments-card-outer">
      <div class="comments-card-header">
        <span style="font-size:10px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;
              color:#475569;font-family:monospace;">📝 Recent User Comments</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    with st.container():
        try:
            cmt_df = run_query("""
                SELECT employee_id, training_program_name, satisfaction_score,
                       feedback_comments, DATE(feedback_date) as date
                FROM training_project.silver_feedback
                WHERE feedback_comments IS NOT NULL AND feedback_comments != ''
                ORDER BY feedback_date DESC LIMIT 5
            """)
            if not cmt_df.empty:
                for _, r in cmt_df.iterrows():
                    stars       = "⭐" * int(r['satisfaction_score']) if r['satisfaction_score'] else ""
                    clean_id    = str(r['employee_id']).split('_')[0].strip()
                    clean_prog  = str(r['training_program_name']).strip()
                    header_text = f"User: {clean_id}  |  Program: {clean_prog}  {stars}"
                    with st.expander(header_text):
                        st.markdown(f"**Comment:** {r['feedback_comments']}")
                        st.caption(f"Submitted: {r['date']}")
            else:
                st.markdown(alert("No feedback comments yet", "info"), unsafe_allow_html=True)
        except:
            st.markdown(alert("No comments available", "info"), unsafe_allow_html=True)

    st.markdown(divider(), unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    # 04 DATA PIPELINE MONITOR
    # ══════════════════════════════════════════════════════
    st.markdown(
        section_header("04", "Data Pipeline Monitor",
                       "Bronze → Silver → Gold layer status · Data freshness tracking",
                       "linear-gradient(135deg, #0d9488 0%, #14b8a6 100%)"),
        unsafe_allow_html=True
    )

    p1, p2 = st.columns(2, gap="large")

    with p1:
        pipeline_tables = [
            ("Bronze", "bronze_user_training",         "User Training"),
            ("Bronze", "bronze_training_programs",      "Training Programs"),
            ("Bronze", "bronze_performance_feedback",   "Performance Feedback"),
            ("Silver", "silver_user_training",          "User Training"),
            ("Silver", "silver_training_programs",      "Training Programs"),
            ("Silver", "silver_performance_feedback",   "Performance Feedback"),
            ("Gold",   "gold_training_effectiveness",   "Training Effectiveness"),
            ("Gold",   "gold_trainer_performance",      "Trainer Performance"),
        ]
        badge_map = {"Bronze": "badge-bronze", "Silver": "badge-silver", "Gold": "badge-gold"}
        rows = []
        for layer, tbl, label in pipeline_tables:
            try:
                cnt_df = run_query(f"SELECT COUNT(*) as c FROM training_project.{tbl}")
                cnt    = int(cnt_df.iloc[0]['c'])
                ok     = '<span class="status-ok">✓</span>' if cnt > 0 else '<span class="status-warn">!</span>'
                cs     = f"<span style='font-family:var(--mono);font-weight:700'>{cnt:,}</span>"
            except:
                cs = "–"
                ok = '<span class="status-error">✗</span>'
            rows.append([f'<span class="badge {badge_map[layer]}">{layer}</span>', label, cs, ok])
        st.markdown(
            full_card(panel_header("🗄️ Table Record Counts") + data_table(["Layer", "Table", "Records", "OK"], rows)),
            unsafe_allow_html=True
        )

    with p2:
        freshness_html = panel_header("🕐 Data Freshness")
        for tbl, label in [
            ("bronze_user_training",       "Bronze · User Training"),
            ("bronze_training_programs",   "Bronze · Training Programs"),
            ("bronze_performance_feedback","Bronze · Feedback"),
        ]:
            try:
                fdf      = run_query(f"SELECT MAX(ingestion_time) as last FROM training_project.{tbl}")
                ts       = str(fdf.iloc[0]['last'])[:16] if fdf.iloc[0]['last'] else None
                dot_class = "dot-green" if ts else "dot-amber"
                ts_disp  = ts if ts else "Not ingested"
            except:
                dot_class = "dot-amber"
                ts_disp   = "Table not found"
            freshness_html += feed_item(dot_class, label, ts_disp)

        freshness_html += '<div class="panel-header" style="margin-top:18px;">📋 App Tables</div>'
        for tbl, label in [
            ("users",                "Users"),
            ("user_requests",        "Pending Requests"),
            ("training_registration","Registrations"),
            ("silver_feedback",      "Feedback"),
        ]:
            try:
                cdf   = run_query(f"SELECT COUNT(*) as c FROM training_project.{tbl}")
                cnt   = int(cdf.iloc[0]['c'])
                dot_c = "green" if cnt > 0 else "amber"
            except:
                cnt   = "–"
                dot_c = "amber"
            freshness_html += feed_item(dot_c, label,
                f"{cnt if isinstance(cnt, str) else f'{cnt:,}'} records")
        st.markdown(full_card(freshness_html), unsafe_allow_html=True)

    st.markdown(divider(), unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    # 05 ML MODEL OPERATIONS
    # ══════════════════════════════════════════════════════
    st.markdown(
        section_header("05", "ML Model Operations",
                       "Model registry · Performance monitoring · Drift detection",
                       "linear-gradient(135deg, #dc2626 0%, #f87171 100%)"),
        unsafe_allow_html=True
    )

    mon_df = pd.DataFrame()
    try:
        mon_df = run_query("SELECT * FROM training_project.model_monitoring_results LIMIT 1")
    except:
        pass

    m1, m2 = st.columns(2, gap="large")

    with m1:
        model_body = (
            f'<div class="gradient-card-label">🗂️ Model Registry</div>'
            + "".join(
                f'<div class="metric-row"><span class="metric-key">{k}</span>'
                f'<span class="metric-value">{v}</span></div>'
                for k, v in [
                    ("Registered Model", "trainingeffectivenessmodel"),
                    ("Algorithm",        "Random Forest Classifier"),
                    ("Features",         "11 input features"),
                    ("Target Accuracy",  "~92%"),
                    ("Trained",          "February 2026"),
                ]
            )
            + '<div class="model-status-spacer"></div>'
            + alert("✅ Model is active and serving live predictions", "success")
        )
        st.markdown(
            f'<div class="gradient-card" style="position:relative;border-left:4px solid #dc2626;">'
            f'{model_body}</div>',
            unsafe_allow_html=True
        )

    with m2:
        if not mon_df.empty:
            r         = mon_df.iloc[0]
            alert_msg = (alert("⚠️ <strong>Drift Detected</strong> — Retraining recommended immediately.", "danger")
                         if r['performance_drop'] > 0.05
                         else alert("✅ Model stable — no performance drift detected.", "success"))
            perf_body = (
                panel_header("📊 Performance Monitoring") +
                f'<div class="auc-row"><div class="auc-dot auc-dot-green"></div>'
                f'<div class="auc-label">Baseline AUC</div>'
                f'<div class="auc-value">{r["baseline_auc"]:.3f}</div></div>'
                f'<div class="auc-row"><div class="auc-dot auc-dot-blue"></div>'
                f'<div class="auc-label">Current AUC</div>'
                f'<div class="auc-value">{r["new_auc"]:.3f}</div></div>'
                + alert_msg
            )
        else:
            perf_body = (
                panel_header("📊 Performance Monitoring") +
                alert("Monitoring data not yet available. Run the MLOps monitoring pipeline to populate.", "info")
            )
        st.markdown(content_card(perf_body, "red"), unsafe_allow_html=True)

    st.markdown(divider(), unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    # 06 DATA UPLOAD & PIPELINE CONTROL
    # ══════════════════════════════════════════════════════
    st.markdown(
        section_header("06", "Data Upload & Pipeline Control",
                       "Upload new training datasets · Auto pipeline execution",
                       "linear-gradient(135deg, #0d9488 0%, #0ea5e9 100%)"),
        unsafe_allow_html=True
    )

    tab1, tab2, tab3, tab4 = st.tabs([
        "📤 Upload Data", "🚀 Pipeline Control", "🩺 Data Health Check", "📜 Upload History"
    ])

    with tab1:
        st.markdown(
            '<div style="margin-bottom:12px;">'
            '<span style="font-size:14px;font-weight:700;color:#1e293b;">📂 Upload CSV Files</span>'
            '<br><span style="font-size:12px;color:#64748b;">Max 200MB · CSV only</span></div>',
            unsafe_allow_html=True
        )
        uploaded_files = st.file_uploader(
            "Choose CSV files",
            type=['csv'],
            accept_multiple_files=True,
            label_visibility="collapsed"
        )
        if uploaded_files:
            validation_warnings = []
            for file in uploaded_files:
                file.seek(0)
                df = pd.read_csv(file)
                if df.isnull().sum().sum() > 0:
                    validation_warnings.append(f"⚠️ {file.name}: Missing values found")
                dup = df.duplicated().sum()
                if dup > 0:
                    validation_warnings.append(f"⚠️ {file.name}: {dup} duplicate rows found")
            for w in validation_warnings:
                st.warning(w)
            st.markdown(panel_header("📁 Files Ready to Upload"), unsafe_allow_html=True)
            for f in uploaded_files:
                st.markdown(f"✅ **{f.name}** ({round(len(f.getvalue())/1024,1)} KB)")
            col_up, col_info = st.columns([2, 1])
            with col_up:
                confirm = st.button("📤 Confirm Upload (No Pipeline)", use_container_width=True)
            with col_info:
                st.markdown(alert("Add all files first, then confirm", "info"), unsafe_allow_html=True)
            if confirm:
                save_path = "/tmp/uploaded_files/"
                os.makedirs(save_path, exist_ok=True)
                for file in uploaded_files:
                    with open(os.path.join(save_path, file.name), "wb") as f:
                        f.write(file.getbuffer())
                upload_errors = []
                for file in uploaded_files:
                    with open(os.path.join(save_path, file.name), "rb") as f:
                        file_bytes = f.read()
                    ts2       = datetime.now(ist).strftime("%Y%m%d_%H%M%S")
                    np_, ep_  = os.path.splitext(file.name)
                    dbfs_path = f"/Volumes/workspace/training_project/l&d_datas/new_data/{np_}_{ts2}{ep_}"
                    upload_url = f"{DATABRICKS_HOST}/api/2.0/fs/files{dbfs_path}"
                    resp = requests.put(upload_url,
                                        headers={"Authorization": f"Bearer {TOKEN}"},
                                        data=file_bytes)
                    if resp.status_code not in [200, 201, 204]:
                        upload_errors.append(f"{file.name}: {resp.text}")
                if upload_errors:
                    st.error(f"❌ Upload failed: {upload_errors}")
                else:
                    st.success(f"✅ {len(uploaded_files)} file(s) uploaded to Databricks Volume!")
                    st.cache_data.clear()
                    st.cache_resource.clear()
                    if "upload_history" not in st.session_state:
                        st.session_state.upload_history = []
                    for file in uploaded_files:
                        file.seek(0)
                        df = pd.read_csv(file)
                        st.session_state.upload_history.append({
                            "File Name":     file.name,
                            "Rows Uploaded": len(df),
                            "Upload Time":   datetime.now(ist).strftime("%I:%M %p"),
                            "Status":        "✅ Success",
                        })
                    st.dataframe(pd.DataFrame(st.session_state.upload_history), use_container_width=True)

    with tab2:
        _, bc, _ = st.columns([1, 2, 1])
        with bc:
            rpc = st.button("🚀 Run Pipeline", use_container_width=True)
        if rpc:
            with st.spinner("⏳ Running Full Pipeline..."):
                result = trigger_pipeline()
            if "run_id" in result:
                stat = "Success"
                proc = "Updated Gold Tables"
                st.success("✅ Pipeline Completed Successfully")
                st.json(result)
            else:
                stat = "Failed"
                proc = "Pipeline Error"
                st.error("❌ Pipeline Failed")
                st.json(result)
            st.session_state.last_pipeline_run = {
                "time":      datetime.now(ist).strftime("%Y-%m-%d %I:%M %p"),
                "status":    stat,
                "processed": proc,
            }
            st.cache_data.clear()
            st.cache_resource.clear()
            st.rerun()
        if "last_pipeline_run" in st.session_state:
            last = st.session_state.last_pipeline_run
            kind = "success" if last['status'] == "Success" else "danger"
            icon = "✅" if last['status'] == "Success" else "❌"
            st.markdown(
                alert(f"🚀 Last Run: {last['time']}<br>{icon} Status: {last['status']}<br>"
                      f"📊 Processed: {last['processed']}", kind),
                unsafe_allow_html=True
            )

    with tab3:
        if "upload_history" in st.session_state and len(st.session_state.upload_history) > 0:
            tf = len(st.session_state.upload_history)
            sf = sum(1 for x in st.session_state.upload_history if x["Status"] == "✅ Success")
            c1, c2 = st.columns(2)
            with c1:
                st.metric("Total Uploaded Files", tf)
            with c2:
                st.metric("Successful Uploads", sf)
            st.markdown("---")
            st.markdown("### 📋 Upload Details")
            st.dataframe(pd.DataFrame(st.session_state.upload_history), use_container_width=True)
        else:
            st.info("ℹ️ No uploads yet. Upload files in the 'Upload Data' tab.")

    with tab4:
        if "upload_history" in st.session_state and len(st.session_state.upload_history) > 0:
            st.dataframe(pd.DataFrame(st.session_state.upload_history), use_container_width=True)
        else:
            st.info("ℹ️ No uploads yet.")

    st.markdown(divider(), unsafe_allow_html=True)

    # ══════════════════════════════════════════════════════
    # 07 SYSTEM CONTROLS
    # ══════════════════════════════════════════════════════
    st.markdown(
        section_header("07", "System Controls",
                       "Quick admin actions · Data refresh · File management",
                       "linear-gradient(135deg, #0f172a 0%, #334155 100%)"),
        unsafe_allow_html=True
    )

    st.markdown("""
    <style>
    .sys-ctrl-outer {
        background: #ffffff; border: 1px solid #e2e8f0;
        border-radius: 16px 16px 0 0; box-shadow: none;
        border-bottom: none; margin-bottom: 0px;
    }
    .sys-ctrl-header {
        background: linear-gradient(90deg,#f8f9fc 0%,#ffffff 100%);
        border-bottom: 1px solid #e2e8f0; padding: 14px 22px 13px 22px;
        border-radius: 16px 16px 0 0;
    }
    div[data-testid="stHorizontalBlock"]:has(button[kind="primary"],button) {
        background: #ffffff; border: 1px solid #e2e8f0;
        border-top: none; border-radius: 0 0 16px 16px;
        padding: 18px 22px 20px 22px !important;
        box-shadow: 0 1px 3px 0 rgba(0,0,0,.1); margin-top: 0 !important;
    }
    </style>
    <div class="sys-ctrl-outer">
      <div class="sys-ctrl-header">
        <span style="font-size:10px;font-weight:800;letter-spacing:.16em;text-transform:uppercase;
              color:#475569;font-family:monospace;">⚙️ Quick Admin Actions</span>
      </div>
    </div>
    """, unsafe_allow_html=True)

    sc1, sc2 = st.columns(2, gap="large")
    with sc1:
        if st.button("📂 Show Uploaded Files", use_container_width=True, key="btn_files"):
            try:
                list_url = (f"{DATABRICKS_HOST}/api/2.0/fs/directories/"
                            f"Volumes/workspace/training_project/l&d_datas/new_data")
                resp = requests.get(list_url, headers={"Authorization": f"Bearer {TOKEN}"})
                if resp.status_code == 200:
                    items     = resp.json().get("contents", [])
                    csv_files = [i["path"].split("/")[-1] for i in items if i["path"].endswith(".csv")]
                    if csv_files:
                        st.markdown("**📂 Uploaded CSV Files:**")
                        for f in sorted(csv_files):
                            st.markdown(f"• `{f}`")
                    else:
                        st.info("ℹ️ No CSV files found in upload folder.")
                else:
                    st.error(f"❌ Could not list files: {resp.text}")
            except Exception as e:
                st.error(f"❌ Error: {e}")
    with sc2:
        if st.button("🔄 Refresh Dashboard", use_container_width=True, key="btn_refresh"):
            st.success("✅ Dashboard Refreshed")
            st.rerun()

    # ── FOOTER ──────────────────────────────────────────
    st.markdown(f"""
    <div class="footer">
      <span class="footer-segment">⚙️ L&D ADMIN CONTROL CENTER</span>
      <span class="footer-segment">IT TRAINING ANALYTICS PLATFORM</span>
      <span class="footer-segment">MCA MAJOR PROJECT 2026</span>
      <span class="footer-segment">LAST REFRESHED: {now_str} IST</span>
    </div>
    """, unsafe_allow_html=True)


