import streamlit as st
import numpy as np
from PIL import Image
import pandas as pd
from datetime import datetime

from utils.prediction import predict_disease, predict_disease_full
from utils.uncertainty_analysis import analyse_prediction
from utils.recommendation_engine import get_recommendation
from utils.dosage_calculator import calculate_dosage
from utils.safety_alert import pesticide_safety
from utils.reminder import next_spray
from utils.history_manager import save_history
from utils.health_score import health_score
from utils.yield_estimator import yield_loss
from utils.fertilizer_engine import get_fertilizer
from utils.schedule_manager import save_schedule
from utils.translator import translate_text
from utils.weather_service import get_weather, spray_advice
from utils.notification_manager import get_pending_reminder

st.set_page_config(
    page_title="Crop Disease Detection System",
    layout="centered",
    page_icon="",
)

st.markdown(
    """
<style>
/* ============================================================
   COLOUR PALETTE
   Jonquil        #EAC800   primary highlights / buttons
   Arylide Yellow #EAD465   secondary accents
   Vanilla        #F5EAB9   backgrounds / card surfaces
   Olive          #7E8407   sidebar accents / labels
   Dark Moss Green #254E06  headings / strong text
   ============================================================ */

@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stAppViewBlockContainer"] {
    background-color: #F5EAB9 !important;
    font-family: 'Outfit', sans-serif !important;
    color: #254E06 !important;
}
[data-testid="stHeader"] {
    background: transparent !important;
}
section[data-testid="stSidebar"] {
    background: #254E06 !important;
    border-right: 1px solid rgba(37, 78, 6, 0.25) !important;
}
.block-container {
    max-width: 720px !important;
    padding: 2rem 1.5rem 4rem !important;
}

@keyframes fadeInDown {
    from { opacity: 0; transform: translateY(-20px); }
    to { opacity: 1; transform: translateY(0); }
}

@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(20px); }
    to { opacity: 1; transform: translateY(0); }
}

/* HEADER */
.app-header {
    text-align: center;
    padding: 1rem 0 2rem;
    animation: fadeInDown 0.8s ease-out forwards;
}
.app-title {
    font-size: 2.2rem;
    font-weight: 700;
    letter-spacing: -0.5px;
    margin: 0 0 0.5rem;
    background: linear-gradient(135deg, #254E06, #7E8407);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.app-sub {
    font-size: 0.8rem;
    color: #7E8407;
    letter-spacing: 4px;
    text-transform: uppercase;
    font-weight: 500;
}

/* SECTION LABEL */
.sec-label {
    font-size: 1.15rem;
    font-weight: 600;
    letter-spacing: 1px;
    text-transform: uppercase;
    color: #254E06;
    margin: 2.5rem 0 1rem;
    display: flex;
    align-items: center;
    gap: 12px;
}
.sec-label::before {
    content: '';
    width: 24px;
    height: 3px;
    border-radius: 2px;
    background: linear-gradient(90deg, #EAC800, transparent);
    transition: width 0.3s ease;
}
.sec-label:hover::before { width: 40px; }

/* CARDS */
.gcard {
    background: rgba(245, 234, 185, 0.85);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(126, 132, 7, 0.18);
    border-radius: 20px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 16px -2px rgba(37, 78, 6, 0.08), 0 2px 6px -1px rgba(37, 78, 6, 0.04);
    animation: fadeInUp 0.6s ease-out forwards;
}
.gcard:hover {
    transform: translateY(-4px) scale(1.01);
    box-shadow: 0 20px 30px -8px rgba(37, 78, 6, 0.14), 0 8px 12px -4px rgba(37, 78, 6, 0.08);
    border-color: rgba(126, 132, 7, 0.35);
}
.gcard-green  { border-left: 4px solid #7E8407; }
.gcard-red    { border-left: 4px solid #c0392b; }
.gcard-amber  { border-left: 4px solid #EAC800; }
.gcard-violet { border-left: 4px solid #254E06; }
.gcard-cyan   { border-left: 4px solid #EAD465; }
.gcard-blue   { border-left: 4px solid #7E8407; }

/* DETECTION RESULT */
.result-tag {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    letter-spacing: 0.5px;
    text-transform: uppercase;
}
.tag-healthy {
    background: rgba(126, 132, 7, 0.12);
    color: #254E06;
    border: 1px solid rgba(126, 132, 7, 0.35);
}
.tag-disease {
    background: rgba(192, 57, 43, 0.1);
    color: #c0392b;
    border: 1px solid rgba(192, 57, 43, 0.3);
}
.result-name {
    font-size: 1.6rem;
    font-weight: 700;
    margin: 0.5rem 0 0.2rem;
}
.result-meta  { font-size: 0.85rem; color: #7E8407; }
.result-score { font-size: 0.85rem; color: #7E8407; margin-top: 0.5rem; }

/* STAT ROW */
.stat-row {
    display: flex;
    gap: 16px;
    width: 100%;
    margin-bottom: 1rem;
}
.stat-box {
    flex: 1;
    min-width: 0;
    background: rgba(245, 234, 185, 0.7);
    border: 1px solid rgba(126, 132, 7, 0.15);
    border-radius: 16px;
    padding: 1.2rem;
    transition: all 0.3s ease;
}
.stat-box:hover {
    transform: translateY(-2px);
    background: rgba(245, 234, 185, 0.95);
    border-color: rgba(126, 132, 7, 0.3);
}
.stat-label {
    font-size: 0.7rem;
    color: #7E8407;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin: 0 0 0.5rem;
    font-weight: 500;
}
.stat-value {
    font-size: 2rem;
    font-weight: 700;
    line-height: 1;
    margin: 0;
}

/* WEATHER ROW */
.weather-row {
    display: flex;
    gap: 12px;
    width: 100%;
    margin-bottom: 1rem;
}
.weather-box {
    flex: 1;
    min-width: 0;
    background: rgba(245, 234, 185, 0.7);
    border: 1px solid rgba(126, 132, 7, 0.15);
    border-radius: 16px;
    padding: 1rem;
    text-align: center;
    transition: all 0.2s ease;
}
.weather-box:hover {
    background: rgba(245, 234, 185, 0.95);
}
.weather-label {
    font-size: 0.65rem;
    color: #7E8407;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin: 0 0 0.5rem;
    font-weight: 500;
}
.weather-value {
    font-size: 1.4rem;
    font-weight: 700;
    line-height: 1.1;
    margin: 0;
    word-break: break-word;
}

/* INFO ROWS */
.info-row {
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0.7rem 0;
    border-bottom: 1px solid rgba(126, 132, 7, 0.1);
    font-size: 0.9rem;
    transition: background 0.2s ease;
}
.info-row:hover {
    background: rgba(234, 200, 0, 0.08);
    border-radius: 8px;
    padding-left: 8px;
    padding-right: 8px;
    margin-left: -8px;
    margin-right: -8px;
}
.info-row:last-child { border-bottom: none; padding-bottom: 0; }
.info-key { color: #7E8407; font-weight: 500; }
.info-val { font-weight: 600; }

/* SCHEDULE PILL */
.sched-pill {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-top: 0.8rem;
}
.pill-safe   { background: rgba(126, 132, 7, 0.12); color: #254E06; border: 1px solid rgba(126, 132, 7, 0.35); }
.pill-warn   { background: rgba(234, 200, 0, 0.18); color: #7E8407; border: 1px solid rgba(234, 200, 0, 0.4); }
.pill-danger { background: rgba(192, 57, 43, 0.1); color: #c0392b; border: 1px solid rgba(192, 57, 43, 0.3); }

/* COLORS */
.col-green  { color: #7E8407; }
.col-red    { color: #c0392b; }
.col-blue   { color: #254E06; }
.col-amber  { color: #EAC800; }
.col-violet { color: #254E06; }
.col-cyan   { color: #7E8407; }
.col-muted  { color: #254E06; }

/* UPLOAD PLACEHOLDER */
.upload-zone {
    background: rgba(245, 234, 185, 0.6);
    border: 2px dashed rgba(126, 132, 7, 0.35);
    border-radius: 24px;
    padding: 4rem 2rem;
    text-align: center;
    transition: all 0.3s ease;
}
.upload-zone:hover {
    border-color: #EAC800;
    background: rgba(245, 234, 185, 0.85);
    box-shadow: 0 0 30px rgba(234, 200, 0, 0.15);
}
.upload-title { font-size: 1.1rem; font-weight: 600; color: #254E06; margin: 0 0 0.5rem; }
.upload-sub   { font-size: 0.8rem; color: #7E8407; letter-spacing: 1px; }

/* HOW IT WORKS */
.steps-list { display: flex; flex-direction: column; gap: 12px; margin-top: 1rem; }
.step-card {
    background: rgba(245, 234, 185, 0.65);
    border: 1px solid rgba(126, 132, 7, 0.14);
    border-radius: 16px;
    padding: 1rem 1.2rem;
    display: flex;
    align-items: center;
    gap: 1.2rem;
    transition: all 0.3s ease;
}
.step-card:hover {
    transform: translateX(8px);
    background: rgba(245, 234, 185, 0.92);
    border-color: rgba(234, 200, 0, 0.45);
}
.step-num {
    width: 42px;
    height: 42px;
    min-width: 42px;
    background: rgba(234, 200, 0, 0.18);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.95rem;
    font-weight: 700;
    color: #7E8407;
    transition: all 0.3s ease;
}
.step-card:hover .step-num {
    background: #EAC800;
    color: #254E06;
    box-shadow: 0 4px 12px rgba(234, 200, 0, 0.35);
}
.step-name { font-size: 0.95rem; font-weight: 600; color: #254E06; margin: 0; }
.step-desc { font-size: 0.8rem; color: #7E8407; margin: 0.2rem 0 0; }

/* STATUS DOT */
.status-dot {
    width: 8px;
    height: 8px;
    background: #EAC800;
    border-radius: 50%;
    display: inline-block;
    margin-right: 8px;
    box-shadow: 0 0 10px rgba(234, 200, 0, 0.6);
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(234, 200, 0, 0.7); }
    70% { transform: scale(1); box-shadow: 0 0 0 6px rgba(234, 200, 0, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(234, 200, 0, 0); }
}

/* STREAMLIT OVERRIDES */
[data-testid="stFileUploader"] > div:first-child {
    background: rgba(245, 234, 185, 0.55) !important;
    border: 2px dashed rgba(126, 132, 7, 0.4) !important;
    border-radius: 20px !important;
}
[data-testid="stFileUploader"] > div:first-child:hover {
    background: rgba(245, 234, 185, 0.85) !important;
    border-color: #EAC800 !important;
    box-shadow: 0 0 25px rgba(234, 200, 0, 0.2) !important;
}
[data-testid="stFileUploader"] label {
    color: #254E06 !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
}
[data-testid="stFileUploader"] button,
[data-testid="stFileUploaderDropzone"] button {
    background: rgba(234, 200, 0, 0.12) !important;
    color: #254E06 !important;
    border: 1px solid rgba(234, 200, 0, 0.45) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.3s ease !important;
}
[data-testid="stFileUploader"] button:hover,
[data-testid="stFileUploaderDropzone"] button:hover {
    background: #EAC800 !important;
    color: #254E06 !important;
    box-shadow: 0 4px 14px rgba(234, 200, 0, 0.35) !important;
    transform: translateY(-2px) !important;
}
div[data-testid="stNumberInput"] input {
    background: rgba(245, 234, 185, 0.8) !important;
    border: 1px solid rgba(126, 132, 7, 0.3) !important;
    color: #254E06 !important;
    border-radius: 12px !important;
    font-family: 'Outfit', sans-serif !important;
    transition: all 0.3s ease !important;
}
div[data-testid="stNumberInput"] input:focus {
    border-color: #EAC800 !important;
    box-shadow: 0 0 0 2px rgba(234, 200, 0, 0.2) !important;
}
div[data-testid="stSelectbox"] > div > div {
    background: rgba(245, 234, 185, 0.8) !important;
    border: 1px solid rgba(126, 132, 7, 0.25) !important;
    color: #254E06 !important;
    border-radius: 12px !important;
    transition: all 0.3s ease !important;
}
div[data-testid="stSelectbox"] > div > div:hover {
    border-color: #EAC800 !important;
    background: rgba(245, 234, 185, 0.98) !important;
}
.stButton > button {
    background: linear-gradient(135deg, rgba(234, 200, 0, 0.15), rgba(234, 212, 101, 0.15)) !important;
    color: #254E06 !important;
    border: 1px solid rgba(234, 200, 0, 0.4) !important;
    border-radius: 12px !important;
    padding: 0.7rem 2rem !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    width: 100% !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #EAC800, #EAD465) !important;
    color: #254E06 !important;
    border-color: transparent !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 20px -5px rgba(234, 200, 0, 0.4) !important;
}
[data-testid="stImage"] img {
    border-radius: 20px !important;
    border: 1px solid rgba(126, 132, 7, 0.2) !important;
    display: block !important;
    margin: 0 auto !important;
    max-height: 400px !important;
    object-fit: contain !important;
    box-shadow: 0 10px 25px -5px rgba(37, 78, 6, 0.15) !important;
}
div[data-testid="stMarkdownContainer"] p { color: #7E8407; }
label,
.stNumberInput label,
.stSelectbox label {
    color: #7E8407 !important;
    font-size: 0.75rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 1.5px !important;
    margin-bottom: 0.5rem !important;
}
</style>
""",
    unsafe_allow_html=True,
)

