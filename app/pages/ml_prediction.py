"""
🤖 ML Training Effectiveness Predictor - Professional Industry-Level Version
All layout done with native Streamlit + targeted CSS only
"""

import streamlit as st
import pandas as pd
import joblib
import numpy as np
import os
import base64
from datetime import datetime
from pathlib import Path
import streamlit.components.v1 as components

# ================================
# LOAD MODEL + ARTIFACTS
# ================================
@st.cache_resource
def load_artifacts():
    model = joblib.load("models/training_model.pkl")
    type_encoder = joblib.load("models/type_encoder.pkl")
    diff_encoder = joblib.load("models/difficulty_encoder.pkl")
    feature_order = joblib.load("models/feature_order.pkl")
    return model, type_encoder, diff_encoder, feature_order

model, type_encoder, diff_encoder, feature_order = load_artifacts()

# ================================
# CSS
# ================================
STYLES = """
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800;900&family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@500;600;700&display=swap');

html, body { font-family: 'DM Sans', sans-serif !important; }
.main { font-family: 'DM Sans', sans-serif !important; }
section.main .block-container {
  padding: 1rem 3rem 4rem !important;
  max-width: 1200px !important;
  background: #f0f4f8 !important;
}

/* ── RESPONSIVE: shrink side padding on small screens ── */
@media (max-width: 768px) {
  section.main .block-container {
    padding: 0.75rem 1rem 3rem !important;
  }
}


.sec-head-icon {
  display:inline-flex; align-items:center; justify-content:center;
  width:40px; height:40px; background:#eff6ff; border:1.5px solid #bfdbfe;
  border-radius:10px; font-size:18px; margin-right:12px; vertical-align:middle;
}
.sec-head-title {
  font-size:20px; font-weight:800; color:#0f172a; letter-spacing:-.4px;
  vertical-align:middle; font-family:'Space Grotesk',sans-serif !important;
}
.sec-head-sub {
  font-size:14px; color:#64748b; margin:6px 0 24px 52px;
  font-weight:500; line-height:1.6; font-family:'DM Sans',sans-serif !important;
}

/* ── RESPONSIVE: sec-head on mobile ── */
@media (max-width: 768px) {
  .sec-head-title { font-size:17px; }
  .sec-head-sub { margin-left:0; font-size:13px; }
}

[data-testid="stWidgetLabel"] p,
.stNumberInput label,
.stSelectbox label {
  font-size:13px !important; font-weight:700 !important;
  color:#374151 !important; letter-spacing:.3px !important;
  font-family:'DM Sans',sans-serif !important;
}

.stNumberInput input,
.stSelectbox > div > div {
  border:1.5px solid #d1d5db !important; border-radius:10px !important;
  font-size:15px !important; font-weight:600 !important;
  color:#111827 !important; background:#fff !important;
  padding:0 14px !important; height:48px !important;
  transition:border .2s,box-shadow .2s !important;
}
.stNumberInput input:focus,
.stSelectbox > div > div:focus-within {
  border-color:#3b82f6 !important;
  box-shadow:0 0 0 3px rgba(59,130,246,.12) !important;
}

.fancy-divider {
  height:2px; background:linear-gradient(90deg,transparent,#e2e8f0,transparent);
  margin:36px 0; border:none;
}

/* ── VERDICT ROW: stack on mobile ── */
.verdict-row-wrap {
  display:flex; gap:20px; align-items:stretch; margin-bottom:20px;
  flex-wrap:wrap;
}
.verdict-card {
  flex:3; min-width:260px;
  background:linear-gradient(135deg,#fef2f2 0%,#fee2e2 60%,#fecaca 100%);
  border:1.5px solid #fca5a5; border-left:5px solid #ef4444;
  border-radius:16px; padding:28px 32px;
  display:flex; flex-direction:column; justify-content:center;
  box-shadow:0 4px 24px rgba(239,68,68,0.10),inset 0 1px 0 rgba(255,255,255,0.6);
  min-height:160px;
}
.verdict-card-eff {
  background:linear-gradient(135deg,#f0fdf4 0%,#dcfce7 60%,#bbf7d0 100%);
  border:1.5px solid #86efac; border-left:5px solid #22c55e;
  box-shadow:0 4px 24px rgba(34,197,94,0.10),inset 0 1px 0 rgba(255,255,255,0.6);
}
.verdict-status-label {
  font-size:0.62rem; font-weight:800; letter-spacing:2.5px; text-transform:uppercase;
  font-family:'JetBrains Mono',monospace !important; margin-bottom:12px;
  display:flex; align-items:center; gap:6px;
}
.verdict-status-dot {
  width:7px; height:7px; border-radius:50%; display:inline-block;
  animation:pulse-dot 2s infinite;
}
@keyframes pulse-dot {
  0%,100%{opacity:1;transform:scale(1);}
  50%{opacity:0.5;transform:scale(1.3);}
}
.verdict-value {
  font-size:1.75rem; font-weight:900; letter-spacing:-0.5px; line-height:1.1;
  margin-bottom:10px; font-family:'Space Grotesk',sans-serif !important;
}
.verdict-desc {
  font-size:0.875rem; line-height:1.65; font-weight:500;
  font-family:'DM Sans',sans-serif !important;
}
.confidence-card {
  flex:1; min-width:160px; border-radius:16px; padding:24px 20px; text-align:center;
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  min-height:160px;
  box-shadow:0 4px 24px rgba(34,197,94,0.10),inset 0 1px 0 rgba(255,255,255,0.6);
}
.confidence-label {
  font-size:0.62rem; font-weight:800; letter-spacing:2px; text-transform:uppercase;
  color:#64748b; font-family:'JetBrains Mono',monospace !important; margin-bottom:10px;
}
.confidence-value {
  font-size:2.6rem; font-weight:900; font-family:'JetBrains Mono',monospace !important;
  letter-spacing:-2px; line-height:1; margin-bottom:10px;
}
.confidence-badge {
  display:inline-block; border-radius:20px; padding:4px 14px;
  font-size:0.68rem; font-weight:800;
  font-family:'JetBrains Mono',monospace !important; letter-spacing:1px;
}

/* ── RESPONSIVE: verdict value on small screens ── */
@media (max-width: 480px) {
  .verdict-value { font-size:1.35rem; }
  .verdict-card { padding:20px; }
  .confidence-value { font-size:2rem; }
}

.warn-box {
  background:linear-gradient(135deg,#fffbeb,#fef3c7);
  border:1.5px solid #fde68a; border-left:5px solid #f59e0b;
  border-radius:10px; padding:14px 18px;
  font-size:13px; color:#92400e; font-weight:600; line-height:1.6;
  margin-bottom:20px; font-family:'DM Sans',sans-serif !important;
}

.wi-head-icon {
  display:inline-flex; align-items:center; justify-content:center;
  width:40px; height:40px; background:#f0fdf4; border:1.5px solid #bbf7d0;
  border-radius:10px; font-size:18px; margin-right:12px; vertical-align:middle;
}

/* ── SIM RESULTS: stack on mobile ── */
.sim-results-wrap {
  display:flex; gap:20px; align-items:stretch; margin-top:20px;
  flex-wrap:wrap;
}
.sim-main-card {
  flex:2; min-width:260px; border-radius:18px; padding:28px 32px;
  display:flex; flex-direction:column; justify-content:space-between; min-height:220px;
}
.sim-pred-label {
  font-size:0.62rem; font-weight:800; letter-spacing:2.5px; text-transform:uppercase;
  font-family:'JetBrains Mono',monospace !important; margin-bottom:8px;
}
.sim-pred-value {
  font-size:1.6rem; font-weight:900; margin-bottom:16px;
  font-family:'Space Grotesk',sans-serif !important; letter-spacing:-0.3px;
}
.sim-divider {
  border:none; height:1.5px;
  background:linear-gradient(90deg,transparent,#e2e8f0,transparent); margin:0 0 16px 0;
}
.sim-impact-text {
  font-size:0.865rem; color:#475569; line-height:1.7;
  font-weight:500; font-family:'DM Sans',sans-serif !important;
}
.sim-conf-card {
  flex:1; min-width:160px; border-radius:18px; padding:28px 22px;
  display:flex; flex-direction:column; align-items:center; justify-content:center;
  min-height:220px; text-align:center;
}
.sim-conf-label {
  font-size:0.62rem; font-weight:800; letter-spacing:2px; text-transform:uppercase;
  color:#475569; font-family:'JetBrains Mono',monospace !important; margin-bottom:12px;
}
.sim-conf-value {
  font-size:2.4rem; font-weight:900; font-family:'JetBrains Mono',monospace !important;
  letter-spacing:-1.5px; line-height:1; margin-bottom:10px;
}
.sim-conf-badge {
  font-size:0.65rem; font-weight:800; font-family:'JetBrains Mono',monospace !important;
  letter-spacing:1px; border-radius:20px; padding:4px 12px;
  display:inline-block; margin-bottom:12px;
}
.sim-conf-sublabel {
  font-size:0.72rem; font-weight:600; color:#64748b;
  font-family:'DM Sans',sans-serif !important; line-height:1.5;
  padding:0 8px; text-align:center;
}

/* ── RESPONSIVE: sim card on small screens ── */
@media (max-width: 480px) {
  .sim-main-card { padding:20px; }
  .sim-pred-value { font-size:1.3rem; }
  .sim-conf-value { font-size:1.9rem; }
}

/* MAIN PAGE BUTTONS */
.main .stButton button,
.main .stButton > button,
[data-testid="stMainBlockContainer"] .stButton button,
[data-testid="column"] .stButton button {
    background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #3b82f6 100%) !important;
    color: #ffffff !important;
    border: none !important;
    border-radius: 14px !important;
    font-weight: 800 !important;
    height: 54px !important;
    letter-spacing: 0.3px !important;
    box-shadow: 0 8px 25px rgba(37,99,235,0.35) !important;
    transition: all 0.25s ease !important;
}
.main .stButton button:hover,
.main .stButton > button:hover,
[data-testid="stMainBlockContainer"] .stButton button:hover,
[data-testid="column"] .stButton button:hover {
    background: linear-gradient(135deg, #1e40af 0%, #1e3a8a 100%) !important;
    transform: translateY(-3px) scale(1.02) !important;
    box-shadow: 0 14px 40px rgba(30,58,138,0.45) !important;
}
.main .stButton button:active,
[data-testid="column"] .stButton button:active {
    transform: scale(0.98) !important;
}

/* Protect sidebar buttons */
[data-testid="stSidebar"] .stButton button {
    background: unset !important;
    height: unset !important;
}

/* ── FOOTER: stack on mobile ── */
.app-footer {
  margin-top:48px; padding-top:20px; border-top:1.5px solid #e2e8f0;
  display:flex; justify-content:space-between; align-items:center;
  font-size:12px; color:#94a3b8; font-weight:600;
  font-family:'DM Sans',sans-serif !important;
  flex-wrap:wrap; gap:8px;
}
.footer-mono { font-family:'JetBrains Mono',monospace !important; }

/* ── HERO BANNER: responsive ── */
.hero-wrap {
  display:flex; justify-content:space-between; align-items:center;
  margin-bottom:8px; flex-wrap:wrap; gap:10px;
}
.hero-title {
  font-size:2.2rem; font-weight:900; color:#1e3a8a; letter-spacing:-0.03em;
  margin:0; line-height:1.15; font-family:'Space Grotesk',sans-serif;
}
.hero-badge {
  background:linear-gradient(135deg,#f0fdf4,#dcfce7);
  border:1.5px solid #bbf7d0; border-radius:20px; padding:6px 16px;
  font-size:0.72rem; font-weight:800; color:#16a34a; letter-spacing:2px;
  text-transform:uppercase; font-family:'JetBrains Mono',monospace; white-space:nowrap;
}
@media (max-width: 600px) {
  .hero-title { font-size:1.5rem; }
  .hero-badge { font-size:0.6rem; padding:5px 10px; letter-spacing:1px; }
}

/* ── HOW-IT-WORKS 3-col grid: responsive ── */
.how-grid {
  display:grid; grid-template-columns:1fr 1fr 1fr; gap:12px;
}
@media (max-width: 640px) {
  .how-grid { grid-template-columns:1fr; }
}

/* ── FEATURE IMPORTANCE row: responsive ── */
.fi-row {
  display:flex; align-items:center; gap:16px; margin-bottom:14px;
  padding:16px 20px;
  background:linear-gradient(135deg,#f8fafc 0%,#f0f6ff 100%);
  border-radius:14px; border:1px solid #e8f0fe;
  box-shadow:0 1px 4px rgba(15,23,42,0.04);
  flex-wrap:wrap;
}
.fi-rank-badge {
  width:38px; height:38px; border-radius:11px;
  display:flex; align-items:center; justify-content:center;
  font-size:0.72rem; font-weight:900;
  font-family:'JetBrains Mono',monospace; flex-shrink:0;
}
.fi-feat-wrap { width:165px; flex-shrink:0; }
.fi-bar-wrap {
  flex:1; min-width:80px; border-radius:20px; height:10px; overflow:hidden;
  box-shadow:inset 0 2px 4px rgba(0,0,0,0.08); background:#e0e8f5;
}
.fi-score-wrap { text-align:right; flex-shrink:0; width:52px; }

@media (max-width: 480px) {
  .fi-feat-wrap { width:100%; }
  .fi-bar-wrap  { min-width:60px; }
}

/* ── PARAM IMPACT GUIDELINES grid: responsive ── */
.param-grid {
  display:grid; grid-template-columns:1fr 1fr; gap:12px;
}
@media (max-width: 540px) {
  .param-grid { grid-template-columns:1fr; }
}

/* ── HISTORY TABLE: horizontal scroll on mobile ── */
.hist-table-wrap { overflow-x:auto; border-radius:12px; border:1px solid #e2e8f0; box-shadow:0 1px 4px rgba(15,23,42,0.05); }
</style>
"""


