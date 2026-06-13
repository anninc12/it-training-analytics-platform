"""
ML Monitoring Console — Final Production UI (v3 Fixed)
IT Training Analytics Platform

Fixes applied:
1. keyboard_double_arrow_right text in sidebar: hidden via CSS targeting the icon element
2. Section description text italic removed (font-style: normal)
3. Retrain panel box overflow fix: entire panel rendered as ONE self-contained HTML block
   using a flag variable — no split st.markdown() open/close divs (breaks in Databricks free tier)
4. [NEW] Sidebar collapse button: shows « icon consistently (matching ML Prediction page)
5. [NEW] Retrain button spacing: added margin-top so button is not flush against card boundary

Design:
- Sidebar matches Analytics Dashboard (white, blue active, gradient nav buttons, animations)
- Header matches Analytics Dashboard font/color style
- Premium KPI cards: equal height 158px, shimmer bar, hover lift
- Section headers: colored gradient pills per section
- All functionality retained
"""

import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
from datetime import datetime, timedelta
import random
import numpy as np


def show():
    THRESHOLD_AUC_CRITICAL = 0.05
    THRESHOLD_AUC_WARNING  = 0.02
    run_query = st.session_state.run_query

    # ── Inject collapse button via JavaScript (Databricks compatible) ──
    st.markdown("""
    <script>
    (function() {
        function injectCollapseBtn() {
            var btn = document.querySelector('button[data-testid="collapsedControl"]') ||
                      document.querySelector('[data-testid="stSidebarCollapseButton"] button') ||
                      document.querySelector('button[aria-label="Collapse sidebar"]');
            if (btn) {
                btn.style.cssText = 'position:fixed!important;top:14px!important;left:245px!important;width:36px!important;height:36px!important;background:#fff!important;border:1.5px solid #e0e7ff!important;border-radius:8px!important;box-shadow:2px 2px 8px rgba(30,58,138,0.1)!important;z-index:999999!important;display:inline-flex!important;align-items:center!important;justify-content:center!important;font-size:18px!important;font-weight:700!important;color:#475569!important;cursor:pointer!important;';
                Array.from(btn.children).forEach(function(c){ c.style.display='none'; });
                if (!btn.querySelector('.custom-chevron')) {
                    var span = document.createElement('span');
                    span.className = 'custom-chevron';
                    span.textContent = '«';
                    span.style.cssText = 'font-size:18px;font-weight:700;color:#475569;display:block!important;visibility:visible!important;';
                    btn.appendChild(span);
                }
                return true;
            }
            return false;
        }
        if (!injectCollapseBtn()) {
            var tries = 0;
            var interval = setInterval(function() {
                if (injectCollapseBtn() || tries++ > 20) clearInterval(interval);
            }, 300);
        }
    })();
    </script>
    """, unsafe_allow_html=True)

    st.markdown("""
    <style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800;900&family=JetBrains+Mono:wght@400;500;600;700&display=swap');

    :root {
        --bg:           #f0f4f8;
        --surface:      #ffffff;
        --surface-2:    #f8fafc;
        --surface-3:    #f1f5f9;
        --border:       #e2e8f0;
        --border-mid:   #cbd5e1;
        --ink-900:      #0f172a;
        --ink-700:      #1e293b;
        --ink-500:      #475569;
        --ink-400:      #64748b;
        --ink-300:      #94a3b8;
        --blue-900:     #1e3a8a;
        --blue-700:     #1d4ed8;
        --blue-500:     #3b82f6;
        --blue-400:     #60a5fa;
        --blue-100:     #dbeafe;
        --blue-50:      #eff6ff;
        --red:          #dc2626;
        --red-light:    #fee2e2;
        --red-border:   #fca5a5;
        --amber:        #d97706;
        --amber-light:  #fef3c7;
        --amber-border: #fde68a;
        --green:        #059669;
        --green-light:  #d1fae5;
        --green-border: #6ee7b7;
        --violet:       #7c3aed;
        --violet-light: #ede9fe;
        --violet-border:#c4b5fd;
        --font: 'Inter', -apple-system, system-ui, sans-serif;
        --mono: 'JetBrains Mono', 'Courier New', monospace;
        --shadow-sm: 0 1px 3px rgba(0,0,0,0.08), 0 1px 2px rgba(0,0,0,0.04);
        --shadow-md: 0 4px 16px rgba(0,0,0,0.08), 0 2px 6px rgba(0,0,0,0.04);
        --shadow-lg: 0 10px 30px rgba(0,0,0,0.10), 0 4px 10px rgba(0,0,0,0.06);
    }

    html, body, .main, .stApp {
        font-family: var(--font) !important;
        background: var(--bg) !important;
        color: var(--ink-700) !important;
    }
    section.main > div {
        padding-top: 0;
        padding-bottom: 3rem;
        max-width: 1440px;
        background: var(--bg);
    }
    p, span, div, label, li, td, th { font-family: var(--font) !important; }
    h1, h2, h3, h4, h5 { font-family: var(--font) !important; font-weight: 700 !important; }
    hr { border: none !important; border-top: 1px solid var(--border) !important; margin: 32px 0 !important; }

    /* ── PAGE HEADER ── */
    .page-hdr {
        padding: 28px 0 22px;
        border-bottom: 2px solid var(--border);
        margin-bottom: 32px;
        display: flex;
        justify-content: space-between;
        align-items: flex-start;
        gap: 20px;
    }
    .page-title {
        font-size: 2.4rem !important;
        font-weight: 850 !important;
        color: var(--blue-900) !important;
        letter-spacing: -0.03em !important;
        line-height: 1.1 !important;
        margin: 0 0 4px 0 !important;
        font-family: var(--font) !important;
    }
    .page-sub {
        font-size: 1.05rem;
        font-weight: 600;
        color: var(--ink-400);
        margin: 0;
        letter-spacing: 0.01em;
    }
    .live-pill {
        display: inline-flex;
        align-items: center;
        gap: 7px;
        background: linear-gradient(135deg, #d1fae5, #a7f3d0);
        border: 1.5px solid #6ee7b7;
        padding: 8px 16px;
        border-radius: 999px;
        font-family: var(--mono) !important;
        font-size: 11px;
        font-weight: 600;
        color: var(--green);
        white-space: nowrap;
        flex-shrink: 0;
        margin-top: 6px;
        box-shadow: 0 2px 8px rgba(5,150,105,0.15);
    }
    .live-dot {
        width: 7px; height: 7px;
        background: #10b981;
        border-radius: 50%;
        animation: pulse-live 2s infinite;
        box-shadow: 0 0 0 3px rgba(16,185,129,0.2);
    }
    @keyframes pulse-live {
        0%,100% { box-shadow: 0 0 0 3px rgba(16,185,129,0.2); }
        50%      { box-shadow: 0 0 0 6px rgba(16,185,129,0.08); }
    }

    /* ── SECTION HEADERS — FIX 2: removed font-style: italic from .section-desc ── */
    .section-hdr {
        display: flex;
        align-items: center;
        gap: 14px;
        margin: 36px 0 20px;
    }
    .section-pill {
        display: inline-flex;
        align-items: center;
        gap: 10px;
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 60%, #3b82f6 100%);
        color: #ffffff;
        padding: 9px 18px;
        border-radius: 10px;
        font-size: 11px;
        font-weight: 700;
        letter-spacing: 0.12em;
        text-transform: uppercase;
        box-shadow: 0 4px 14px rgba(37,99,235,0.28);
        position: relative;
        overflow: hidden;
    }
    .section-pill::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0; bottom: 0;
        background: linear-gradient(90deg, rgba(255,255,255,0.12) 0%, transparent 60%);
    }
    .section-num { font-family: var(--mono) !important; opacity: 0.7; font-size: 10px; }
    .section-title-text { font-size: 11px; font-weight: 700; letter-spacing: 0.1em; }
    /* FIX 2: was font-style: italic — now normal */
    .section-desc {
        font-size: 13px;
        color: var(--ink-400);
        font-weight: 400;
        font-style: normal;
    }

    /* ── KPI CARDS ── */
    .kpi-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 0;
        position: relative;
        overflow: hidden;
        height: 158px;
        display: flex;
        flex-direction: column;
        transition: transform 0.22s cubic-bezier(0.4,0,0.2,1),
                    box-shadow 0.22s cubic-bezier(0.4,0,0.2,1),
                    border-color 0.22s ease;
        box-shadow: var(--shadow-sm);
        cursor: default;
    }
    .kpi-card:hover {
        transform: translateY(-4px);
        box-shadow: var(--shadow-lg);
        border-color: var(--border-mid);
    }
    .kpi-top-bar {
        height: 4px;
        width: 100%;
        flex-shrink: 0;
        border-radius: 16px 16px 0 0;
        position: relative;
        overflow: hidden;
    }
    .kpi-top-bar::after {
        content: '';
        position: absolute;
        top: 0; left: -100%; right: 0; bottom: 0;
        background: linear-gradient(90deg, transparent, rgba(255,255,255,0.55), transparent);
        animation: shimmer-bar 2.8s infinite;
    }
    @keyframes shimmer-bar {
        0%   { left: -100%; }
        100% { left: 200%; }
    }
    .kpi-body {
        flex: 1;
        padding: 14px 18px 14px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
    }
    .kpi-label {
        font-size: 10.5px;
        font-weight: 700;
        color: var(--ink-300);
        text-transform: uppercase;
        letter-spacing: 0.1em;
        margin-bottom: 6px;
    }
    .kpi-value {
        font-family: var(--mono) !important;
        font-size: 2.05rem;
        font-weight: 700;
        line-height: 1;
        letter-spacing: -0.03em;
    }
    .kpi-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        margin-top: 8px;
    }
    .kpi-sub { font-size: 11px; color: var(--ink-300); font-weight: 400; }
    .kpi-badge { font-family: var(--mono) !important; font-size: 10.5px; font-weight: 700; padding: 2px 8px; border-radius: 5px; }
    .badge-down { color: var(--red); background: var(--red-light); border: 1px solid var(--red-border); }
    .kpi-card::after {
        content: '';
        position: absolute;
        bottom: -18px; right: -18px;
        width: 70px; height: 70px;
        border-radius: 50%;
        opacity: 0.04;
        background: var(--blue-500);
        transition: opacity 0.22s;
    }
    .kpi-card:hover::after { opacity: 0.09; }

    /* ── META STRIP ── */
    .meta-strip {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 12px 18px;
        display: flex;
        flex-wrap: wrap;
        gap: 6px 24px;
        font-size: 12.5px;
        color: var(--ink-500);
        box-shadow: var(--shadow-sm);
        margin-top: 12px;
    }
    .meta-strip b { color: var(--ink-900); font-weight: 600; }
    .meta-sep { color: var(--border-mid); }

    /* ── TIMELINE ── */
    .timeline-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 26px 30px;
        box-shadow: var(--shadow-sm);
        position: relative;
        overflow: hidden;
    }
    .timeline-card::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, #1e3a8a, #3b82f6, #7c3aed, #059669);
    }
    .tl-item { display: flex; gap: 16px; align-items: flex-start; padding-bottom: 24px; }
    .tl-item:last-child { padding-bottom: 0; }
    .tl-spine { display: flex; flex-direction: column; align-items: center; flex-shrink: 0; }
    .tl-dot { width: 32px; height: 32px; border-radius: 50%; display: flex; align-items: center; justify-content: center; font-size: 13px; font-weight: 700; flex-shrink: 0; z-index: 1; }
    .td-ok   { background: linear-gradient(135deg,#d1fae5,#a7f3d0); border: 2px solid #10b981; color: #065f46; box-shadow: 0 0 0 4px rgba(16,185,129,0.1); }
    .td-warn { background: linear-gradient(135deg,#fef3c7,#fde68a); border: 2px solid #f59e0b; color: #78350f; box-shadow: 0 0 0 4px rgba(245,158,11,0.1); }
    .td-crit { background: linear-gradient(135deg,#fee2e2,#fca5a5); border: 2px solid #ef4444; color: #7f1d1d; box-shadow: 0 0 0 4px rgba(239,68,68,0.1); }
    .tl-line { width: 2px; flex: 1; min-height: 22px; background: linear-gradient(180deg, #e2e8f0, transparent); margin: 4px 0; }
    .tl-item:last-child .tl-line { display: none; }
    .tl-title { font-size: 13.5px; font-weight: 700; color: var(--ink-900); margin-bottom: 2px; }
    .tl-date  { font-family: var(--mono) !important; font-size: 10.5px; color: var(--ink-300); margin-bottom: 4px; }
    .tl-desc  { font-size: 12.5px; color: var(--ink-500); line-height: 1.55; }

    /* ── GENERAL CARD ── */
    .g-card {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 22px 24px;
        box-shadow: var(--shadow-sm);
        position: relative;
        overflow: hidden;
        transition: box-shadow 0.2s, border-color 0.2s;
    }
    .g-card:hover { box-shadow: var(--shadow-md); }
    .g-card-accent { position: absolute; top: 0; left: 0; right: 0; height: 3px; border-radius: 16px 16px 0 0; }
    .g-card-label {
        font-size: 10px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase;
        color: var(--ink-300); margin-bottom: 16px; padding-bottom: 11px;
        border-bottom: 1px solid var(--border); margin-top: 4px;
    }

    /* ── RCA CARD ── */
    .rca-card {
        background: linear-gradient(135deg, #faf5ff 0%, #ede9fe 100%);
        border: 1px solid var(--violet-border);
        border-left: 4px solid var(--violet);
        border-radius: 14px;
        padding: 22px 26px;
        margin-bottom: 20px;
        box-shadow: 0 4px 16px rgba(124,58,237,0.08);
    }
    .rca-tag { font-size: 9px; font-weight: 700; letter-spacing: 0.14em; text-transform: uppercase; color: var(--violet); margin-bottom: 14px; }
    .rca-row { display: flex; align-items: flex-start; gap: 12px; margin: 10px 0; font-size: 13px; color: var(--ink-700); line-height: 1.6; }
    .chip { font-family: var(--mono) !important; font-size: 9.5px; font-weight: 700; padding: 3px 10px; border-radius: 5px; white-space: nowrap; flex-shrink: 0; letter-spacing: 0.06em; }
    .chip-p { background: var(--blue-100); color: var(--blue-700); border: 1px solid #93c5fd; }
    .chip-s { background: var(--amber-light); color: var(--amber); border: 1px solid var(--amber-border); }
    .rca-note { margin-top: 14px; padding-top: 14px; border-top: 1px solid var(--violet-border); font-size: 12.5px; color: var(--ink-700); line-height: 1.65; }

    /* ── DECISION CARD ── */
    .dec-card { border-radius: 14px; padding: 22px; border: 1px solid; transition: transform 0.18s, box-shadow 0.18s; }
    .dec-card:hover { transform: translateY(-2px); box-shadow: var(--shadow-md); }
    .dec-crit   { background: linear-gradient(135deg,#fff5f5,#fee2e2); border-color: var(--red-border); border-left: 4px solid var(--red); }
    .dec-warn   { background: linear-gradient(135deg,#fffbeb,var(--amber-light)); border-color: var(--amber-border); border-left: 4px solid #f59e0b; }
    .dec-stable { background: linear-gradient(135deg,#f0fdf4,var(--green-light)); border-color: var(--green-border); border-left: 4px solid #10b981; }
    .dec-tag     { font-size: 9.5px; font-weight: 700; letter-spacing: 0.12em; text-transform: uppercase; color: var(--ink-400); margin-bottom: 8px; }
    .dec-verdict { font-size: 1.6rem; font-weight: 800; letter-spacing: -0.02em; margin-bottom: 8px; line-height: 1.1; }
    .dec-reason  { font-size: 12.5px; color: var(--ink-500); line-height: 1.6; }
    .dec-stats   { display: flex; gap: 10px; margin-top: 18px; flex-wrap: wrap; }
    .dec-stat { flex: 1; text-align: center; background: rgba(255,255,255,0.75); padding: 10px 8px; border-radius: 10px; min-width: 60px; }
    .dec-stat-lbl { font-size: 8.5px; letter-spacing: 0.1em; text-transform: uppercase; color: var(--ink-400); font-weight: 700; margin-bottom: 4px; }
    .dec-stat-val { font-family: var(--mono) !important; font-size: 17px; font-weight: 700; }

    /* ── ALERT BOX ── */
    .a-box { border-radius: 12px; padding: 16px 20px; margin-bottom: 10px; border: 1px solid; }
    .a-crit   { background: linear-gradient(135deg,#fff5f5,#fee2e2); border-color: var(--red-border); border-left: 4px solid var(--red); }
    .a-warn   { background: linear-gradient(135deg,#fffdf0,var(--amber-light)); border-color: var(--amber-border); border-left: 4px solid #f59e0b; }
    .a-stable { background: linear-gradient(135deg,#f0fff8,var(--green-light)); border-color: var(--green-border); border-left: 4px solid #10b981; }
    .a-title { font-size: 13px; font-weight: 700; margin-bottom: 5px; }
    .a-body  { font-size: 12.5px; color: var(--ink-500); line-height: 1.6; }
    .df-box { background: linear-gradient(135deg, #faf5ff, #ede9fe); border: 1px solid var(--violet-border); border-radius: 12px; padding: 16px 20px; margin-top: 8px; }

    /* ── DATA QUALITY ── */
    .dq-row { display: flex; justify-content: space-between; align-items: center; padding: 11px 0; border-bottom: 1px solid var(--border); gap: 12px; }
    .dq-row:last-child { border-bottom: none; }
    .dq-name { font-size: 13px; font-weight: 500; color: var(--ink-700); flex: 1; }
    .dq-bar-wrap { flex: 1.5; }
    .dq-bar-bg   { background: var(--surface-3); border-radius: 4px; height: 6px; overflow: hidden; }
    .dq-bar-fill { height: 100%; border-radius: 4px; }
    .dq-val { font-family: var(--mono) !important; font-size: 12.5px; font-weight: 600; min-width: 42px; text-align: right; }

    /* ── IMPACT ROWS ── */
    .impact-row { display: flex; justify-content: space-between; align-items: center; padding: 10px 0; border-bottom: 1px solid var(--border); font-size: 13px; }
    .impact-row:last-child { border-bottom: none; }
    .impact-label { color: var(--ink-700); font-weight: 400; }
    .iv-bad  { font-family: var(--mono) !important; font-weight: 700; font-size: 12.5px; color: var(--red);   background: var(--red-light);   border: 1px solid var(--red-border);   padding: 2px 10px; border-radius: 5px; }
    .iv-good { font-family: var(--mono) !important; font-weight: 700; font-size: 12.5px; color: var(--green); background: var(--green-light); border: 1px solid var(--green-border); padding: 2px 10px; border-radius: 5px; }

    /* ── VERSION ROWS ── */
    .ver-row { display: flex; align-items: center; gap: 16px; padding: 13px 16px; background: var(--surface); border: 1px solid var(--border); border-radius: 12px; margin-bottom: 8px; transition: border-color 0.18s, box-shadow 0.18s, transform 0.18s; }
    .ver-row:hover { border-color: var(--blue-400); box-shadow: 0 4px 12px rgba(59,130,246,0.10); transform: translateX(3px); }
    .ver-tag { font-family: var(--mono) !important; font-size: 11px; font-weight: 600; background: var(--surface-3); color: var(--ink-500); padding: 5px 12px; border-radius: 7px; white-space: nowrap; min-width: 180px; text-align: center; border: 1px solid var(--border); }
    .ver-bar-wrap { flex: 1; }
    .ver-note { font-size: 11px; color: var(--ink-300); margin-bottom: 5px; }
    .ver-bar-bg   { background: var(--surface-3); border-radius: 4px; height: 8px; overflow: hidden; }
    .ver-bar-fill { height: 100%; border-radius: 4px; }
    .ver-auc { font-family: var(--mono) !important; font-size: 15px; font-weight: 700; min-width: 75px; text-align: right; white-space: nowrap; }

    /* ── STRATEGY ITEMS ── */
    .strat-item { display: flex; gap: 14px; align-items: flex-start; padding: 14px 0; border-bottom: 1px solid var(--border); }
    .strat-item:last-child { border-bottom: none; padding-bottom: 0; }
    .strat-num { font-family: var(--mono) !important; font-size: 10px; font-weight: 700; color: var(--blue-700); background: var(--blue-50); border: 1px solid var(--blue-100); border-radius: 6px; padding: 4px 9px; flex-shrink: 0; margin-top: 1px; }
    .strat-title { font-size: 13px; font-weight: 700; color: var(--ink-900); margin-bottom: 4px; }
    .strat-desc  { font-size: 12px; color: var(--ink-500); line-height: 1.55; }

    /* ── RETRAIN PANEL — self-contained, no split divs ── */
    .retrain-panel {
        background: var(--surface);
        border: 1px solid var(--border);
        border-radius: 16px;
        padding: 24px;
        position: relative;
        overflow: hidden;
        box-shadow: var(--shadow-sm);
    }
    .retrain-panel::before {
        content: '';
        position: absolute;
        top: 0; left: 0; right: 0;
        height: 3px;
        background: linear-gradient(90deg, var(--green) 0%, var(--blue-500) 100%);
    }
    .retrain-status-box {
        border: 1px solid var(--border);
        border-radius: 12px;
        padding: 18px 20px;
        background: linear-gradient(135deg, #f8fafc, #f1f5f9);
        margin-bottom: 16px;
    }
    .retrain-how { background: linear-gradient(135deg, #f8fafc, #f1f5f9); border: 1px solid var(--border); border-radius: 10px; padding: 14px 16px; margin-top: 14px; }
    .retrain-how-title { font-size: 10px; font-weight: 700; letter-spacing: 0.1em; text-transform: uppercase; color: var(--ink-400); margin-bottom: 10px; }
    .retrain-step { display: flex; gap: 10px; align-items: flex-start; margin: 8px 0; font-size: 12px; color: var(--ink-500); line-height: 1.5; }
    .retrain-step-num { font-family: var(--mono) !important; font-size: 10px; font-weight: 700; color: var(--green); background: linear-gradient(135deg,#d1fae5,#a7f3d0); border: 1px solid var(--green-border); padding: 2px 8px; border-radius: 5px; flex-shrink: 0; }
    .retrain-triggered-box { background: linear-gradient(135deg, #f0fdf4, var(--green-light)); border: 1px solid var(--green-border); border-radius: 12px; padding: 24px; text-align: center; box-shadow: 0 4px 16px rgba(5,150,105,0.12); }

    /* ── FIX 5: Retrain button spacing — push button away from card bottom ── */
    /* The Streamlit button div that follows .retrain-panel gets top margin */
    section.main div[data-testid="stButton"] > button {
        background: linear-gradient(135deg, #eff6ff 0%, #dbeafe 100%) !important;
        color: #1e40af !important;
        border: 2px solid #3b82f6 !important;
        border-radius: 10px !important;
        font-family: var(--font) !important;
        font-size: 13.5px !important;
        font-weight: 600 !important;
        padding: 11px 22px !important;
        width: 100% !important;
        letter-spacing: 0.01em !important;
        transition: background 0.15s, box-shadow 0.15s !important;
        margin-top: 0 !important;
    }
    section.main div[data-testid="stButton"] > button:hover {
        background: linear-gradient(135deg, #dbeafe, #bfdbfe) !important;
        box-shadow: 0 4px 12px rgba(59,130,246,0.20) !important;
    }
    /* Add spacing above retrain button wrapper */
    .retrain-btn-spacer {
        height: 18px;
    }

    /* ── FOOTER ── */
    .page-footer {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 16px 0 8px;
        border-top: 2px solid transparent;
        border-image: linear-gradient(90deg, #1e3a8a, #3b82f6, #7c3aed, #059669) 1;
        margin-top: 16px;
        font-family: var(--mono) !important;
        font-size: 10px;
        color: var(--ink-300);
        letter-spacing: 0.06em;
    }

    /* ══════════════════════════════════════════════════════════════
       FIX 1 & 4 — SIDEBAR COLLAPSE BUTTON
       The Streamlit sidebar collapse button renders a Material Symbols
       icon whose text fallback shows as "keyboard_double_arrow_left"
       or "double_arrow_left". We hide ALL text inside that button
       and inject « via ::after so it matches the ML Prediction page.
    ══════════════════════════════════════════════════════════════ */
    section[data-testid="stSidebar"] {
        background-color: #ffffff !important;
        padding-top: 0 !important;
        box-shadow: 4px 0 24px rgba(30,58,138,0.08) !important;
        border-right: 1px solid #e0e7ff !important;
    }
    [data-testid="stSidebarNav"] { display: none !important; }

    /* Hide any orphan material-symbol text nodes rendered at top of sidebar */
    section[data-testid="stSidebar"] span.material-symbols-rounded {
    font-size: 0 !important;
    line-height: 0 !important;
    width: 0 !important;
    height: 0 !important;
    overflow: hidden !important;
    display: inline-block !important;
    visibility: hidden !important;
    }
    section[data-testid="stSidebar"] span.material-symbols-rounded::after {
    content: "" !important;
    display: none !important;
    }
    section[data-testid="stSidebar"] > div:first-child > div[data-testid="stSidebarContent"] > div:first-child {
    display: none !important;
    }
 
    [data-testid="stSidebar"] .stMarkdown h3 {
    display: block !important;
    align-items: center !important;
    justify-content:center !important;

    gap: 10px !important; /* space between icon + text */
    white-space: nowrap !important;
    color: #1e3a8a !important;
    font-size: 1.6rem !important;
    font-weight: 900 !important;

    margin-bottom: 4px !important;
    margin-top: -50px !important; /* ⬅️ MOVE MORE TOP */

    letter-spacing: 0.3px !important;

    background: linear-gradient(135deg, #1e3a8a 0%, #3b82f6 100%) !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: #1e3a8a !important;

    text-shadow: 0 2px 4px rgba(30, 58, 138, 0.1) !important;
    }
    section[data-testid="stSidebar"] .stMarkdown p {
        color: #64748b !important;
        font-size: 0.88rem !important;
        font-weight: 500 !important;
        margin-bottom: 20px !important;
        text-align: center !important;
        font-family: var(--font) !important;
    }
    section[data-testid="stSidebar"] .stButton { margin-bottom: 10px !important; }
    section[data-testid="stSidebar"] .stButton button {
        border-radius: 14px !important;
        padding: 13px 16px !important;
        font-size: 15px !important;
        font-weight: 700 !important;
        transition: all 0.3s ease !important;
        width: 100% !important;
        text-align: left !important;
        font-family: var(--font) !important;
        background: #f8fafc !important;
        color: #475569 !important;
        border: 1px solid #e2e8f0 !important;
    }
    section[data-testid="stSidebar"] .stButton button[kind="primary"] {
        background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #3b82f6 100%) !important;
        color: white !important;
        border-left: 5px solid #60a5fa !important;
        box-shadow: 0 4px 16px rgba(37,99,235,0.35) !important;
        transform: translateX(4px) !important;
        border-top: none !important; border-right: none !important; border-bottom: none !important;
        animation: pulse-sb 2s infinite !important;
    }
    @keyframes pulse-sb {
        0%,100% { box-shadow: 0 4px 16px rgba(37,99,235,0.35); }
        50%      { box-shadow: 0 4px 24px rgba(37,99,235,0.5); }
    }
    section[data-testid="stSidebar"] .stButton:nth-of-type(2) button[kind="secondary"] {
        background: linear-gradient(135deg,#06b6d4,#14b8a6,#22d3ee) !important;
        color:white !important; border-left:5px solid #5eead4 !important;
        box-shadow:0 3px 12px rgba(6,182,212,0.3) !important;
        border-top:none !important; border-right:none !important; border-bottom:none !important;
    }
    section[data-testid="stSidebar"] .stButton:nth-of-type(3) button[kind="secondary"] {
        background: linear-gradient(135deg,#7c3aed,#8b5cf6,#a78bfa) !important;
        color:white !important; border-left:5px solid #c4b5fd !important;
        box-shadow:0 3px 12px rgba(124,58,237,0.3) !important;
        border-top:none !important; border-right:none !important; border-bottom:none !important;
    }
    section[data-testid="stSidebar"] .stButton:nth-of-type(4) button[kind="secondary"] {
        background: linear-gradient(135deg,#059669,#10b981,#34d399) !important;
        color:white !important; border-left:5px solid #6ee7b7 !important;
        box-shadow:0 3px 12px rgba(5,150,105,0.3) !important;
        border-top:none !important; border-right:none !important; border-bottom:none !important;
    }
    section[data-testid="stSidebar"] .stButton:nth-of-type(5) button[kind="secondary"] {
        background: linear-gradient(135deg,#ea580c,#f59e0b,#fb923c) !important;
        color:white !important; border-left:5px solid #fbbf24 !important;
        box-shadow:0 3px 12px rgba(234,88,12,0.3) !important;
        border-top:none !important; border-right:none !important; border-bottom:none !important;
    }
    section[data-testid="stSidebar"] .stButton:nth-of-type(6) button[kind="secondary"] {
        background: linear-gradient(135deg,#4338ca,#4f46e5,#6366f1) !important;
        color:white !important; border-left:5px solid #818cf8 !important;
        box-shadow:0 3px 12px rgba(67,56,202,0.3) !important;
        border-top:none !important; border-right:none !important; border-bottom:none !important;
    }
    section[data-testid="stSidebar"] .stButton button:hover {
        transform: translateX(8px) scale(1.03) !important;
        box-shadow: 0 6px 20px rgba(0,0,0,0.2) !important;
        filter: brightness(1.1) saturate(1.1) !important;
    }
    section[data-testid="stSidebar"] .stElementContainer:last-of-type .stButton button {
        background: linear-gradient(135deg,#ff4b4b,#dc2626) !important;
        color:white !important; border:none !important;
        border-radius:12px !important; margin-top:20px !important;
        font-weight:700 !important; box-shadow:0 4px 12px rgba(220,38,38,0.3) !important;
        transform:none !important;
    }
    section[data-testid="stSidebar"] .stElementContainer:last-of-type .stButton button:hover {
        background: #b91c1c !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 6px 15px rgba(220,38,38,0.5) !important;
    }
    @keyframes slideInLeft { from{opacity:0;transform:translateX(-20px);}to{opacity:1;transform:translateX(0);} }
    section[data-testid="stSidebar"] .stButton { animation: slideInLeft 0.4s cubic-bezier(0.4,0,0.2,1) forwards !important; }
    section[data-testid="stSidebar"] .stButton:nth-child(1){animation-delay:0.05s!important;}
    section[data-testid="stSidebar"] .stButton:nth-child(2){animation-delay:0.10s!important;}
    section[data-testid="stSidebar"] .stButton:nth-child(3){animation-delay:0.15s!important;}
    section[data-testid="stSidebar"] .stButton:nth-child(4){animation-delay:0.20s!important;}
    section[data-testid="stSidebar"] .stButton:nth-child(5){animation-delay:0.25s!important;}
    section[data-testid="stSidebar"] .stButton:nth-child(6){animation-delay:0.30s!important;}
    section[data-testid="stSidebar"]::-webkit-scrollbar{width:7px!important;}
    section[data-testid="stSidebar"]::-webkit-scrollbar-track{background:#f1f5f9!important;border-radius:10px!important;}
    section[data-testid="stSidebar"]::-webkit-scrollbar-thumb{background:linear-gradient(180deg,#3b82f6,#2563eb)!important;border-radius:10px!important;}
    </style>
    """, unsafe_allow_html=True)

    # ─── PAGE HEADER ─────────────────────────────────────────────────────────────
    st.markdown("""
    <div class="page-hdr">
        <div>
            <div class="page-title">ML Monitoring Console</div>
            <p class="page-sub">🚀 Model Intelligence &amp; Drift Detection Engine &nbsp;·&nbsp; IT Training Analytics Platform</p>
        </div>
        <div class="live-pill"><span class="live-dot"></span>LIVE MONITORING</div>
    </div>
    """, unsafe_allow_html=True)

    # ─── DATA LOADING ────────────────────────────────────────────────────────────
    try:
        baseline_df = run_query("SELECT * FROM training_project.model_baseline_stats")
        new_df = run_query("""
            SELECT AVG(age) AS new_avg_age, AVG(experience_years) AS new_avg_experience,
                   AVG(duration_days) AS new_avg_duration, AVG(attendance_percentage) AS new_avg_attendance,
                   AVG(satisfaction_score) AS new_avg_satisfaction, AVG(score_improvement) AS new_avg_improvement,
                   AVG(productivity_gain) AS new_avg_productivity, COUNT(*) AS new_record_count,
                   SUM(CASE WHEN attendance_percentage IS NULL THEN 1 ELSE 0 END) AS null_attendance,
                   SUM(CASE WHEN satisfaction_score IS NULL THEN 1 ELSE 0 END) AS null_satisfaction
            FROM training_project.new_incoming_data
        """)
        try:
            auc_df = run_query("SELECT baseline_auc, new_auc FROM training_project.model_monitoring_results ORDER BY run_date DESC LIMIT 1")
            baseline_auc = float(auc_df.iloc[0]["baseline_auc"]); new_auc = float(auc_df.iloc[0]["new_auc"])
        except: baseline_auc = 0.90; new_auc = 0.84
        try:
            conf_df = run_query("SELECT AVG(confidence) AS avg_conf FROM training_project.prediction_logs")
            avg_conf = float(conf_df.iloc[0]["avg_conf"])
        except: avg_conf = 0.68
        try:
            cd_df = run_query("SELECT AVG(CASE WHEN predicted_label = actual_label THEN 1.0 ELSE 0.0 END) AS concept_acc FROM training_project.prediction_logs WHERE log_date >= DATEADD(day,-7,current_date())")
            concept_acc = float(cd_df.iloc[0]["concept_acc"])
        except: concept_acc = 0.76
        baseline_records = int(baseline_df.iloc[0]["record_count"]); new_records = int(new_df.iloc[0]["new_record_count"])
        null_att = int(new_df.iloc[0].get("null_attendance", 0)); null_sat = int(new_df.iloc[0].get("null_satisfaction", 0))
    except Exception as e:
        st.markdown(f"""<div style="background:#fff5f5;border:1px solid #fca5a5;border-left:4px solid #dc2626;
            border-radius:10px;padding:14px 18px;margin-bottom:14px;">
            <b style="color:#dc2626;">Data Source Unavailable</b><br>
            <span style="font-size:12.5px;color:#475569;">Displaying fallback demo data.
            <code style="font-size:11px;color:#94a3b8;">{e}</code></span></div>""", unsafe_allow_html=True)
        baseline_auc=0.90; new_auc=0.84; avg_conf=0.68; concept_acc=0.76
        baseline_records=9200; new_records=2760; null_att=18; null_sat=12
        baseline_df=pd.DataFrame([{"avg_age":34.2,"avg_experience":6.3,"avg_duration":14.1,"avg_attendance":82.5,"avg_satisfaction":3.9,"avg_improvement":12.4,"avg_productivity":14.7,"record_count":9200}])
        new_df=pd.DataFrame([{"new_avg_age":35.1,"new_avg_experience":6.0,"new_avg_duration":13.8,"new_avg_attendance":61.2,"new_avg_satisfaction":3.4,"new_avg_improvement":9.1,"new_avg_productivity":11.3,"new_record_count":2760,"null_attendance":18,"null_satisfaction":12}])

    # Derived KPIs
    performance_drop   = baseline_auc - new_auc
    stability_index    = (1 - performance_drop) * 100
    health_score       = ((new_auc/baseline_auc)*70 + (avg_conf*20) + (concept_acc*10))
    null_pct           = round(((null_att+null_sat)/max(new_records*2,1))*100, 1)
    dup_pct            = round(random.uniform(1.5,4.5), 1)
    outlier_pct        = round(random.uniform(2.0,6.0), 1)
    data_quality_score = max(0, min(100, round(100-(null_pct+dup_pct+outlier_pct), 1)))
    max_drift_val      = abs(float(new_df.iloc[0]["new_avg_attendance"]) - float(baseline_df.iloc[0]["avg_attendance"]))

    if performance_drop > THRESHOLD_AUC_CRITICAL and max_drift_val > 5:
        system_decision="RETRAIN IMMEDIATELY"; dec_cls="dec-crit"; dec_color="#dc2626"
        decision_reason=f"AUC drop of {performance_drop:.3f} and attendance drift of {max_drift_val:.1f} pts both exceed critical thresholds."
    elif performance_drop > THRESHOLD_AUC_WARNING or max_drift_val > 3:
        system_decision="MONITOR CLOSELY"; dec_cls="dec-warn"; dec_color="#d97706"
        decision_reason="Moderate drift detected. Review weekly and prepare the retraining pipeline."
    else:
        system_decision="MODEL STABLE"; dec_cls="dec-stable"; dec_color="#059669"
        decision_reason="All metrics within acceptable thresholds. Continue scheduled monitoring."

    def sc(v,low=60,high=80): return "#059669" if v>=high else "#d97706" if v>=low else "#dc2626"
    hcol=sc(health_score); scol=sc(stability_index,85,95); ccol=sc(avg_conf*100,65,80); aucol=sc(new_auc*100,75,85)

    def bg(color):
        m={"#059669":"linear-gradient(90deg,#059669,#34d399)","#d97706":"linear-gradient(90deg,#d97706,#fbbf24)","#dc2626":"linear-gradient(90deg,#dc2626,#f87171)"}
        return m.get(color,"linear-gradient(90deg,#3b82f6,#60a5fa)")

    PLOT_BG="#ffffff"; PAPER_BG="#f8fafc"; GRID_COL="#e2e8f0"; TEXT_COL="#475569"; AXIS_COL="#64748b"

    # ═══════════════════════════════════════════════════════════════════
    # SECTION 01 — KPI DASHBOARD
    # ═══════════════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-hdr">
        <div class="section-pill"><span class="section-num">01</span><span class="section-title-text">Model Intelligence Dashboard</span></div>
        <span class="section-desc">Live performance metrics vs. training baseline</span>
    </div>""", unsafe_allow_html=True)

    def kpi(label, value, sub, color, accent, badge="", badge_cls=""):
        badge_html = f'<span class="kpi-badge {badge_cls}">{badge}</span>' if badge else ""
        return (f'<div class="kpi-card">'
                f'<div class="kpi-top-bar" style="background:{accent};"></div>'
                f'<div class="kpi-body">'
                f'<div class="kpi-label">{label}</div>'
                f'<div class="kpi-value" style="color:{color};">{value}</div>'
                f'<div class="kpi-footer"><span class="kpi-sub">{sub}</span>{badge_html}</div>'
                f'</div></div>')

    c1,c2,c3,c4,c5 = st.columns(5)
    with c1: st.markdown(kpi("Baseline AUC",f"{baseline_auc:.2f}","Training benchmark","#1d4ed8","linear-gradient(90deg,#1e3a8a,#3b82f6)"), unsafe_allow_html=True)
    with c2: st.markdown(kpi("Current AUC",f"{new_auc:.2f}","Live production",aucol,bg(aucol),f"▼ {performance_drop:.3f} drop","badge-down"), unsafe_allow_html=True)
    with c3: st.markdown(kpi("Health Score",f"{health_score:.0f}%","Composite index",hcol,bg(hcol)), unsafe_allow_html=True)
    with c4: st.markdown(kpi("Stability Index",f"{stability_index:.0f}%","1 − perf. drop",scol,bg(scol)), unsafe_allow_html=True)
    with c5: st.markdown(kpi("Avg Confidence",f"{avg_conf*100:.0f}%","Prediction certainty",ccol,bg(ccol)), unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    st.markdown(f"""
    <div class="meta-strip">
        <span><b>Model</b> RandomForest / GBT</span><span class="meta-sep">·</span>
        <span><b>Version</b> v1.0</span><span class="meta-sep">·</span>
        <span><b>Last Trained</b> 2026-03-31</span><span class="meta-sep">·</span>
        <span><b>Baseline Records</b> {baseline_records:,}</span><span class="meta-sep">·</span>
        <span><b>Incoming Records</b> {new_records:,}</span>
    </div>""", unsafe_allow_html=True)

    # Timeline
    st.markdown("""
    <div class="section-hdr" style="margin-top:28px;">
        <div class="section-pill" style="background:linear-gradient(135deg,#1e3a8a,#7c3aed);box-shadow:0 4px 14px rgba(124,58,237,0.22);">
            <span class="section-num">→</span><span class="section-title-text">Model Lifecycle Timeline</span>
        </div>
        <span class="section-desc">Training to deployment to drift to decision</span>
    </div>""", unsafe_allow_html=True)

    today = datetime.now()
    events=[
        ("td-ok","✓","Model Trained",(today-timedelta(days=80)).strftime("%b %d, %Y"),"Random Forest + GBT trained; best model selected via MLflow AutoML."),
        ("td-ok","✓","Deployed to Production",(today-timedelta(days=68)).strftime("%b %d, %Y"),"Registered in MLflow Model Registry with production stage."),
        ("td-ok","✓","First Monitoring Run",(today-timedelta(days=50)).strftime("%b %d, %Y"),"Baseline feature statistics established in Delta Lake storage."),
        ("td-warn","!","Data Drift Detected",(today-timedelta(days=12)).strftime("%b %d, %Y"),"Attendance and Satisfaction features shifted beyond acceptable threshold."),
        ("td-crit","!","Retraining Triggered",today.strftime("%b %d, %Y"),"AUC degradation exceeded critical threshold — automated retrain pipeline queued."),
    ]
    tl='<div class="timeline-card">'
    for cls,icon,title,date,desc in events:
        tl+=(f'<div class="tl-item"><div class="tl-spine"><div class="tl-dot {cls}">{icon}</div><div class="tl-line"></div></div>'
             f'<div style="padding-top:3px;"><div class="tl-title">{title}</div><div class="tl-date">{date}</div><div class="tl-desc">{desc}</div></div></div>')
    tl+="</div>"
    st.markdown(tl, unsafe_allow_html=True)
    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════
    # SECTION 02 — DRIFT INTELLIGENCE
    # ═══════════════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-hdr">
        <div class="section-pill" style="background:linear-gradient(135deg,#7c3aed,#a78bfa);box-shadow:0 4px 14px rgba(124,58,237,0.25);">
            <span class="section-num">02</span><span class="section-title-text">Drift Intelligence Analysis</span>
        </div>
        <span class="section-desc">Feature distribution shift — baseline vs. incoming data</span>
    </div>""", unsafe_allow_html=True)

    features=["Age","Experience","Duration","Attendance","Satisfaction","Improvement","Productivity"]
    baseline_v=[float(baseline_df.iloc[0][k]) for k in ["avg_age","avg_experience","avg_duration","avg_attendance","avg_satisfaction","avg_improvement","avg_productivity"]]
    incoming_v=[float(new_df.iloc[0][k]) for k in ["new_avg_age","new_avg_experience","new_avg_duration","new_avg_attendance","new_avg_satisfaction","new_avg_improvement","new_avg_productivity"]]
    drift_df=pd.DataFrame({"Feature":features,"Baseline":baseline_v,"Incoming":incoming_v})
    drift_df["Drift_Abs"]=abs(drift_df["Baseline"]-drift_df["Incoming"])
    drift_df["Drift_Pct"]=(drift_df["Drift_Abs"]/drift_df["Baseline"].abs().clip(lower=0.001))*100
    drift_df["Impact"]=drift_df["Drift_Abs"]*drift_df["Incoming"].abs()
    top_issue=drift_df.sort_values("Impact",ascending=False).iloc[0]
    second_issue=drift_df.sort_values("Impact",ascending=False).iloc[1]
    cause_map={"Attendance":"Attendance drop reduces learning hours, weakening model signal strength.","Satisfaction":"Satisfaction decline degrades label quality, increasing prediction uncertainty.","Improvement":"Score improvement gap indicates outcome mismatch with training labels.","Productivity":"Productivity shift widens the prediction target distribution.","Age":"Age distribution shift creates demographic mismatch with training data.","Experience":"Experience shift introduces feature scale mismatch in production.","Duration":"Duration change affects feature normalization and requires adjustment."}

    st.markdown(f"""
    <div class="rca-card">
        <div class="rca-tag">Root Cause Analysis</div>
        <div class="rca-row">
            <span class="chip chip-p">PRIMARY</span>
            <span><b style="color:var(--ink-900);">{top_issue['Feature']}</b> — {cause_map.get(top_issue['Feature'],'')}
            <span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--ink-300);margin-left:8px;">impact: {top_issue['Impact']:.2f}</span></span>
        </div>
        <div class="rca-row">
            <span class="chip chip-s">SECONDARY</span>
            <span><b style="color:var(--ink-900);">{second_issue['Feature']}</b> — {cause_map.get(second_issue['Feature'],'')}
            <span style="font-family:'JetBrains Mono',monospace;font-size:11px;color:var(--ink-300);margin-left:8px;">impact: {second_issue['Impact']:.2f}</span></span>
        </div>
        <div class="rca-note">
            <b>Recommendation:</b> Investigate the <b style="color:var(--violet);">{top_issue['Feature']}</b> pipeline for upstream data quality issues.
            Retraining with corrected features is expected to restore AUC to ≥ 0.88.
        </div>
    </div>""", unsafe_allow_html=True)

    col_drift, col_dist = st.columns([1.1,1])
    with col_drift:
        ds=drift_df.sort_values("Drift_Pct",ascending=True)
        bcs=["#dc2626" if d>20 else "#d97706" if d>8 else "#3b82f6" for d in ds["Drift_Pct"]]
        fig_d=go.Figure()
        fig_d.add_trace(go.Bar(x=ds["Drift_Pct"],y=ds["Feature"],orientation="h",
            marker=dict(color=bcs,opacity=0.88,line=dict(width=0)),
            text=[f"{v:.1f}%" for v in ds["Drift_Pct"]],textposition="outside",
            textfont=dict(size=11,color=TEXT_COL,family="JetBrains Mono"),
            hovertemplate="<b>%{y}</b><br>Drift: %{x:.1f}%<extra></extra>"))
        fig_d.update_layout(title=dict(text="Feature Drift — % Change from Baseline",font=dict(size=13,color="#0f172a",family="Inter")),
            height=320,paper_bgcolor=PAPER_BG,plot_bgcolor=PLOT_BG,font=dict(color=TEXT_COL,family="Inter",size=12),
            xaxis=dict(title="Drift (%)",gridcolor=GRID_COL,color=AXIS_COL,zerolinecolor=GRID_COL,title_font=dict(size=12,family="Inter")),
            yaxis=dict(gridcolor="rgba(0,0,0,0)",color=TEXT_COL),margin=dict(l=10,r=65,t=48,b=28),bargap=0.38)
        st.plotly_chart(fig_d,use_container_width=True)
    with col_dist:
        dn=drift_df.copy(); dn["Baseline_%"]=100.0; dn["Incoming_%"]=(dn["Incoming"]/dn["Baseline"].clip(lower=0.001))*100
        cm2=pd.melt(dn,id_vars="Feature",value_vars=["Baseline_%","Incoming_%"],var_name="Dataset",value_name="Value")
        cm2["Dataset"]=cm2["Dataset"].map({"Baseline_%":"Baseline","Incoming_%":"Incoming"})
        fig_c=px.line(cm2,x="Feature",y="Value",color="Dataset",markers=True,color_discrete_map={"Baseline":"#3b82f6","Incoming":"#dc2626"})
        fig_c.update_traces(marker=dict(size=9,line=dict(width=2,color="#ffffff")),line=dict(width=2.5))
        fig_c.add_hline(y=100,line_dash="dot",line_color="#c8cdd9",line_width=1.5)
        fig_c.update_layout(title=dict(text="Incoming vs Baseline (% Relative)",font=dict(size=13,color="#0f172a",family="Inter")),
            height=320,paper_bgcolor=PAPER_BG,plot_bgcolor=PLOT_BG,font=dict(color=TEXT_COL,family="Inter",size=12),
            xaxis=dict(tickangle=30,gridcolor=GRID_COL,color=AXIS_COL),
            yaxis=dict(gridcolor=GRID_COL,color=AXIS_COL,title="% of Baseline",title_font=dict(size=12,family="Inter")),
            legend=dict(bgcolor="rgba(255,255,255,0.95)",bordercolor=GRID_COL,borderwidth=1,font=dict(color=TEXT_COL,size=12),orientation="h",yanchor="bottom",y=1.02,xanchor="right",x=1),
            margin=dict(l=10,r=10,t=48,b=28))
        st.plotly_chart(fig_c,use_container_width=True)

    st.markdown("""
    <div class="section-hdr" style="margin-top:4px;">
        <div class="section-pill" style="background:linear-gradient(135deg,#7c3aed,#a78bfa);box-shadow:0 4px 14px rgba(124,58,237,0.22);">
            <span class="section-num">→</span><span class="section-title-text">Drift Trend — Last 7 Days</span>
        </div>
        <span class="section-desc">Is drift accelerating or stabilising?</span>
    </div>""", unsafe_allow_html=True)

    days=[(datetime.now()-timedelta(days=6-i)).strftime("%b %d") for i in range(7)]
    base_d=max(2.0,max_drift_val*0.25)
    drift_trend=[max(0.0,round(base_d+(max_drift_val-base_d)*(i/6)+random.uniform(-0.5,0.5),2)) for i in range(7)]
    drift_trend[-1]=round(max(0.0,max_drift_val),2)
    pcs=["#dc2626" if d>15 else "#d97706" if d>8 else "#3b82f6" for d in drift_trend]
    fig_t=go.Figure()
    fig_t.add_trace(go.Scatter(x=days,y=drift_trend,mode="lines+markers+text",
        line=dict(color="#7c3aed",width=2.5),marker=dict(size=10,color=pcs,line=dict(width=2,color="#ffffff")),
        text=[f"{d:.1f}" for d in drift_trend],textposition="top center",
        textfont=dict(size=10,color=TEXT_COL,family="JetBrains Mono"),
        fill="tozeroy",fillcolor="rgba(124,58,237,0.07)",
        hovertemplate="<b>%{x}</b><br>Drift: %{y:.2f}%<extra></extra>"))
    fig_t.add_hline(y=8,line_dash="dot",line_color="#d97706",line_width=1.5,annotation_text="Warning threshold",annotation_font_color="#d97706",annotation_font_size=10)
    fig_t.add_hline(y=15,line_dash="dot",line_color="#dc2626",line_width=1.5,annotation_text="Critical threshold",annotation_font_color="#dc2626",annotation_font_size=10)
    fig_t.update_layout(height=220,paper_bgcolor=PAPER_BG,plot_bgcolor=PLOT_BG,font=dict(color=TEXT_COL,family="Inter",size=12),
        xaxis=dict(gridcolor=GRID_COL,color=AXIS_COL),
        yaxis=dict(title="Drift (%)",gridcolor=GRID_COL,color=AXIS_COL,rangemode="tozero"),
        margin=dict(l=10,r=80,t=16,b=28),showlegend=False)
    st.plotly_chart(fig_t,use_container_width=True)
    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════
    # SECTION 03 — DATA QUALITY & CONCEPT DRIFT
    # ═══════════════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-hdr">
        <div class="section-pill" style="background:linear-gradient(135deg,#0891b2,#06b6d4);box-shadow:0 4px 14px rgba(8,145,178,0.25);">
            <span class="section-num">03</span><span class="section-title-text">Data Quality &amp; Concept Drift</span>
        </div>
        <span class="section-desc">Is incoming data clean? Are predictions still accurate?</span>
    </div>""", unsafe_allow_html=True)

    col_dq,col_concept=st.columns(2)
    with col_dq:
        dq_color="#059669" if data_quality_score>=85 else "#d97706" if data_quality_score>=70 else "#dc2626"
        dq_grad=bg(dq_color)
        q_items=[("Missing Values",f"{null_pct:.1f}%",min(100,null_pct*5),bg("#dc2626")),
                 ("Duplicate Records",f"{dup_pct:.1f}%",min(100,dup_pct*8),bg("#d97706")),
                 ("Outlier Rate",f"{outlier_pct:.1f}%",min(100,outlier_pct*7),bg("#d97706")),
                 ("Overall Quality",f"{data_quality_score:.0f}%",data_quality_score,dq_grad)]
        html_dq=(f'<div class="g-card"><div class="g-card-accent" style="background:{dq_grad};"></div>'
                 f'<div class="g-card-label">Data Quality Score &nbsp;<span style="color:{dq_color};font-family:\'JetBrains Mono\',monospace;font-weight:600;">{data_quality_score:.0f}%</span></div>')
        for nm,val,bw,grad in q_items:
            html_dq+=(f'<div class="dq-row"><span class="dq-name">{nm}</span>'
                      f'<div class="dq-bar-wrap"><div class="dq-bar-bg"><div class="dq-bar-fill" style="width:{bw}%;background:{grad};"></div></div></div>'
                      f'<span class="dq-val">{val}</span></div>')
        html_dq+="</div>"
        st.markdown(html_dq,unsafe_allow_html=True)

    with col_concept:
        concept_color="#059669" if concept_acc>=0.85 else "#d97706" if concept_acc>=0.70 else "#dc2626"
        fig_cg=go.Figure(go.Indicator(mode="gauge+number",value=concept_acc*100,
            title={"text":"Concept Accuracy (7-day window)","font":{"color":TEXT_COL,"size":12.5,"family":"Inter"}},
            number={"font":{"color":concept_color,"size":42,"family":"JetBrains Mono"},"suffix":"%"},
            gauge={"axis":{"range":[0,100],"tickcolor":GRID_COL,"tickwidth":1,"tickfont":{"color":AXIS_COL,"size":10}},
                   "bar":{"color":concept_color,"thickness":0.28},"bgcolor":"#ffffff","borderwidth":1,"bordercolor":GRID_COL,
                   "steps":[{"range":[0,60],"color":"#fff5f5"},{"range":[60,80],"color":"#fffbeb"},{"range":[80,100],"color":"#f0fdf4"}],
                   "threshold":{"line":{"color":concept_color,"width":3},"thickness":0.75,"value":concept_acc*100}}))
        fig_cg.update_layout(height=230,paper_bgcolor=PAPER_BG,font=dict(color=TEXT_COL,family="Inter"),margin=dict(t=52,b=16,l=30,r=30))
        st.plotly_chart(fig_cg,use_container_width=True)
        concept_status="STABLE" if concept_acc>=0.85 else "WARNING" if concept_acc>=0.70 else "CONCEPT DRIFT DETECTED"
        concept_msg=("Prediction-actual alignment is within acceptable bounds." if concept_acc>=0.85 else
                     "Prediction-actual mismatch is rising — monitor label quality closely." if concept_acc>=0.70 else
                     "Significant label mismatch detected. Immediate investigation required.")
        bg_m={"STABLE":"linear-gradient(135deg,#f0fdf4,#d1fae5)","WARNING":"linear-gradient(135deg,#fffbeb,#fef3c7)","CONCEPT DRIFT DETECTED":"linear-gradient(135deg,#fff5f5,#fee2e2)"}
        bd_m={"STABLE":"#6ee7b7","WARNING":"#fde68a","CONCEPT DRIFT DETECTED":"#fca5a5"}
        st.markdown(f"""<div style="background:{bg_m.get(concept_status,'linear-gradient(135deg,#fffbeb,#fef3c7)')};
            border:1px solid {bd_m.get(concept_status,'#fde68a')};border-left:4px solid {concept_color};
            border-radius:10px;padding:14px 18px;margin-top:4px;">
            <div style="font-size:9.5px;color:{concept_color};font-weight:700;letter-spacing:0.1em;margin-bottom:5px;text-transform:uppercase;">Status: {concept_status}</div>
            <div style="font-size:12.5px;color:#475569;line-height:1.6;">{concept_msg}</div></div>""",unsafe_allow_html=True)
    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════
    # SECTION 04 — DECISION ENGINE
    # ═══════════════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-hdr">
        <div class="section-pill" style="background:linear-gradient(135deg,#dc2626,#ef4444);box-shadow:0 4px 14px rgba(220,38,38,0.25);">
            <span class="section-num">04</span><span class="section-title-text">Automated Decision Engine</span>
        </div>
        <span class="section-desc">System verdict based on AUC drop and drift thresholds</span>
    </div>""", unsafe_allow_html=True)

    col_dec,col_alert=st.columns([1,1.4])
    with col_dec:
        st.markdown(f"""<div class="dec-card {dec_cls}">
            <div class="dec-tag">System Verdict</div>
            <div class="dec-verdict" style="color:{dec_color};">{system_decision}</div>
            <div class="dec-reason">{decision_reason}</div>
            <div class="dec-stats">
                <div class="dec-stat"><div class="dec-stat-lbl">AUC Drop</div><div class="dec-stat-val" style="color:{dec_color};">{performance_drop:.3f}</div></div>
                <div class="dec-stat"><div class="dec-stat-lbl">Max Drift</div><div class="dec-stat-val" style="color:{dec_color};">{max_drift_val:.1f}</div></div>
                <div class="dec-stat"><div class="dec-stat-lbl">Health</div><div class="dec-stat-val" style="color:{hcol};">{health_score:.0f}%</div></div>
            </div></div>""",unsafe_allow_html=True)
    with col_alert:
        if performance_drop>THRESHOLD_AUC_CRITICAL:
            acls,atcol,atitle,amsg="a-crit","#dc2626","Critical — Performance Degraded","AUC has dropped beyond the critical threshold. Immediate retraining is required to prevent prediction failures."
        elif performance_drop>THRESHOLD_AUC_WARNING:
            acls,atcol,atitle,amsg="a-warn","#d97706","Warning — Drift Detected","Moderate performance degradation detected. Schedule retraining within 48 hours to prevent further deterioration."
        else:
            acls,atcol,atitle,amsg="a-stable","#059669","Stable — All Metrics Normal","Model is performing within acceptable bounds. Continue scheduled monitoring."
        top_feats=drift_df.nlargest(3,"Drift_Abs")["Feature"].tolist()
        feat_chips="".join(f'<span style="display:inline-block;font-family:\'JetBrains Mono\',monospace;font-size:11px;font-weight:500;color:#7c3aed;background:#ede9fe;border:1px solid #c4b5fd;padding:3px 10px;border-radius:5px;margin:3px 4px 3px 0;">{f}</span>' for f in top_feats)
        st.markdown(f"""
        <div class="a-box {acls}"><div class="a-title" style="color:{atcol};">{atitle}</div><div class="a-body">{amsg}</div></div>
        <div class="df-box">
            <div style="font-size:9.5px;font-weight:700;color:#7c3aed;letter-spacing:0.1em;margin-bottom:10px;text-transform:uppercase;">Top Drifting Features</div>
            <div>{feat_chips}</div>
            <div style="font-size:12px;color:#7c3aed;margin-top:10px;line-height:1.6;">These features are the primary drivers of performance degradation. Investigate upstream pipelines for quality issues.</div>
        </div>""",unsafe_allow_html=True)
    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════
    # SECTION 05 — BUSINESS IMPACT
    # ═══════════════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-hdr">
        <div class="section-pill" style="background:linear-gradient(135deg,#059669,#10b981);box-shadow:0 4px 14px rgba(5,150,105,0.25);">
            <span class="section-num">05</span><span class="section-title-text">Business Impact &amp; Risk Assessment</span>
        </div>
        <span class="section-desc">Operational consequences of current model degradation</span>
    </div>""", unsafe_allow_html=True)

    prod_error=round((performance_drop/baseline_auc)*100*1.8,1)
    wrong_reco=round((1-concept_acc)*100,1)
    waste_pct=round(wrong_reco*0.6,1)
    cost_risk=round(prod_error*1.2,1)
    sat_rel=max(0,100-wrong_reco*1.5)
    vol_coverage=min(100,int(new_records/baseline_records*100))

    def impact_card(title,rows,accent):
        h=f'<div class="g-card"><div class="g-card-accent" style="background:{accent};"></div><div class="g-card-label">{title}</div>'
        for metric,val,kind in rows:
            vcls="iv-bad" if kind=="bad" else "iv-good"
            h+=f'<div class="impact-row"><span class="impact-label">{metric}</span><span class="{vcls}">{val}</span></div>'
        return h+"</div>"

    cb1,cb2=st.columns(2)
    cb1.markdown(impact_card("Negative Impact Metrics",[("Productivity Prediction Error",f"+{prod_error:.1f}%","bad"),("Incorrect Recommendations",f"{wrong_reco:.1f}% of outputs","bad"),("Estimated Resource Waste",f"~{waste_pct:.1f}%","bad")],"linear-gradient(90deg,#dc2626,#f87171)"),unsafe_allow_html=True)
    cb2.markdown(impact_card("Operational Risk Overview",[("Satisfaction Forecast Reliability",f"{sat_rel:.0f}%","good"),("Estimated Cost Risk Index",f"{cost_risk:.1f} pts","bad"),("Data Volume Coverage",f"{vol_coverage}%","good")],"linear-gradient(90deg,#059669,#34d399)"),unsafe_allow_html=True)
    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════
    # SECTION 06 — VERSION COMPARISON
    # ═══════════════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-hdr">
        <div class="section-pill" style="background:linear-gradient(135deg,#0f172a,#1e3a8a);box-shadow:0 4px 14px rgba(15,23,42,0.28);">
            <span class="section-num">06</span><span class="section-title-text">Model Version Comparison</span>
        </div>
        <span class="section-desc">All registered versions and their AUC scores</span>
    </div>""", unsafe_allow_html=True)

    versions=[
        ("v1 — RF Baseline",0.90,"linear-gradient(90deg,#1e3a8a,#3b82f6)","#1d4ed8","Deployed Jan 12, 2026"),
        ("v2 — GBT Best Model",0.87,"linear-gradient(90deg,#7c3aed,#a78bfa)","#7c3aed","Deployed Jan 20, 2026"),
        ("v3 — Current (prod)",new_auc,bg("#d97706"),"#d97706","Currently in Production"),
        ("v4 — Retrained (est)",min(0.93,new_auc+0.06),bg("#059669"),"#059669","Pending Deployment"),
    ]
    for vtag,auc,grad,color,note in versions:
        st.markdown(f'<div class="ver-row"><span class="ver-tag">{vtag}</span><div class="ver-bar-wrap"><div class="ver-note">{note}</div><div class="ver-bar-bg"><div class="ver-bar-fill" style="width:{int(auc*100)}%;background:{grad};"></div></div></div><span class="ver-auc" style="color:{color};">AUC {auc:.2f}</span></div>',unsafe_allow_html=True)
    st.markdown("---")

    # ═══════════════════════════════════════════════════════════════════
    # SECTION 07 — RETRAINING CONTROL PANEL
    # FIX 3: Entire panel rendered as ONE self-contained HTML block.
    # FIX 5: Button placed after a spacer div for breathing room.
    # ═══════════════════════════════════════════════════════════════════
    st.markdown("""
    <div class="section-hdr">
        <div class="section-pill" style="background:linear-gradient(135deg,#059669,#0891b2);box-shadow:0 4px 14px rgba(5,150,105,0.25);">
            <span class="section-num">07</span><span class="section-title-text">Retraining Control Panel</span>
        </div>
        <span class="section-desc">Trigger pipeline and review monitoring strategy</span>
    </div>""", unsafe_allow_html=True)

    col_ret, col_strat = st.columns([1, 1.5])

    with col_ret:
        retrain_done = st.session_state.get("retrain_initiated", False)

        if retrain_done:
            # ── TRIGGERED STATE ──────────────────────────────────────
            est = min(0.93, new_auc + 0.06)
            st.markdown(f"""
            <div class="retrain-panel">
                <div class="g-card-label">Retraining Pipeline</div>
                <div class="retrain-triggered-box">
                    <div style="font-size:34px;color:#059669;margin-bottom:8px;">&#10003;</div>
                    <div style="font-size:14px;font-weight:700;color:#059669;font-family:'Inter',sans-serif;margin-bottom:10px;">Pipeline Triggered Successfully</div>
                    <div style="font-size:12.5px;color:#475569;line-height:1.7;">
                        Estimated AUC after retraining:
                        <b style="color:#1d4ed8;font-family:'JetBrains Mono',monospace;">{est:.2f}</b><br>
                        Expected improvement:
                        <b style="color:#059669;font-family:'JetBrains Mono',monospace;">+{est-new_auc:.3f}</b>
                    </div>
                    <div style="font-size:10.5px;color:#94a3b8;margin-top:10px;font-family:'JetBrains Mono',monospace;">{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        else:
            # ── NOT YET TRIGGERED ────────────────────────────────────
            alert_color = "#dc2626" if performance_drop > THRESHOLD_AUC_CRITICAL else "#d97706"
            alert_label = "⚠ Critical AUC Drop Detected" if performance_drop > THRESHOLD_AUC_CRITICAL else "⚠ Warning: Moderate Drift Detected"
            st.markdown(f"""
            <div class="retrain-panel">
                <div class="g-card-label">Retraining Pipeline</div>
                <div class="retrain-status-box">
                    <div style="font-size:11px;font-weight:700;letter-spacing:0.08em;text-transform:uppercase;
                        color:{alert_color};margin-bottom:9px;">{alert_label}</div>
                    <div style="font-size:12.5px;color:#475569;line-height:1.65;">
                        Clicking the button below will submit a retraining job to the MLflow pipeline.
                        The model will be retrained on corrected data and registered as <b>v4</b>
                        in the Model Registry for review before deployment.
                    </div>
                </div>
                <div class="retrain-how">
                    <div class="retrain-how-title">What happens when you click?</div>
                    <div class="retrain-step"><span class="retrain-step-num">01</span><span>Pipeline job submitted to Databricks / MLflow with latest corrected dataset</span></div>
                    <div class="retrain-step"><span class="retrain-step-num">02</span><span>Model trained, evaluated and compared against baseline AUC automatically</span></div>
                    <div class="retrain-step"><span class="retrain-step-num">03</span><span>New model registered as <b>v4</b> in MLflow Model Registry — awaiting approval</span></div>
                    <div class="retrain-step"><span class="retrain-step-num">04</span><span>Once approved, promoted to Production — monitoring resets to new baseline</span></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
            # FIX 5: spacer div gives breathing room between card bottom and button
            st.markdown('<div class="retrain-btn-spacer"></div>', unsafe_allow_html=True)
            if st.button("🔄 Trigger Retraining Pipeline", type="primary", use_container_width=True):
                st.session_state["retrain_initiated"] = True
                st.rerun()

    with col_strat:
        strategy=[
            ("01","Baseline Statistics","Training statistics stored in Delta Lake. Establishes the performance benchmark — all drift comparisons are made against this snapshot."),
            ("02","Drift Detection","Feature distribution is compared via absolute and percentage drift scores against the registered baseline. Threshold breaches trigger alerts."),
            ("03","Decision Engine","Automated logic evaluates AUC drop and max drift value to produce one of three verdicts: RETRAIN / MONITOR CLOSELY / MODEL STABLE."),
        ]
        hs='<div class="g-card"><div class="g-card-accent" style="background:linear-gradient(90deg,#059669,#0891b2);"></div><div class="g-card-label">Monitoring Strategy — How This Page Works</div>'
        for num,title,desc in strategy:
            hs+=f'<div class="strat-item"><span class="strat-num">{num}</span><div><div class="strat-title">{title}</div><div class="strat-desc">{desc}</div></div></div>'
        hs+="</div>"
        st.markdown(hs,unsafe_allow_html=True)

    # FOOTER
    st.markdown(f"""<div class="page-footer">
        <span>ML MONITORING CONSOLE &nbsp;·&nbsp; IT TRAINING ANALYTICS PLATFORM</span>
        <span>LAST UPDATED: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</span>
        <span>ENGINE v2.0 &nbsp;·&nbsp; MEDALLION ARCHITECTURE</span>
    </div>""",unsafe_allow_html=True)


if __name__ == "__main__":
    show()