# ══════════════════════════════════════════════════════════════════════════════
# PERSISTENT SPRAY SCHEDULE NOTIFICATION
# ── Architecture ──────────────────────────────────────────────────────────────
#  1. On first page load each session → load reminder from CSV once
#  2. Show a native st.toast() for ~5 s (auto-disappears, no JS needed)
#  3. Inject a fixed-position bell button (top-right) via CSS + a real
#     st.button hidden behind it — clicking the visible bell triggers the
#     hidden button which flips bell_panel_open in session state
#  4. When bell_panel_open == True → render the full detail panel inline
#     just before the main header
# ══════════════════════════════════════════════════════════════════════════════

# ── Session state initialisation (runs on every Streamlit rerun, but guards
#    ensure each key is created only once per browser session) ─────────────────
if "spray_notification_checked" not in st.session_state:
    st.session_state["spray_notification_checked"] = False
if "spray_toast_shown" not in st.session_state:
    st.session_state["spray_toast_shown"] = False
if "bell_panel_open" not in st.session_state:
    st.session_state["bell_panel_open"] = False

# ── One-time reminder load per session ────────────────────────────────────────
if not st.session_state["spray_notification_checked"]:
    st.session_state["spray_notification_checked"] = True
    st.session_state["_pending_reminder"] = get_pending_reminder()