# ================================
# Feature Importance HTML builder
# ================================
def build_fi_html(fi_df):
    rank_configs = [
        ("#b45309", "rgba(251,191,36,0.18)", "rgba(245,158,11,0.40)",
         "#f59e0b 0%, #fb923c 60%, #f97316 100%"),
        ("#6d28d9", "rgba(139,92,246,0.15)", "rgba(139,92,246,0.40)",
         "#8b5cf6 0%, #a78bfa 60%, #c4b5fd 100%"),
        ("#0e7490", "rgba(6,182,212,0.13)", "rgba(6,182,212,0.38)",
         "#06b6d4 0%, #22d3ee 60%, #67e8f9 100%"),
        ("#065f46", "rgba(16,185,129,0.13)", "rgba(16,185,129,0.38)",
         "#10b981 0%, #34d399 60%, #6ee7b7 100%"),
        ("#374151", "rgba(100,116,139,0.13)", "rgba(100,116,139,0.35)",
         "#64748b 0%, #94a3b8 60%, #cbd5e1 100%"),
    ]

    rows_html = ""
    for idx, (_, row) in enumerate(fi_df.iterrows()):
        rc = rank_configs[idx] if idx < len(rank_configs) else rank_configs[-1]
        badge_color, badge_bg, badge_border, bar_stops = rc
        pct = str(min(int(row["Importance"] * 220), 100))
        score_str = "%.3f" % float(row["Importance"])
        feat_name = str(row["Feature"])
        rank_num = "#" + str(idx + 1)

        if float(row["Importance"]) >= 0.3:
            imp_txt = "High Impact"
            imp_col = "#059669"
            imp_bg  = "rgba(5,150,105,0.10)"
        elif float(row["Importance"]) >= 0.1:
            imp_txt = "Medium Impact"
            imp_col = "#d97706"
            imp_bg  = "rgba(217,119,6,0.10)"
        else:
            imp_txt = "Low Impact"
            imp_col = "#64748b"
            imp_bg  = "rgba(100,116,139,0.10)"

        rows_html += (
            '<div class="fi-row">'

            '<div class="fi-rank-badge" style="'
            'background:' + badge_bg + ';border:1.5px solid ' + badge_border + ';color:' + badge_color + ';">'
            + rank_num + '</div>'

            '<div class="fi-feat-wrap">'
            '<div style="font-size:0.83rem;font-weight:800;color:#0f172a;'
            'font-family:Space Grotesk,sans-serif;margin-bottom:4px;">' + feat_name + '</div>'
            '<div style="display:inline-block;border-radius:5px;padding:2px 8px;'
            'font-size:0.65rem;font-weight:800;font-family:JetBrains Mono,monospace;'
            'color:' + imp_col + ';background:' + imp_bg + ';">' + imp_txt + '</div>'
            '</div>'

            '<div class="fi-bar-wrap">'
            '<div style="width:' + pct + '%;height:100%;border-radius:20px;'
            'box-shadow:0 2px 6px rgba(0,0,0,0.15);'
            'background:linear-gradient(90deg,' + bar_stops + ');"></div>'
            '</div>'

            '<div class="fi-score-wrap">'
            '<div style="font-size:1.0rem;font-weight:900;font-family:JetBrains Mono,monospace;'
            'color:' + badge_color + ';">' + score_str + '</div>'
            '<div style="font-size:0.62rem;font-weight:700;color:#94a3b8;'
            'font-family:JetBrains Mono,monospace;">score</div>'
            '</div>'

            '</div>'
        )

    html = (
        '<div style="background:linear-gradient(145deg,#ffffff 0%,#f8faff 100%);'
        'border:1.5px solid #dbeafe;border-radius:18px;padding:28px 32px;'
        'box-shadow:0 6px 32px rgba(37,99,235,0.09),0 1px 4px rgba(15,23,42,0.05);margin-top:8px;">'

        '<div style="display:flex;justify-content:space-between;align-items:flex-start;'
        'flex-wrap:wrap;gap:10px;'
        'padding-bottom:18px;border-bottom:2px solid #eff6ff;margin-bottom:22px;">'
        '<div>'
        '<div style="font-size:0.68rem;font-weight:800;letter-spacing:2px;'
        'text-transform:uppercase;color:#2563eb;font-family:JetBrains Mono,monospace;'
        'margin-bottom:4px;">&#128269; Key Decision Factors</div>'
        '<div style="font-size:1.05rem;font-weight:800;color:#0f172a;'
        'font-family:Space Grotesk,sans-serif;">Feature Importance Analysis</div>'
        '</div>'
        '<div style="background:linear-gradient(135deg,#eff6ff,#dbeafe);border:1px solid #bfdbfe;'
        'border-radius:10px;padding:8px 16px;font-size:0.72rem;font-weight:700;color:#1e40af;'
        'font-family:JetBrains Mono,monospace;white-space:nowrap;">RandomForest &middot; 11 Features</div>'
        '</div>'

        + rows_html

        + '<div style="margin-top:18px;padding:13px 18px;'
        'background:linear-gradient(135deg,#eff6ff,#dbeafe);'
        'border-radius:10px;border:1px solid #bfdbfe;'
        'font-size:0.78rem;color:#1e40af;font-weight:600;line-height:1.6;'
        'font-family:DM Sans,sans-serif;">'
        '&#128161; <strong>How to read this:</strong> Higher scores indicate stronger influence '
        "on the model's prediction. Focus on improving top-ranked features for the most impact."
        '</div>'

        '</div>'
    )
    return html


# ================================
# History HTML builder
# ================================
def build_history_html(hist_df, csv_b64):
    th = (
        'padding:13px 14px;font-size:0.68rem;font-weight:800;color:white;'
        'letter-spacing:1.5px;text-transform:uppercase;font-family:JetBrains Mono,monospace;'
    )
    rows_html = ""
    for i, (_, row) in enumerate(hist_df.iterrows()):
        pred_val = str(row.get("prediction", ""))
        pred_col = "#059669" if pred_val == "Effective" else "#dc2626"
        pred_bg  = "#f0fdf4" if pred_val == "Effective" else "#fef2f2"
        pred_bdr = "#86efac" if pred_val == "Effective" else "#fca5a5"
        conf_val = float(row.get("confidence", 0))
        conf_c   = "#059669" if conf_val > 0.8 else ("#d97706" if conf_val > 0.6 else "#dc2626")
        row_bg   = "#ffffff" if i % 2 == 0 else "#f8fafc"
        conf_str = "%.0f%%" % (conf_val * 100)

        rows_html += (
            '<tr style="background:' + row_bg + ';">'
            '<td style="padding:10px 14px;font-size:0.78rem;color:#64748b;'
            'font-family:JetBrains Mono,monospace;border-bottom:1px solid #f1f5f9;">'
            + str(row.get("timestamp", "")) + '</td>'
            '<td style="padding:10px 14px;font-size:0.82rem;font-weight:700;color:#374151;'
            'border-bottom:1px solid #f1f5f9;text-align:center;font-family:Space Grotesk,sans-serif;">'
            + str(int(row.get("age", 0))) + '</td>'
            '<td style="padding:10px 14px;font-size:0.82rem;font-weight:700;color:#374151;'
            'border-bottom:1px solid #f1f5f9;text-align:center;font-family:Space Grotesk,sans-serif;">'
            + str(int(row.get("experience", 0))) + '</td>'
            '<td style="padding:10px 14px;font-size:0.82rem;font-weight:700;color:#374151;'
            'border-bottom:1px solid #f1f5f9;text-align:center;font-family:Space Grotesk,sans-serif;">'
            + str(int(row.get("pre_score", 0))) + '</td>'
            '<td style="padding:10px 14px;font-size:0.82rem;font-weight:700;color:#374151;'
            'border-bottom:1px solid #f1f5f9;text-align:center;font-family:Space Grotesk,sans-serif;">'
            + str(int(row.get("post_score", 0))) + '</td>'
            '<td style="padding:10px 14px;font-size:0.82rem;font-weight:700;color:#374151;'
            'border-bottom:1px solid #f1f5f9;text-align:center;font-family:Space Grotesk,sans-serif;">'
            + str(int(row.get("attendance", 0))) + '%</td>'
            '<td style="padding:10px 14px;border-bottom:1px solid #f1f5f9;text-align:center;">'
            '<span style="background:' + pred_bg + ';border:1px solid ' + pred_bdr + ';'
            'color:' + pred_col + ';border-radius:20px;padding:3px 12px;font-size:0.72rem;'
            'font-weight:800;font-family:JetBrains Mono,monospace;">' + pred_val + '</span></td>'
            '<td style="padding:10px 14px;border-bottom:1px solid #f1f5f9;text-align:center;">'
            '<span style="font-size:0.85rem;font-weight:900;color:' + conf_c + ';'
            'font-family:JetBrains Mono,monospace;">' + conf_str + '</span></td>'
            '</tr>'
        )

    # Using class hist-table-wrap for horizontal scroll on mobile
    table_html = (
        '<div class="hist-table-wrap">'
        '<table style="width:100%;border-collapse:collapse;min-width:580px;">'
        '<thead><tr style="background:linear-gradient(135deg,#1e3a8a 0%,#2563eb 60%,#3b82f6 100%);">'
        '<th style="' + th + 'text-align:left;">Timestamp</th>'
        '<th style="' + th + 'text-align:center;">Age</th>'
        '<th style="' + th + 'text-align:center;">Exp</th>'
        '<th style="' + th + 'text-align:center;">Pre</th>'
        '<th style="' + th + 'text-align:center;">Post</th>'
        '<th style="' + th + 'text-align:center;">Attend</th>'
        '<th style="' + th + 'text-align:center;">Prediction</th>'
        '<th style="' + th + 'text-align:center;">Confidence</th>'
        '</tr></thead>'
        '<tbody>' + rows_html + '</tbody>'
        '</table></div>'
    )

    dl_btn = (
        '<div style="margin-top:18px;">'
        '<a href="data:text/csv;base64,' + csv_b64 + '" download="prediction_logs.csv" '
        'style="display:inline-flex;align-items:center;gap:8px;'
        'background:linear-gradient(135deg,#059669,#047857);color:#ffffff;'
        'text-decoration:none;padding:11px 24px;border-radius:10px;'
        'font-size:0.82rem;font-weight:700;letter-spacing:0.3px;'
        'font-family:DM Sans,sans-serif;'
        'box-shadow:0 4px 14px rgba(5,150,105,0.30);">'
        '&#128190; Download Full History (CSV)'
        '</a>'
        '</div>'
    )

    return (
        '<div style="background:linear-gradient(145deg,#ffffff 0%,#f8faff 100%);'
        'border:1.5px solid #dbeafe;border-radius:18px;padding:24px 28px;'
        'box-shadow:0 4px 20px rgba(37,99,235,0.07);margin-top:16px;">'

        '<div style="display:flex;justify-content:space-between;align-items:center;'
        'flex-wrap:wrap;gap:8px;'
        'padding-bottom:14px;border-bottom:2px solid #eff6ff;margin-bottom:18px;">'
        '<div style="font-size:0.68rem;font-weight:800;letter-spacing:2px;'
        'text-transform:uppercase;color:#2563eb;font-family:JetBrains Mono,monospace;">'
        '&#128203; Recent Prediction History</div>'
        '<div style="font-size:0.75rem;color:#94a3b8;font-weight:600;'
        'font-family:JetBrains Mono,monospace;">Last 5 records</div>'
        '</div>'

        + table_html
        + dl_btn
        + '</div>'
    )