_reminder = st.session_state.get("_pending_reminder")

# ── TOAST — shown once per session via st.toast() (Streamlit ≥ 1.27) ──────────
# st.toast auto-dismisses after ~4-5 s; we guard with spray_toast_shown so
# normal reruns (dropdown changes, button clicks, file uploads) never
# re-trigger it.
if _reminder and not st.session_state["spray_toast_shown"]:
    st.session_state["spray_toast_shown"] = True
    _s = _reminder["status"]
    if _s == "overdue":
        _toast_icon = "⚠️"
        _toast_msg  = "Spray Reminder — Overdue!"
    elif _s == "today":
        _toast_icon = "🔔"
        _toast_msg  = "Spray Reminder — Due Today!"
    else:
        _toast_icon = "🔔"
        _toast_msg  = "Upcoming Spray Reminder"
    # duration=5 keeps the toast visible for 5 seconds then auto-hides it
    st.toast(f"{_toast_icon}  {_toast_msg}", icon=None)

# ── BELL BUTTON CSS — position it fixed top-right using CSS injection ──────────
# We render a real st.button whose Streamlit-generated wrapper is then
# repositioned via CSS to sit in the top-right corner.  A badge <span>
# overlays the bell character to show the pending-reminder indicator.
# The button key is unique; its wrapper div gets a custom data attribute
# we target in CSS.

# ── BELL BUTTON — fixed top-right via CSS + real st.button ───────────────────
# Strategy: wrap the bell button in a st.container(), inject a unique CSS
# class name into the DOM via a zero-height marker div, then use the
# adjacent-sibling selector to target the button wrapper and reposition it.
# This is the most reliable Streamlit-native approach without JavaScript.

_bell_badge_css = ""
_badge_html     = ""

if _reminder:
    _s     = _reminder["status"]
    _total = _reminder.get("total_count", 1)
    if _s == "overdue":
        _badge_color = "#c0392b"
    elif _s == "today":
        _badge_color = "#7E8407"
    else:
        _badge_color = "#EAC800"

    _badge_html = (
        "<span style='"
        "position:absolute;top:-5px;right:-5px;"
        f"background:{_badge_color};"
        "color:#fff;border-radius:50%;width:18px;height:18px;"
        "font-size:0.62rem;font-weight:700;display:flex;"
        "align-items:center;justify-content:center;"
        "box-shadow:0 1px 4px rgba(0,0,0,0.3);'>"
        f"{_total if _total <= 9 else '9+'}"
        "</span>"
    )