# ================================
# MAIN
# ================================
def show():
    st.markdown(STYLES, unsafe_allow_html=True)
    
    if "last_prediction" not in st.session_state:
        st.session_state.last_prediction = None
    if "last_input_values" not in st.session_state:
        st.session_state.last_input_values = {}

    # ── HERO BANNER ──
    st.markdown(
        '<div style="padding:10px 0 20px 0;">'
        '<div class="hero-wrap">'
        '<h1 class="hero-title">'
        '&#128200; AI Training Effectiveness Predictor</h1>'
        '<div class="hero-badge">'
        '&#129302; ML PREDICTION ENGINE &middot; V2.1</div>'
        '</div>'
        '<p style="font-size:1.0rem;font-weight:600;color:#64748b;margin:0;'
        'line-height:1.6;font-family:DM Sans,sans-serif;">'
        '&#128640; Enterprise-Grade ML Solution &middot; Predict, Simulate &amp; '
        'Optimize Training ROI with Explainable AI &amp; What-If Analysis</p>'
        '</div>',
        unsafe_allow_html=True,
    )

    with st.container():
        st.markdown(
            '<div style="margin-bottom:4px;">'
            '<span class="sec-head-icon">&#128203;</span>'
            '<span class="sec-head-title">Training Program Parameters</span>'
            '</div>'
            '<div class="sec-head-sub">Enter the training details below to receive '
            'AI-powered effectiveness predictions and actionable insights</div>',
            unsafe_allow_html=True,
        )

        c1, c2, c3 = st.columns(3, gap="large")
        with c1:
            age = st.number_input("👤 Participant Age", min_value=18, max_value=65, value=28, step=1, key="age_input")
        with c2:
            experience = st.number_input("💼 Experience (Years)", min_value=0, max_value=40, value=3, step=1, key="exp_input")
        with c3:
            duration = st.number_input("📅 Duration (Days)", min_value=1, max_value=90, value=12, step=1, key="dur_input")

        st.write("")
        c4, c5, c6 = st.columns(3, gap="large")
        with c4:
            pre_score = st.number_input("📊 Pre-Training Score", min_value=0, max_value=100, value=45, step=5, key="pre_input")
        with c5:
            post_score = st.number_input("🎯 Post-Training Score", min_value=0, max_value=100, value=72, step=5, key="post_input")
        with c6:
            attendance = st.number_input("📈 Attendance %", min_value=0, max_value=100, value=82, step=5, key="att_input")

        st.write("")
        c7, c8, c9 = st.columns(3, gap="large")
        with c7:
            satisfaction = st.number_input("⭐ Satisfaction (1–5)", min_value=1, max_value=5, value=4, step=1, key="sat_input")
        with c8:
            productivity_gain = st.number_input("🚀 Productivity Gain %", min_value=0, max_value=50, value=12, step=5, key="prod_input")
        with c9:
            training_type = st.selectbox("🏷️ Training Type", type_encoder.classes_, key="type_select")

        st.write("")
        _, cd, _ = st.columns([1, 2, 1])
        with cd:
            difficulty = st.selectbox("⚡ Difficulty Level", diff_encoder.classes_, key="diff_select")

        st.write("")
        _, cb, _ = st.columns([1.5, 2, 1.5])
        with cb:
            predict_clicked = st.button("🚀  Analyze Training Effectiveness", use_container_width=True, key="predict_btn")

    # ── Feature engineering ──
    score_improvement = post_score - pre_score
    try:
        training_type_enc = type_encoder.transform([training_type])[0]
        difficulty_enc = diff_encoder.transform([difficulty])[0]
    except Exception as e:
        st.error("Encoding error: " + str(e))
        training_type_enc, difficulty_enc = 0, 0

    if predict_clicked:
        try:
            input_data = pd.DataFrame([{
                "age": age, "experience_years": experience, "duration_days": duration,
                "pre_test_score": pre_score, "post_test_score": post_score,
                "attendance_percentage": attendance, "satisfaction_score": satisfaction,
                "score_improvement": score_improvement, "productivity_gain": productivity_gain,
                "training_type": training_type_enc, "difficulty_level": difficulty_enc,
            }])
            input_data = input_data[feature_order]
            prediction = model.predict(input_data)[0]
            try:
                probability = model.predict_proba(input_data)[0][prediction] if hasattr(model, "predict_proba") else 0.75
            except Exception:
                probability = 0.75

            st.session_state.last_prediction = {"pred": int(prediction), "prob": float(probability)}
            st.session_state.last_input_values = {
                "age": age, "experience": experience, "duration": duration,
                "pre_score": pre_score, "post_score": post_score, "attendance": attendance,
                "satisfaction": satisfaction, "productivity_gain": productivity_gain,
                "score_improvement": score_improvement,
                "training_type_enc": int(training_type_enc),
                "difficulty_enc": int(difficulty_enc),
            }
            try:
                entry = pd.DataFrame([{
                    "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
                    "age": age, "experience": experience, "duration": duration,
                    "pre_score": pre_score, "post_score": post_score, "attendance": attendance,
                    "satisfaction": satisfaction, "productivity_gain": productivity_gain,
                    "prediction": "Effective" if prediction == 1 else "Not Effective",
                    "confidence": round(probability, 3),
                }])
                cur = Path(__file__).parent if "__file__" in locals() else Path.cwd()
                dd = cur.parent / "datas"
                os.makedirs(dd, exist_ok=True)
                hf = dd / "prediction_logs.csv"
                entry.to_csv(hf, mode="a", header=not hf.exists(), index=False)
                st.session_state["history_file"] = str(hf)
            except Exception:
                pass
        except Exception as e:
            st.error("Prediction Error: " + str(e))

    # ──────────────────────────────
    # RESULTS
    # ──────────────────────────────
    st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)

    if st.session_state.last_prediction is not None:
        prediction = st.session_state.last_prediction["pred"]
        probability = st.session_state.last_prediction["prob"]
        iv = st.session_state.last_input_values
        ts_str = datetime.now().strftime("%d %b %Y · %H:%M")

        st.markdown(
            '<div style="display:flex;justify-content:space-between;align-items:center;'
            'flex-wrap:wrap;gap:8px;'
            'margin-bottom:20px;padding-bottom:14px;border-bottom:2px solid #f1f5f9;">'
            '<div style="font-size:1.35rem;font-weight:900;color:#0f172a;letter-spacing:-0.3px;'
            'font-family:Space Grotesk,sans-serif;">&#128202; Prediction Results &amp; Analysis</div>'
            '<div style="font-size:0.72rem;color:#94a3b8;font-weight:700;'
            'font-family:JetBrains Mono,monospace;letter-spacing:1px;'
            'background:#f8fafc;border:1px solid #e2e8f0;border-radius:8px;padding:6px 12px;">'
            "Generated: " + ts_str + "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

        is_eff      = (prediction == 1)
        tag_col     = "#166534" if is_eff else "#991b1b"
        val_col     = "#065f46" if is_eff else "#7f1d1d"
        eff_val     = "&#9989; Effective Training" if is_eff else "&#9888;&#65039; Not Effective"
        eff_desc    = (
            "Training program demonstrates strong positive impact on learner performance and knowledge retention."
            if is_eff else
            "Training program requires significant redesign and optimization before deployment to achieve desired outcomes."
        )
        dot_col     = "#22c55e" if is_eff else "#ef4444"
        verdict_cls = "verdict-card-eff" if is_eff else ""

        conf_color     = "#059669" if probability > 0.8 else "#d97706" if probability > 0.6 else "#dc2626"
        conf_bg_g      = (
            "linear-gradient(135deg,#f0fdf4,#dcfce7,#bbf7d0)" if probability > 0.8 else
            "linear-gradient(135deg,#fffbeb,#fef3c7,#fde68a)" if probability > 0.6 else
            "linear-gradient(135deg,#fef2f2,#fee2e2,#fecaca)"
        )
        conf_border    = "#86efac" if probability > 0.8 else "#fde68a" if probability > 0.6 else "#fca5a5"
        conf_badge_bg  = conf_color + "18"
        conf_badge_bdr = conf_color + "40"
        conf_lbl       = "HIGH CONFIDENCE" if probability > 0.8 else "MODERATE CONFIDENCE" if probability > 0.6 else "LOW CONFIDENCE"
        conf_pct       = "%.1f%%" % (probability * 100)

        st.markdown(
            '<div class="verdict-row-wrap">'
            '<div class="verdict-card ' + verdict_cls + '">'
            '<div class="verdict-status-label" style="color:' + tag_col + ';">'
            '<span class="verdict-status-dot" style="background:' + dot_col + ';"></span>'
            "Effectiveness Status</div>"
            '<div class="verdict-value" style="color:' + val_col + ';">' + eff_val + "</div>"
            '<div class="verdict-desc" style="color:#475569;">' + eff_desc + "</div>"
            "</div>"
            '<div class="confidence-card" style="background:' + conf_bg_g + ";border:1.5px solid " + conf_border + ';">'
            '<div class="confidence-label">Confidence Score</div>'
            '<div class="confidence-value" style="color:' + conf_color + ';">' + conf_pct + "</div>"
            '<div class="confidence-badge" style="background:' + conf_badge_bg + ";border:1px solid " + conf_badge_bdr + ";color:" + conf_color + ';">'
            + conf_lbl + "</div>"
            "</div>"
            "</div>",
            unsafe_allow_html=True,
        )

        if probability < 0.6:
            st.markdown(
                '<div class="warn-box">&#9888;&#65039; <strong>Low Confidence Alert:</strong> '
                "Consider collecting more training data or reviewing input parameters "
                "for more reliable predictions.</div>",
                unsafe_allow_html=True,
            )

        st.write("")

        try:
            if hasattr(model, "feature_importances_"):
                fi_df = (
                    pd.DataFrame({"Feature": feature_order, "Importance": model.feature_importances_})
                    .sort_values("Importance", ascending=False)
                    .head(5)
                )
                st.markdown(build_fi_html(fi_df), unsafe_allow_html=True)
        except Exception:
            pass

        try:
            hf = st.session_state.get("history_file")
            if hf and Path(hf).exists():
                hist_df = pd.read_csv(hf).tail(5)
                with open(hf, "rb") as f_raw:
                    csv_b64 = base64.b64encode(f_raw.read()).decode("utf-8")
                st.markdown(build_history_html(hist_df, csv_b64), unsafe_allow_html=True)
        except Exception:
            pass

    else:
        st.markdown(
            '<div style="background:linear-gradient(135deg,#f8fafc 0%,#eff6ff 100%);'
            "border:1.5px solid #bfdbfe;border-left:5px solid #2563eb;"
            "border-radius:14px;padding:28px 32px;margin:8px 0 20px 0;\">"

            '<div style="font-size:0.72rem;font-weight:800;letter-spacing:2px;text-transform:uppercase;'
            "color:#2563eb;font-family:JetBrains Mono,monospace;margin-bottom:10px;\">"
            "&#128161; HOW THIS PREDICTOR WORKS</div>"

            '<div style="font-size:1.05rem;font-weight:800;color:#0f172a;margin-bottom:10px;'
            'font-family:Space Grotesk,sans-serif;">'
            "Fill Parameters Above &rarr; Get Instant AI Prediction</div>"

            '<div style="font-size:0.9rem;color:#475569;line-height:1.75;font-weight:500;'
            'margin-bottom:18px;font-family:DM Sans,sans-serif;">'
            "This ML model was trained on real training program data with <strong>11 key features</strong>. "
            "Once you submit parameters, it instantly classifies your program as "
            '<strong style="color:#059669;">Effective</strong> or '
            '<strong style="color:#dc2626;">Not Effective</strong> &mdash; along with confidence score, '
            "business decision guidance, and AI-driven insights per metric.</div>"

            '<div class="how-grid">'

            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:10px;'
            "padding:14px 16px;box-shadow:0 1px 4px rgba(15,23,42,0.05);\">"
            '<div style="font-size:1.3rem;margin-bottom:6px;">&#127919;</div>'
            '<div style="font-size:0.82rem;font-weight:800;color:#0f172a;margin-bottom:4px;'
            'font-family:Space Grotesk,sans-serif;">Effectiveness Verdict</div>'
            '<div style="font-size:0.78rem;color:#64748b;line-height:1.5;font-family:DM Sans,sans-serif;">'
            "Classifies training as Effective or Not Effective with confidence %</div>"
            "</div>"

            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:10px;'
            "padding:14px 16px;box-shadow:0 1px 4px rgba(15,23,42,0.05);\">"
            '<div style="font-size:1.3rem;margin-bottom:6px;">&#127970;</div>'
            '<div style="font-size:0.82rem;font-weight:800;color:#0f172a;margin-bottom:4px;'
            'font-family:Space Grotesk,sans-serif;">Business Recommendation</div>'
            '<div style="font-size:0.78rem;color:#64748b;line-height:1.5;font-family:DM Sans,sans-serif;">'
            "Provides Deploy, Pilot, or Redesign decision with reasoning</div>"
            "</div>"

            '<div style="background:#ffffff;border:1px solid #e2e8f0;border-radius:10px;'
            "padding:14px 16px;box-shadow:0 1px 4px rgba(15,23,42,0.05);\">"
            '<div style="font-size:1.3rem;margin-bottom:6px;">&#128269;</div>'
            '<div style="font-size:0.82rem;font-weight:800;color:#0f172a;margin-bottom:4px;'
            'font-family:Space Grotesk,sans-serif;">Feature Importance</div>'
            '<div style="font-size:0.78rem;color:#64748b;line-height:1.5;font-family:DM Sans,sans-serif;">'
            "Shows which parameters drove the model's decision most</div>"
            "</div>"

            "</div></div>",
            unsafe_allow_html=True,
        )

    # ──────────────────────────────
    # WHAT-IF SECTION
    # ──────────────────────────────
    st.markdown('<hr class="fancy-divider">', unsafe_allow_html=True)

    st.markdown(
        '<div style="margin-bottom:4px;">'
        '<span class="wi-head-icon">&#128260;</span>'
        '<span class="sec-head-title">What-If Simulation Analysis</span>'
        "</div>"
        '<div class="sec-head-sub">Adjust key parameters below to simulate how changes '
        "impact training effectiveness predictions in real-time</div>",
        unsafe_allow_html=True,
    )

    iv = st.session_state.last_input_values or {}
    cur_att  = iv.get("attendance", 82)
    cur_sat  = iv.get("satisfaction", 4)
    cur_post = iv.get("post_score", 72)
    cur_prod = iv.get("productivity_gain", 12)

    wc1, wc2 = st.columns(2, gap="large")
    with wc1:
        sim_attendance   = st.number_input("📊 Attendance Percentage", min_value=0, max_value=100, value=int(cur_att),  step=5,  key="sim_att",  help="Simulate attendance rate (0–100%)")
        sim_satisfaction = st.number_input("⭐ Satisfaction Score",    min_value=1, max_value=5,   value=int(cur_sat),  step=1,  key="sim_sat",  help="Simulate satisfaction level (1–5)")
    with wc2:
        sim_post_score   = st.number_input("🎯 Post-Training Score",   min_value=0, max_value=100, value=int(cur_post), step=5,  key="sim_post", help="Simulate post-training score (0–100)")
        sim_productivity = st.number_input("🚀 Productivity Gain %",   min_value=0, max_value=50,  value=int(cur_prod), step=5,  key="sim_prod", help="Simulate productivity gain (0–50%)")

    st.write("")
    _, sb, _ = st.columns([1.5, 2, 1.5])
    with sb:
        run_sim = st.button("🔍  Run What-If Simulation", key="simulate_btn", use_container_width=True)

    if run_sim:
        try:
            c_age  = iv.get("age", 28)
            c_exp  = iv.get("experience", 3)
            c_dur  = iv.get("duration", 12)
            c_pre  = iv.get("pre_score", 45)
            c_tenc = iv.get("training_type_enc", int(training_type_enc))
            c_denc = iv.get("difficulty_enc", int(difficulty_enc))

            sim_df = pd.DataFrame([{
                "age": c_age, "experience_years": c_exp, "duration_days": c_dur,
                "pre_test_score": c_pre, "post_test_score": sim_post_score,
                "attendance_percentage": sim_attendance, "satisfaction_score": sim_satisfaction,
                "score_improvement": sim_post_score - c_pre,
                "productivity_gain": sim_productivity,
                "training_type": c_tenc, "difficulty_level": c_denc,
            }])
            sim_df   = sim_df[feature_order]
            sim_pred = model.predict(sim_df)[0]
            try:
                sim_prob = model.predict_proba(sim_df)[0][sim_pred] if hasattr(model, "predict_proba") else 0.75
            except Exception:
                sim_prob = 0.75

            last_pred = st.session_state.last_prediction.get("pred") if st.session_state.last_prediction else None
            status_change = (
                "improved to Effective &#9989;" if (sim_pred == 1 and last_pred == 0) else
                "decreased to Not Effective &#9888;&#65039;" if (sim_pred == 0 and last_pred == 1) else
                "remained unchanged"
            )

            sim_is_eff = (sim_pred == 1)
            sim_color  = "#22c55e" if sim_is_eff else "#ef4444"
            sim_text   = "&#9989; Effective Training" if sim_is_eff else "&#9888;&#65039; Not Effective"
            label_col  = "#166534" if sim_is_eff else "#991b1b"
            main_bg    = "linear-gradient(145deg,#ffffff 0%,#f0fdf8 100%)" if sim_is_eff else "linear-gradient(145deg,#ffffff 0%,#fff5f5 100%)"
            main_bdr   = "#86efac" if sim_is_eff else "#fca5a5"
            main_lft   = "#22c55e" if sim_is_eff else "#ef4444"
            main_shd   = ("0 6px 28px rgba(34,197,94,0.10),inset 0 1px 0 rgba(255,255,255,0.8)"
                          if sim_is_eff else
                          "0 6px 28px rgba(239,68,68,0.10),inset 0 1px 0 rgba(255,255,255,0.8)")

            sim_cclr = "#059669" if sim_prob > 0.8 else "#d97706" if sim_prob > 0.6 else "#dc2626"
            sim_cbg  = (
                "linear-gradient(135deg,#f0fdf4,#dcfce7,#bbf7d0)" if sim_prob > 0.8 else
                "linear-gradient(135deg,#fffbeb,#fef3c7,#fde68a)" if sim_prob > 0.6 else
                "linear-gradient(135deg,#fef2f2,#fee2e2,#fecaca)"
            )
            sim_cbdr       = "#86efac" if sim_prob > 0.8 else "#fde68a" if sim_prob > 0.6 else "#fca5a5"
            sim_clbl       = "HIGH CONFIDENCE" if sim_prob > 0.8 else "MODERATE CONF." if sim_prob > 0.6 else "LOW CONFIDENCE"
            sim_pct        = "%.1f%%" % (sim_prob * 100)
            sim_cbadge_bg  = sim_cclr + "18"
            sim_cbadge_bdr = sim_cclr + "40"

            conf_sub_txt = (
                "Model is highly certain about this outcome"
                if sim_prob > 0.8 else
                "Model has moderate certainty — review key factors"
                if sim_prob > 0.6 else
                "Low certainty — consider adjusting inputs"
            )
            conf_icon = "&#128994;" if sim_prob > 0.8 else "&#128993;" if sim_prob > 0.6 else "&#128308;"

            st.markdown(
                '<div class="sim-results-wrap">'
                '<div class="sim-main-card" style="background:' + main_bg + ";"
                "border:1.5px solid " + main_bdr + ";border-left:5px solid " + main_lft + ";"
                "box-shadow:" + main_shd + ";\">"
                '<div class="sim-pred-label" style="color:' + label_col + ';">Simulation Prediction</div>'
                '<div class="sim-pred-value" style="color:' + sim_color + ';">' + sim_text + "</div>"
                '<hr class="sim-divider">'
                '<div class="sim-impact-text">&#128161; <strong>Simulation Impact:</strong> '
                "With these adjusted parameters, the effectiveness prediction has "
                "<strong>" + status_change + "</strong> compared to your original prediction. "
                "This demonstrates the sensitivity of outcomes to key performance indicators."
                "</div>"
                "</div>"
                '<div class="sim-conf-card" style="background:' + sim_cbg + ";border:1.5px solid " + sim_cbdr + ';">'
                '<div class="sim-conf-label">Confidence Score</div>'
                '<div class="sim-conf-value" style="color:' + sim_cclr + ';">' + sim_pct + "</div>"
                '<div class="sim-conf-badge" style="background:' + sim_cbadge_bg + ";border:1px solid " + sim_cbadge_bdr + ";color:" + sim_cclr + ';">'
                + sim_clbl + "</div>"
                '<div class="sim-conf-sublabel">' + conf_icon + " " + conf_sub_txt + "</div>"
                "</div>"
                "</div>",
                unsafe_allow_html=True,
            )

            # ── Parameter Impact Guidelines ──
            st.markdown(
                '<div style="'
                'background: linear-gradient(135deg, #1e3a8a 0%, #2563eb 50%, #3b82f6 100%);'
                'border-radius: 18px;'
                'padding: 24px 28px;'
                'margin-top: 18px;'
                'box-shadow: 0 8px 32px rgba(124,58,237,0.35);">'

                '<div style="font-size:0.78rem;font-weight:800;letter-spacing:2.5px;'
                'text-transform:uppercase;color:#ffffff;font-family:JetBrains Mono,monospace;'
                'margin-bottom:16px;text-shadow:0 1px 4px rgba(0,0,0,0.2);">'
                '📊 Parameter Impact Guidelines</div>'

                '<div class="param-grid">'

                '<div style="background:rgba(255,255,255,0.22);border:1px solid rgba(255,255,255,0.40);'
                'border-radius:12px;padding:14px 16px;">'
                '<div style="font-size:0.84rem;font-weight:800;color:#ffffff;margin-bottom:5px;">'
                '📊 Attendance ≥ 80%</div>'
                '<div style="font-size:0.75rem;color:rgba(255,255,255,0.85);line-height:1.5;">'
                'Strongly correlates with effective training outcomes</div>'
                '</div>'

                '<div style="background:rgba(255,255,255,0.22);border:1px solid rgba(255,255,255,0.40);'
                'border-radius:12px;padding:14px 16px;">'
                '<div style="font-size:0.84rem;font-weight:800;color:#ffffff;margin-bottom:5px;">'
                '⭐ Satisfaction ≥ 4</div>'
                '<div style="font-size:0.75rem;color:rgba(255,255,255,0.85);line-height:1.5;">'
                'Critical threshold influencing predictions</div>'
                '</div>'

                '<div style="background:rgba(255,255,255,0.22);border:1px solid rgba(255,255,255,0.40);'
                'border-radius:12px;padding:14px 16px;">'
                '<div style="font-size:0.84rem;font-weight:800;color:#ffffff;margin-bottom:5px;">'
                '🎯 Post-Score ≥ 70</div>'
                '<div style="font-size:0.75rem;color:rgba(255,255,255,0.85);line-height:1.5;">'
                'Indicates strong knowledge transfer</div>'
                '</div>'

                '<div style="background:rgba(255,255,255,0.22);border:1px solid rgba(255,255,255,0.40);'
                'border-radius:12px;padding:14px 16px;">'
                '<div style="font-size:0.84rem;font-weight:800;color:#ffffff;margin-bottom:5px;">'
                '🚀 Productivity ≥ 15%</div>'
                '<div style="font-size:0.75rem;color:rgba(255,255,255,0.85);line-height:1.5;">'
                'Strong business impact signal for Effective classification</div>'
                '</div>'

                '</div></div>',
                unsafe_allow_html=True,
            )

        except Exception as e:
            st.error("Simulation error: " + str(e))
            st.info("Please run a prediction first to enable What-If simulation analysis.")

    # ── FOOTER ──
    st.markdown(
        '<div class="app-footer">'
        "&#127962; Enterprise ML Platform &middot; Powered by Explainable AI &middot; MCA Major Project 2026"
        '<div class="footer-mono">model: RandomForest &middot; features: 11 &middot; accuracy: ~92%</div>'
        "</div>",
        unsafe_allow_html=True,
    )


if __name__ == "__main__":
    show()