# Inject CSS for the fixed bell container
st.markdown(
    "<style>"
    "#spray-bell-container{"
    "position:fixed!important;top:0.55rem!important;right:7.5rem!important;"
    "z-index:99999!important;display:flex!important;align-items:center!important;"
    "}"
    "#spray-bell-container .stButton>button{"
    "background:rgba(245,234,185,0.92)!important;"
    "border:1.5px solid rgba(126,132,7,0.35)!important;"
    "border-radius:50%!important;"
    "width:38px!important;min-width:38px!important;height:38px!important;"
    "padding:0!important;font-size:1.2rem!important;line-height:1!important;"
    "box-shadow:0 2px 10px rgba(37,78,6,0.15)!important;"
    "transition:all 0.2s ease!important;"
    "color:#254E06!important;"
    "}"
    "#spray-bell-container .stButton>button:hover{"
    "background:#EAC800!important;transform:scale(1.12)!important;"
    "box-shadow:0 4px 16px rgba(234,200,0,0.45)!important;"
    "border-color:#EAC800!important;"
    "}"
    "#spray-bell-badge{"
    "position:fixed!important;top:0.3rem!important;right:7.35rem!important;"
    "z-index:100000!important;pointer-events:none!important;"
    "}"
    "</style>",
    unsafe_allow_html=True,
)

# Render the bell button inside a named div
st.markdown("<div id='spray-bell-container'>", unsafe_allow_html=True)
if _reminder:
    if st.button("🔔", key="bell_btn", help="View Spray Reminders", type="secondary"):
        st.session_state["bell_panel_open"] = not st.session_state["bell_panel_open"]
        st.rerun()
else:
    # No reminders — static silent bell, no click needed
    st.markdown(
        "<div style='width:42px;height:42px;border-radius:50%;display:flex;"
        "align-items:center;justify-content:center;font-size:1.3rem;"
        "background:rgba(245,234,185,0.6);border:1.5px solid rgba(126,132,7,0.15);"
        "color:#7E8407;opacity:0.5;cursor:default;'>🔔</div>",
        unsafe_allow_html=True,
    )
st.markdown("</div>", unsafe_allow_html=True)

# Badge overlay (separate fixed div on top of bell)
if _reminder:
    st.markdown(
        f"<div id='spray-bell-badge'>{_badge_html}</div>",
        unsafe_allow_html=True,
    )

# ── FULL NOTIFICATION PANEL ────────────────────────────────────────────────────
# Shown inline when bell_panel_open == True.
# Uses the same per-status visual palette as the original banner.

if st.session_state["bell_panel_open"] and _reminder:
    _status     = _reminder["status"]
    _spray_date = _reminder["spray_date"]
    _plant      = _reminder["plant"]
    _disease    = _reminder["disease"]
    _days_diff  = _reminder["days_diff"]
    _ov_count   = _reminder["overdue_count"]

    # Per-status colours
    if _status == "upcoming":
        _bg    = "linear-gradient(135deg,rgba(234,200,0,0.18),rgba(245,234,185,0.96))"
        _bdr   = "#EAC800"
        _icon  = "🔔"
        _ttl   = "Upcoming Spray Reminder"
        _tcol  = "#7E8407"
        _days_label = (
            f"<span style='font-size:1.4rem;font-weight:700;color:#254E06;'>{_days_diff}</span>"
            f"<span style='font-size:0.85rem;color:#7E8407;margin-left:4px;'>"
            f"day{'s' if _days_diff != 1 else ''} remaining</span>"
        )
    elif _status == "today":
        _bg    = "linear-gradient(135deg,rgba(126,132,7,0.2),rgba(245,234,185,0.96))"
        _bdr   = "#7E8407"
        _icon  = "🌿"
        _ttl   = "Spray Reminder — Due Today!"
        _tcol  = "#254E06"
        _days_label = "<span style='font-size:1rem;font-weight:700;color:#254E06;'>Scheduled for today</span>"
    else:
        _bg    = "linear-gradient(135deg,rgba(192,57,43,0.12),rgba(245,234,185,0.96))"
        _bdr   = "#c0392b"
        _icon  = "⚠️"
        _ttl   = "Spray Reminder — Overdue!"
        _tcol  = "#c0392b"
        _od    = abs(_days_diff)
        _days_label = (
            f"<span style='font-size:1.4rem;font-weight:700;color:#c0392b;'>{_od}</span>"
            f"<span style='font-size:0.85rem;color:#c0392b;margin-left:4px;'>"
            f"day{'s' if _od != 1 else ''} overdue</span>"
        )

    # Body guidance
    if _status == "upcoming":
        _body_txt = (
            "Your next spray is scheduled for "
            f"<strong>{_spray_date.strftime('%d %B %Y')}</strong>."
        )
    elif _status == "today":
        _body_txt = (
            "Your scheduled spray date is <strong>today</strong>. "
            "Please check your crop and follow the recommended product instructions."
        )
    else:
        _body_txt = (
            "Your scheduled spray date was "
            f"<strong>{_spray_date.strftime('%d %B %Y')}</strong>. "
            "Please review your crop condition and decide whether spraying is still appropriate."
        )

    # Info rows
    _rs  = "display:flex;justify-content:space-between;padding:0.4rem 0;font-size:0.85rem;"
    _rsb = "display:flex;justify-content:space-between;padding:0.4rem 0;border-bottom:1px solid rgba(126,132,7,0.1);font-size:0.85rem;"
    _ks  = "color:#7E8407;font-weight:500;"
    _vs  = "color:#254E06;font-weight:600;"

    _irows = ""
    if _plant:
        _irows += f"<div style='{_rsb}'><span style='{_ks}'>Crop / Plant</span><span style='{_vs}'>{_plant}</span></div>"
    if _disease:
        _irows += f"<div style='{_rsb}'><span style='{_ks}'>Disease</span><span style='{_vs}'>{_disease}</span></div>"
    _irows += f"<div style='{_rs}'><span style='{_ks}'>Spray Date</span><span style='{_vs}'>{_spray_date.strftime('%d %B %Y')}</span></div>"

    _ov_note = ""
    if _status == "overdue" and _ov_count > 1:
        _ov_note = (
            f"<div style='font-size:0.75rem;color:#c0392b;margin-top:0.6rem;padding:0.4rem 0.6rem;"
            f"background:rgba(192,57,43,0.07);border-radius:8px;'>"
            f"&#9888; {_ov_count} overdue reminder{'s' if _ov_count > 1 else ''} found. "
            "Review all in the Spray Schedule section below.</div>"
        )

    _panel_html = (
        f"<div style='background:{_bg};border:1.5px solid {_bdr};"
        "border-radius:20px;padding:1.4rem 1.6rem;margin-bottom:1.2rem;"
        "box-shadow:0 6px 24px -4px rgba(37,78,6,0.13);"
        "animation:fadeInDown 0.4s ease-out forwards;'>"

        # Title row
        "<div style='display:flex;align-items:center;gap:10px;margin-bottom:1rem;'>"
        f"<span style='font-size:1.3rem;'>{_icon}</span>"
        f"<span style='font-size:1.05rem;font-weight:700;color:{_tcol};letter-spacing:0.2px;'>{_ttl}</span>"
        "</div>"

        # Days badge
        "<div style='text-align:center;background:rgba(255,255,255,0.5);border-radius:14px;"
        "padding:0.65rem 1rem;margin-bottom:0.9rem;'>"
        f"{_days_label}"
        "</div>"

        # Body
        f"<div style='font-size:0.87rem;color:#254E06;line-height:1.65;margin-bottom:0.85rem;'>{_body_txt}</div>"

        # Info table
        "<div style='background:rgba(255,255,255,0.45);border-radius:12px;padding:0.4rem 0.75rem;margin-bottom:0.4rem;'>"
        f"{_irows}"
        "</div>"

        f"{_ov_note}"

        # Footer note
        "<div style='font-size:0.68rem;color:#7E8407;margin-top:0.65rem;'>"
        "&#128161; This reminder is saved persistently and will reappear next session."
        "</div>"
        "</div>"
    )

    st.markdown(_panel_html, unsafe_allow_html=True)

    if st.button("✕  Close Reminder Panel", key="close_bell_panel"):
        st.session_state["bell_panel_open"] = False
        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# END NOTIFICATION BLOCK
# ══════════════════════════════════════════════════════════════════════════════

# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
    <div style='padding:1.4rem 0.5rem 0.8rem; text-align:center;'>
        <div style='font-size:1.1rem; font-weight:700; color:#F5EAB9; letter-spacing:-0.3px;'>Plant Disease Detector</div>
        <div style='font-size:0.62rem; color:#EAD465; letter-spacing:2.5px; text-transform:uppercase; margin-top:0.3rem;'>Plant Health System</div>
    </div>
    <div style='background:rgba(234,200,0,0.12); border-radius:10px; padding:0.75rem 1rem; margin:0.5rem 0 1rem; border:1px solid rgba(234,200,0,0.25);'>
        <div style='font-size:0.7rem; font-weight:600; color:#EAC800; margin-bottom:0.3rem;'>System Status</div>
        <div style='font-size:0.7rem; color:#EAD465; display:flex; align-items:center; gap:6px;'>
            <span class='status-dot'></span>
            AI Model Ready
        </div>
    </div>
    <hr style='border:none; border-top:1px solid rgba(234,200,0,0.18); margin:0 0 1rem;'>
    """,
        unsafe_allow_html=True,
    )

    language = st.selectbox("Language", ["English", "Hindi", "Marathi"])

    st.markdown(
        """
    <hr style='border:none; border-top:1px solid rgba(234,200,0,0.18); margin:1rem 0;'>
    <div style='font-size:0.62rem; color:#EAD465; letter-spacing:2.5px; text-transform:uppercase; margin-bottom:0.8rem;'>How to Use</div>
    """,
        unsafe_allow_html=True,
    )

    for num, title, desc in [
        ("01", "Upload", "Clear leaf photo"),
        ("02", "Detect", "AI diagnosis"),
        ("03", "Treat", "Get treatment plan"),
        ("04", "Protect", "Set reminders"),
    ]:
        st.markdown(
            f"""
        <div style='display:flex; align-items:center; gap:10px; padding:0.55rem 0.7rem;
                    border-radius:9px; margin-bottom:0.3rem;'>
            <span style='font-size:0.68rem; font-weight:700; color:#EAC800; min-width:22px;'>{num}</span>
            <span style='font-size:0.82rem; color:#EAD465;'>
                <strong style='color:#F5EAB9; display:block; font-size:0.85rem;'>{title}</strong>
                {desc}
            </span>
        </div>
        """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
    <hr style='border:none; border-top:1px solid rgba(234,200,0,0.18); margin:1rem 0;'>
    <div style='background:rgba(234,200,0,0.1); border-radius:10px; padding:0.9rem 1rem; border:1px solid rgba(234,200,0,0.2);'>
        <div style='font-size:0.68rem; color:#EAC800; font-weight:600; margin-bottom:0.4rem; text-transform:uppercase; letter-spacing:1px;'>Pro Tip</div>
        <div style='font-size:0.72rem; color:#EAD465; line-height:1.65;'>
            Use well-lit photos for more accurate disease detection. Focus on affected leaf areas.
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

# ── HEADER ─────────────────────────────────────────────────────────────────────
st.markdown(
    """
<div class='app-header'>
    <div class='app-title'>AI Crop Disease Detection System</div>
    <div class='app-sub'>Upload &middot; Detect &middot; Treat &middot; Protect</div>
</div>
""",
    unsafe_allow_html=True,
)

# ── FILE UPLOAD ────────────────────────────────────────────────────────────────
st.markdown(
    f"<div class='sec-label'>{translate_text('Scan Leaf', language)}</div>",
    unsafe_allow_html=True,
)
uploaded_file = st.file_uploader(
    translate_text("Upload a crop leaf image", language),
    type=["jpg", "png", "jpeg"],
    label_visibility="collapsed",
)

# ══════════════════════════════════════════════════════════════════════════════
if uploaded_file:
    image = Image.open(uploaded_file).convert("RGB")
    max_w = 400
    if image.width > max_w:
        image = image.resize(
            (max_w, int(image.height * max_w / image.width)), Image.LANCZOS
        )
    st.image(image, use_container_width=False, width=max_w)

    img = np.array(image)
    disease, Detection_score, _probs = predict_disease_full(img)

    if "___" in disease:
        plant, disease_name = disease.split("___")
    else:
        plant, disease_name = "Unknown", disease

    disease_name = disease_name.replace("_", " ").title()
    is_healthy = "healthy" in disease.lower()

    pesticide, dosage, interval = get_recommendation(disease)
    save_history(plant, disease_name, Detection_score, pesticide)

    if Detection_score < 0.75:
        st.warning(translate_text("Low confidence — try a clearer image.", language))

    # Detection Result
    st.markdown(
        f"<div class='sec-label'>{translate_text('Detection Result', language)}</div>",
        unsafe_allow_html=True,
    )
    tag_cls = "tag-healthy" if is_healthy else "tag-disease"
    tag_txt = "Healthy Plant" if is_healthy else "Disease Detected"
    name_col = "#7E8407" if is_healthy else "#c0392b"
    card_acc = "gcard-green" if is_healthy else "gcard-red"

    st.markdown(
        f"""
    <div class='gcard {card_acc}'>
        <span class='result-tag {tag_cls}'>{tag_txt}</span>
        <div class='result-name' style='color:{name_col};'>{disease_name}</div>
        <div class='result-meta'>Plant &nbsp;&middot;&nbsp; {plant}</div>
        <div class='result-score'>Detection_score &nbsp;<strong style='color:#254E06;'>{Detection_score * 100:.1f}%</strong></div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # ══════════════════════════════════════════════════════════════════════════
    # PREDICTION CONFIDENCE & UNCERTAINTY ANALYSIS (NEW SECTION)
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown(
        "<div class='sec-label'>Prediction Confidence & Uncertainty Analysis</div>",
        unsafe_allow_html=True,
    )

    # Run analysis only if we have valid probabilities
    _analysis = analyse_prediction(_probs) if _probs is not None else analyse_prediction(None)

    _conf    = _analysis["confidence"]
    _entropy = _analysis["entropy"]
    _top_k   = _analysis["top_k"]
    _rel     = _analysis["reliability"]

    # ── A. Probability Distribution ───────────────────────────────────────────
    if _analysis["valid"] and _top_k:
        _labels  = [d["label"] for d in _top_k]
        _pct_vals = [d["percentage"] for d in _top_k]

        # Bar chart using st.bar_chart (pd is already imported at the top of app.py)
        _chart_df = pd.DataFrame(
            {"Probability (%)": _pct_vals}, index=_labels
        )

        st.markdown(
            """
<div class='gcard gcard-blue'>
    <div style='font-size:0.78rem; font-weight:600; color:#7E8407;
                text-transform:uppercase; letter-spacing:1.2px; margin-bottom:0.75rem;'>
        A &nbsp;&middot;&nbsp; Top-3 Class Probability Distribution
    </div>
""",
            unsafe_allow_html=True,
        )
        st.bar_chart(_chart_df, height=180, use_container_width=True)

        # Probability rows
        for _i, _d in enumerate(_top_k):
            _rank_col = "#254E06" if _i == 0 else "#7E8407"
            st.markdown(
                f"""
<div class='info-row'>
    <span class='info-key' style='color:{_rank_col};'>
        {'🥇' if _i == 0 else ('🥈' if _i == 1 else '🥉')} {_d["label"]}
    </span>
    <span class='info-val' style='color:{_rank_col};'>{_d["percentage"]:.2f}%</span>
</div>
""",
                unsafe_allow_html=True,
            )
        st.markdown("</div>", unsafe_allow_html=True)

    # ── B. Model Confidence ────────────────────────────────────────────────────
    _conf_color = (
        "#7E8407" if _conf["level"] == "High"
        else "#EAC800" if _conf["level"] == "Moderate"
        else "#c0392b"
    )
    _conf_acc   = (
        "gcard-green" if _conf["level"] == "High"
        else "gcard-amber" if _conf["level"] == "Moderate"
        else "gcard-red"
    )

    st.markdown(
        f"""
<div class='gcard {_conf_acc}' style='margin-top:0.5rem;'>
    <div style='font-size:0.78rem; font-weight:600; color:#7E8407;
                text-transform:uppercase; letter-spacing:1.2px; margin-bottom:0.75rem;'>
        B &nbsp;&middot;&nbsp; Model Confidence
    </div>
    <div class='info-row'>
        <span class='info-key'>Predicted Disease</span>
        <span class='info-val' style='color:{_conf_color};'>{disease_name}</span>
    </div>
    <div class='info-row'>
        <span class='info-key'>Top-Class Probability</span>
        <span class='info-val' style='color:{_conf_color};'>{_conf["percentage"]:.1f}%</span>
    </div>
    <div class='info-row'>
        <span class='info-key'>Confidence Category</span>
        <span class='info-val' style='color:{_conf_color};'>{_conf["level"]}</span>
    </div>
    <div style='font-size:0.82rem; color:#7E8407; margin-top:0.8rem; line-height:1.65;
                padding:0.6rem 0.8rem; background:rgba(234,200,0,0.08); border-radius:10px;'>
        {_conf["message"]}
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # ── C. Uncertainty Analysis ────────────────────────────────────────────────
    _ent_color = (
        "#7E8407" if _entropy.get("uncertainty_level") == "Low"
        else "#EAC800" if _entropy.get("uncertainty_level") == "Moderate"
        else "#c0392b"
    )
    _ent_acc   = (
        "gcard-green" if _entropy.get("uncertainty_level") == "Low"
        else "gcard-amber" if _entropy.get("uncertainty_level") == "Moderate"
        else "gcard-red"
    )

    if _analysis["valid"] and _entropy.get("entropy") is not None:
        st.markdown(
            f"""
<div class='gcard {_ent_acc}' style='margin-top:0.5rem;'>
    <div style='font-size:0.78rem; font-weight:600; color:#7E8407;
                text-transform:uppercase; letter-spacing:1.2px; margin-bottom:0.75rem;'>
        C &nbsp;&middot;&nbsp; Shannon Entropy Uncertainty Analysis
    </div>
    <div class='info-row'>
        <span class='info-key'>Shannon Entropy H(P)</span>
        <span class='info-val' style='color:{_ent_color};'>{_entropy["entropy"]:.4f} nats</span>
    </div>
    <div class='info-row'>
        <span class='info-key'>Normalised Entropy H&#8345;</span>
        <span class='info-val' style='color:{_ent_color};'>{_entropy["normalised_entropy"]:.4f}</span>
    </div>
    <div class='info-row'>
        <span class='info-key'>Uncertainty (%)</span>
        <span class='info-val' style='color:{_ent_color};'>{_entropy["uncertainty_pct"]:.2f}%</span>
    </div>
    <div class='info-row'>
        <span class='info-key'>Uncertainty Category</span>
        <span class='info-val' style='color:{_ent_color};'>{_entropy["uncertainty_level"]}</span>
    </div>
    <div style='font-size:0.75rem; color:#7E8407; margin-top:0.75rem; line-height:1.6;
                padding:0.5rem 0.7rem; background:rgba(126,132,7,0.07); border-radius:8px;'>
        Formula: H(P) = &minus;&Sigma; P(i) &times; log(P(i)) &nbsp;|&nbsp;
        H&#8345; = H(P) / log(N) &nbsp;|&nbsp; N = {_entropy["n_classes"]} classes &nbsp;|&nbsp;
        Thresholds: Low &le;30% &middot; Moderate 30&ndash;60% &middot; High &gt;60%
    </div>
</div>
""",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
<div class='gcard {_ent_acc}' style='margin-top:0.5rem;'>
    <div style='font-size:0.78rem; font-weight:600; color:#7E8407;
                text-transform:uppercase; letter-spacing:1.2px; margin-bottom:0.5rem;'>
        C &nbsp;&middot;&nbsp; Shannon Entropy Uncertainty Analysis
    </div>
    <div style='font-size:0.84rem; color:#c0392b;'>
        Uncertainty data unavailable — probabilities could not be read from this prediction.
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

    # ── D. Prediction Reliability Summary ────────────────────────────────────
    _sum_acc = (
        "gcard-green" if _rel["color_hint"] == "green"
        else "gcard-amber" if _rel["color_hint"] == "amber"
        else "gcard-red"
    )
    _sum_icon = (
        "✅" if _rel["color_hint"] == "green"
        else "⚠️" if _rel["color_hint"] == "amber"
        else "❌"
    )
    _sum_color = (
        "#7E8407" if _rel["color_hint"] == "green"
        else "#EAC800" if _rel["color_hint"] == "amber"
        else "#c0392b"
    )

    st.markdown(
        f"""
<div class='gcard {_sum_acc}' style='margin-top:0.5rem;'>
    <div style='font-size:0.78rem; font-weight:600; color:#7E8407;
                text-transform:uppercase; letter-spacing:1.2px; margin-bottom:0.75rem;'>
        D &nbsp;&middot;&nbsp; Prediction Reliability Summary
    </div>
    <div style='font-size:1.15rem; font-weight:700; color:{_sum_color}; margin-bottom:0.5rem;'>
        {_sum_icon} {_rel["summary_text"]}
    </div>
    <div style='font-size:0.82rem; color:#7E8407; line-height:1.65;
                padding:0.6rem 0.8rem; background:rgba(234,200,0,0.08); border-radius:10px;'>
        {_conf["guidance"]}
    </div>
    <div style='font-size:0.72rem; color:#7E8407; margin-top:0.65rem; line-height:1.5;'>
        ⚠️ These values reflect the model&apos;s internal probability distribution and are
        not scientifically calibrated confidence scores or guarantees of correctness.
        Always verify with expert agronomic advice.
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # ── Low-confidence user warning ───────────────────────────────────────────
    if _conf["is_low_confidence"]:
        st.warning(
            "⚠️  Low model confidence detected. "
            "The model could not confidently identify the disease. "
            "Please upload a clearer, well-lit photograph of the affected leaf area."
        )

    # ══════════════════════════════════════════════════════════════════════════
    # END OF NEW SECTION
    # ══════════════════════════════════════════════════════════════════════════

    # Crop Health
    st.markdown(
        f"<div class='sec-label'>{translate_text('Crop Health', language)}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
    <div class='stat-row'>
        <div class='stat-box'>
            <div class='stat-label'>Health Score</div>
            <div class='stat-value col-green'>{health_score(disease)}%</div>
        </div>
        <div class='stat-box'>
            <div class='stat-label'>Yield Loss</div>
            <div class='stat-value col-red'>{yield_loss(disease)}</div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Pesticide Recommendation
    st.markdown(
        f"<div class='sec-label'>{translate_text('Pesticide Recommendation', language)}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
    <div class='gcard gcard-green'>
        <div class='info-row'>
            <span class='info-key'>Recommended</span>
            <span class='info-val col-green'>{pesticide}</span>
        </div>
        <div class='info-row'>
            <span class='info-key'>Dosage per Litre</span>
            <span class='info-val col-muted'>{dosage}</span>
        </div>
        <div class='info-row'>
            <span class='info-key'>Spray Interval</span>
            <span class='info-val col-amber'>{interval}</span>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Dosage Calculator
    st.markdown(
        f"<div class='sec-label'>{translate_text('Dosage Calculator', language)}</div>",
        unsafe_allow_html=True,
    )
    tank = st.number_input(
        translate_text("Tank Size (Litres)", language),
        min_value=1,
        max_value=500,
        value=10,
        key="tank_input",
    )
    per_litre, total, unit = calculate_dosage(dosage, tank)
    st.markdown(
        f"""
    <div class='stat-row'>
        <div class='stat-box'>
            <div class='stat-label'>Per Litre</div>
            <div class='stat-value col-blue' style='font-size:1.5rem; margin-top:4px;'>{per_litre}</div>
        </div>
        <div class='stat-box'>
            <div class='stat-label'>For {tank} L</div>
            <div class='stat-value col-green' style='font-size:1.5rem; margin-top:4px;'>{total}</div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Fertilizer Recommendation
    fert, usage, freq = get_fertilizer(disease)
    st.markdown(
        f"<div class='sec-label'>{translate_text('Fertilizer Recommendation', language)}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
    <div class='gcard gcard-violet'>
        <div class='info-row'>
            <span class='info-key'>Fertilizer</span>
            <span class='info-val col-violet'>{fert}</span>
        </div>
        <div class='info-row'>
            <span class='info-key'>Usage</span>
            <span class='info-val col-cyan'>{usage}</span>
        </div>
        <div class='info-row'>
            <span class='info-key'>Frequency</span>
            <span class='info-val col-amber'>{freq}</span>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Safety Instructions
    st.markdown(
        f"<div class='sec-label'>{translate_text('Safety Instructions', language)}</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        f"""
    <div class='gcard gcard-amber'>
        <div style='font-size:0.86rem; color:#7E8407; line-height:1.75;'>
            {pesticide_safety(pesticide)}
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Weather-Based Spray Recommendation
    st.markdown(
        "<div class='sec-label'>Weather-Based Spray Advice</div>",
        unsafe_allow_html=True,
    )
    city = st.selectbox(
        "Select your city",
        ["Pune", "Mumbai", "Nagpur", "Delhi", "Bangalore", "Hyderabad", "Ahilyanagar"],
    )

    weather = get_weather(city) or {
        "temperature": 28,
        "humidity": 65,
        "condition": "Clear",
    }

    st.markdown(
        f"""
    <div class='weather-row'>
        <div class='weather-box'>
            <div class='weather-label'>Temperature</div>
            <div class='weather-value col-amber'>{weather["temperature"]}°C</div>
        </div>
        <div class='weather-box'>
            <div class='weather-label'>Humidity</div>
            <div class='weather-value col-blue'>{weather["humidity"]}%</div>
        </div>
        <div class='weather-box'>
            <div class='weather-label'>Condition</div>
            <div class='weather-value col-violet' style='font-size:1.05rem;'>{weather["condition"]}</div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    advice = spray_advice(weather)
    advice_acc = (
        "gcard-red"
        if "Avoid spraying" in advice
        else "gcard-amber"
        if "High humidity" in advice or "Too hot" in advice
        else "gcard-green"
    )
    st.markdown(
        f"""
    <div class='gcard {advice_acc}'>
        <div style='font-size:0.88rem; color:#254E06; line-height:1.6;'>
            <span style='font-weight:700; color:#254E06;'>Spray Advice: </span>{advice}
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # Spray Schedule
    st.markdown(
        f"<div class='sec-label'>{translate_text('Next Spray Schedule', language)}</div>",
        unsafe_allow_html=True,
    )
    next_date = next_spray(interval)

    def days_remaining(nd):
        return (datetime.strptime(nd, "%d-%m-%Y") - datetime.today()).days

    days_left = days_remaining(next_date)
    if days_left <= 2:
        pill_cls, pill_txt = "pill-danger", "Spray due — act now"
    elif days_left <= 5:
        pill_cls, pill_txt = "pill-warn", "Spray coming up"
    else:
        pill_cls, pill_txt = "pill-safe", "Schedule on track"

    st.markdown(
        f"""
    <div class='gcard gcard-cyan'>
        <div class='info-row'>
            <span class='info-key'>Next Spray Date</span>
            <span class='info-val col-muted'>{next_date}</span>
        </div>
        <div class='info-row'>
            <span class='info-key'>Days Remaining</span>
            <span class='info-val col-cyan'>{days_left} days</span>
        </div>
        <div style='margin-top:0.4rem;'>
            <span class='sched-pill {pill_cls}'>{pill_txt}</span>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    if st.button(translate_text("Set Spray Reminder", language)):
        save_schedule(plant, disease_name, next_date)
        st.success(translate_text("Reminder saved successfully!", language))

    # History
    st.markdown(
        f"<div class='sec-label'>{translate_text('History', language)}</div>",
        unsafe_allow_html=True,
    )
    try:
        df = pd.read_csv("database/history.csv")
        st.dataframe(df.tail(5), use_container_width=True, hide_index=True)
    except Exception:
        st.info(translate_text("No history available yet.", language))

# ══════════════════════════════════════════════════════════════════════════════
else:
    st.markdown(
        """
    <div class='upload-zone'>
        <div class='upload-title'>Drop a leaf image here to begin</div>
        <div class='upload-sub'>JPG &nbsp;&middot;&nbsp; PNG &nbsp;&middot;&nbsp; JPEG</div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    st.markdown("<div class='sec-label'>How It Works</div>", unsafe_allow_html=True)
    st.markdown(
        """
    <div class='steps-list'>
        <div class='step-card'>
            <div class='step-num'>01</div>
            <div>
                <div class='step-name'>Upload</div>
                <div class='step-desc'>Upload a clear photo of the affected leaf</div>
            </div>
        </div>
        <div class='step-card'>
            <div class='step-num'>02</div>
            <div>
                <div class='step-name'>AI Detection</div>
                <div class='step-desc'>Our AI analyzes the image for diseases</div>
            </div>
        </div>
        <div class='step-card'>
            <div class='step-num'>03</div>
            <div>
                <div class='step-name'>Treatment Plan</div>
                <div class='step-desc'>Get recommended pesticides and dosages</div>
            </div>
        </div>
        <div class='step-card'>
            <div class='step-num'>04</div>
            <div>
                <div class='step-name'>Protect</div>
                <div class='step-desc'>Set reminders and monitor crop health</div>
            </div>
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )