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
from utils.notification_manager import get_pending_reminder, get_all_reminders

st.set_page_config(
    page_title="Crop Disease Detection System",
    layout="centered",
    page_icon="",
)

st.markdown(
    """
<style>
/* ============================================================
   COLOUR PALETTE — Wheat & Sage Green
   Light Blue Grey  #D9E2ED   main page background
   Muted Sage Green #6D7E69   sidebar, primary elements
   Pale Cream       #F4EBCA   cards, content containers
   Warm Wheat       #E4C98F   buttons, borders, highlights
   Soft Sage        #9DAA79   secondary accents
   Dark text        #2D3B2D   headings and strong text
   Danger red       #8B2E2E   disease / warning only
   ============================================================ */

/* ── Hide Streamlit toolbar Deploy button and its badge ── */
[data-testid="stToolbarActions"] button[kind="header"],
[data-testid="stToolbarActions"] [data-testid="stActionButtonIcon"],
button[data-testid="baseButton-header"],
[data-testid="stDeployButton"],
.stDeployButton,
[data-testid="stToolbarActions"] .st-emotion-cache-czk5ss,
[data-testid="stToolbarActions"] .eyeqlp52,
[data-testid="stToolbarActions"] .e1vs0wn31 { display: none !important; }
[data-testid="stToolbarActions"] [aria-label="Deploy"],
[data-testid="stToolbarActions"] button[title="Deploy"] { display: none !important; }

@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700&display=swap');

html, body,
[data-testid="stAppViewContainer"],
[data-testid="stAppViewBlockContainer"] {
    background-color: #D9E2ED !important;
    font-family: 'Outfit', sans-serif !important;
    color: #2D3B2D !important;
}
[data-testid="stHeader"] {
    background: transparent !important;
}
section[data-testid="stSidebar"] {
    background: #6D7E69 !important;
    border-right: 1px solid rgba(45, 59, 45, 0.2) !important;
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
    background: linear-gradient(135deg, #2D3B2D, #6D7E69);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
}
.app-sub {
    font-size: 0.8rem;
    color: #9B7730;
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
    color: #2D3B2D;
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
    background: linear-gradient(90deg, #E4C98F, transparent);
    transition: width 0.3s ease;
}
.sec-label:hover::before { width: 40px; }

/* CARDS */
.gcard {
    background: rgba(244, 235, 202, 0.88);
    backdrop-filter: blur(12px);
    -webkit-backdrop-filter: blur(12px);
    border: 1px solid rgba(228, 201, 143, 0.35);
    border-radius: 20px;
    padding: 1.5rem;
    margin-bottom: 1rem;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
    box-shadow: 0 4px 16px -2px rgba(45, 59, 45, 0.08), 0 2px 6px -1px rgba(45, 59, 45, 0.04);
    animation: fadeInUp 0.6s ease-out forwards;
}
.gcard:hover {
    transform: translateY(-4px) scale(1.01);
    box-shadow: 0 20px 30px -8px rgba(45, 59, 45, 0.14), 0 8px 12px -4px rgba(45, 59, 45, 0.08);
    border-color: rgba(228, 201, 143, 0.6);
}
.gcard-green  { border-left: 4px solid #6D7E69; }
.gcard-red    { border-left: 4px solid #8B2E2E; }
.gcard-amber  { border-left: 4px solid #E4C98F; }
.gcard-violet { border-left: 4px solid #2D3B2D; }
.gcard-cyan   { border-left: 4px solid #9DAA79; }
.gcard-blue   { border-left: 4px solid #6D7E69; }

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
    background: rgba(109, 126, 105, 0.15);
    color: #2D3B2D;
    border: 1px solid rgba(109, 126, 105, 0.4);
}
.tag-disease {
    background: rgba(139, 46, 46, 0.1);
    color: #8B2E2E;
    border: 1px solid rgba(139, 46, 46, 0.3);
}
.result-name {
    font-size: 1.6rem;
    font-weight: 700;
    margin: 0.5rem 0 0.2rem;
}
.result-meta  { font-size: 0.85rem; color: #2D3B2D; }
.result-score { font-size: 0.85rem; color: #2D3B2D; margin-top: 0.5rem; }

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
    background: rgba(244, 235, 202, 0.72);
    border: 1px solid rgba(228, 201, 143, 0.35);
    border-radius: 16px;
    padding: 1.2rem;
    transition: all 0.3s ease;
}
.stat-box:hover {
    transform: translateY(-2px);
    background: rgba(244, 235, 202, 0.96);
    border-color: rgba(228, 201, 143, 0.6);
}
.stat-label {
    font-size: 0.7rem;
    color: #2D3B2D;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin: 0 0 0.5rem;
    font-weight: 600;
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
    background: rgba(244, 235, 202, 0.72);
    border: 1px solid rgba(228, 201, 143, 0.35);
    border-radius: 16px;
    padding: 1rem;
    text-align: center;
    transition: all 0.2s ease;
}
.weather-box:hover {
    background: rgba(244, 235, 202, 0.96);
}
.weather-label {
    font-size: 0.65rem;
    color: #2D3B2D;
    text-transform: uppercase;
    letter-spacing: 1.5px;
    margin: 0 0 0.5rem;
    font-weight: 600;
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
    border-bottom: 1px solid rgba(228, 201, 143, 0.3);
    font-size: 0.9rem;
    transition: background 0.2s ease;
}
.info-row:hover {
    background: rgba(228, 201, 143, 0.15);
    border-radius: 8px;
    padding-left: 8px;
    padding-right: 8px;
    margin-left: -8px;
    margin-right: -8px;
}
.info-row:last-child { border-bottom: none; padding-bottom: 0; }
.info-key { color: #2D3B2D; font-weight: 600; }
.info-val { font-weight: 700; color: #2D3B2D; }

/* SCHEDULE PILL */
.sched-pill {
    display: inline-block;
    padding: 4px 14px;
    border-radius: 20px;
    font-size: 0.75rem;
    font-weight: 600;
    margin-top: 0.8rem;
}
.pill-safe   { background: rgba(109, 126, 105, 0.15); color: #2D3B2D; border: 1px solid rgba(109, 126, 105, 0.4); }
.pill-warn   { background: rgba(228, 201, 143, 0.25); color: #5C4A1A; border: 1px solid rgba(228, 201, 143, 0.5); }
.pill-danger { background: rgba(139, 46, 46, 0.1);   color: #8B2E2E; border: 1px solid rgba(139, 46, 46, 0.3); }

/* COLORS */
.col-green  { color: #6D7E69; }
.col-red    { color: #8B2E2E; }
.col-blue   { color: #2D3B2D; }
.col-amber  { color: #9B7730; }
.col-violet { color: #2D3B2D; }
.col-cyan   { color: #6D7E69; }
.col-muted  { color: #2D3B2D; }

/* UPLOAD PLACEHOLDER */
.upload-zone {
    background: rgba(244, 235, 202, 0.6);
    border: 2px dashed rgba(228, 201, 143, 0.5);
    border-radius: 24px;
    padding: 4rem 2rem;
    text-align: center;
    transition: all 0.3s ease;
}
.upload-zone:hover {
    border-color: #E4C98F;
    background: rgba(244, 235, 202, 0.85);
    box-shadow: 0 0 30px rgba(228, 201, 143, 0.2);
}
.upload-title { font-size: 1.1rem; font-weight: 600; color: #2D3B2D; margin: 0 0 0.5rem; }
.upload-sub   { font-size: 0.8rem; color: #6D7E69; letter-spacing: 1px; font-weight: 600; }

/* HOW IT WORKS */
.steps-list { display: flex; flex-direction: column; gap: 12px; margin-top: 1rem; }
.step-card {
    background: rgba(244, 235, 202, 0.65);
    border: 1px solid rgba(228, 201, 143, 0.3);
    border-radius: 16px;
    padding: 1rem 1.2rem;
    display: flex;
    align-items: center;
    gap: 1.2rem;
    transition: all 0.3s ease;
}
.step-card:hover {
    transform: translateX(8px);
    background: rgba(244, 235, 202, 0.92);
    border-color: rgba(228, 201, 143, 0.6);
}
.step-num {
    width: 42px;
    height: 42px;
    min-width: 42px;
    background: rgba(228, 201, 143, 0.35);
    border-radius: 12px;
    display: flex;
    align-items: center;
    justify-content: center;
    font-size: 0.95rem;
    font-weight: 700;
    color: #2D3B2D;
    transition: all 0.3s ease;
}
.step-card:hover .step-num {
    background: #E4C98F;
    color: #2D3B2D;
    box-shadow: 0 4px 12px rgba(228, 201, 143, 0.4);
}
.step-name { font-size: 0.95rem; font-weight: 600; color: #2D3B2D; margin: 0; }
.step-desc { font-size: 0.8rem; color: #2D3B2D; margin: 0.2rem 0 0; font-weight: 500; }

/* STATUS DOT */
.status-dot {
    width: 8px;
    height: 8px;
    background: #9DAA79;
    border-radius: 50%;
    display: inline-block;
    margin-right: 8px;
    box-shadow: 0 0 10px rgba(157, 170, 121, 0.6);
    animation: pulse 2s infinite;
}

@keyframes pulse {
    0%   { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(157, 170, 121, 0.7); }
    70%  { transform: scale(1);    box-shadow: 0 0 0 6px rgba(157, 170, 121, 0); }
    100% { transform: scale(0.95); box-shadow: 0 0 0 0 rgba(157, 170, 121, 0); }
}

/* STREAMLIT OVERRIDES */
[data-testid="stFileUploader"] > div:first-child {
    background: rgba(244, 235, 202, 0.55) !important;
    border: 2px dashed rgba(228, 201, 143, 0.5) !important;
    border-radius: 20px !important;
}
[data-testid="stFileUploader"] > div:first-child:hover {
    background: rgba(244, 235, 202, 0.85) !important;
    border-color: #E4C98F !important;
    box-shadow: 0 0 25px rgba(228, 201, 143, 0.25) !important;
}
[data-testid="stFileUploader"] label {
    color: #2D3B2D !important;
    font-weight: 600 !important;
    font-size: 0.9rem !important;
}
[data-testid="stFileUploader"] button,
[data-testid="stFileUploaderDropzone"] button {
    background: rgba(228, 201, 143, 0.18) !important;
    color: #2D3B2D !important;
    border: 1px solid rgba(228, 201, 143, 0.55) !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    font-size: 0.85rem !important;
    padding: 0.5rem 1.5rem !important;
    transition: all 0.3s ease !important;
}
[data-testid="stFileUploader"] button:hover,
[data-testid="stFileUploaderDropzone"] button:hover {
    background: #E4C98F !important;
    color: #2D3B2D !important;
    box-shadow: 0 4px 14px rgba(228, 201, 143, 0.4) !important;
    transform: translateY(-2px) !important;
}
div[data-testid="stNumberInput"] input {
    background: rgba(244, 235, 202, 0.85) !important;
    border: 1px solid rgba(228, 201, 143, 0.45) !important;
    color: #2D3B2D !important;
    border-radius: 12px !important;
    font-family: 'Outfit', sans-serif !important;
    transition: all 0.3s ease !important;
}
div[data-testid="stNumberInput"] input:focus {
    border-color: #E4C98F !important;
    box-shadow: 0 0 0 2px rgba(228, 201, 143, 0.25) !important;
}
div[data-testid="stSelectbox"] > div > div {
    background: rgba(244, 235, 202, 0.85) !important;
    border: 1px solid rgba(228, 201, 143, 0.4) !important;
    color: #2D3B2D !important;
    border-radius: 12px !important;
    transition: all 0.3s ease !important;
}
div[data-testid="stSelectbox"] > div > div:hover {
    border-color: #E4C98F !important;
    background: rgba(244, 235, 202, 0.98) !important;
}
.stButton > button {
    background: linear-gradient(135deg, #6D7E69, #9DAA79) !important;
    color: #FFFFFF !important;
    border: 1px solid rgba(109, 126, 105, 0.4) !important;
    border-radius: 12px !important;
    padding: 0.7rem 2rem !important;
    font-weight: 600 !important;
    font-size: 0.95rem !important;
    width: 100% !important;
    transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
}
.stButton > button:hover {
    background: linear-gradient(135deg, #2D3B2D, #6D7E69) !important;
    color: #FFFFFF !important;
    border-color: transparent !important;
    transform: translateY(-2px) !important;
    box-shadow: 0 10px 20px -5px rgba(45, 59, 45, 0.35) !important;
}
[data-testid="stImage"] img {
    border-radius: 20px !important;
    border: 1px solid rgba(228, 201, 143, 0.3) !important;
    display: block !important;
    margin: 0 auto !important;
    max-height: 400px !important;
    object-fit: contain !important;
    box-shadow: 0 10px 25px -5px rgba(45, 59, 45, 0.15) !important;
}
div[data-testid="stMarkdownContainer"] p { color: #2D3B2D; }
label,
.stNumberInput label,
.stSelectbox label {
    color: #2D3B2D !important;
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
# ── On first load each session: read ALL reminders from CSV once.
# ── Show a native st.toast() that auto-dismisses after ~5 s.
# ── Full reminder list is shown in the sidebar Notifications section.
# ══════════════════════════════════════════════════════════════════════════════

if "spray_notification_checked" not in st.session_state:
    st.session_state["spray_notification_checked"] = False
if "spray_toast_shown" not in st.session_state:
    st.session_state["spray_toast_shown"] = False

# One-time load per browser session
if not st.session_state["spray_notification_checked"]:
    st.session_state["spray_notification_checked"] = True
    st.session_state["_all_reminders"] = get_all_reminders()
    st.session_state["_pending_reminder"] = get_pending_reminder()

_all_reminders = st.session_state.get("_all_reminders", get_all_reminders())
_reminder      = st.session_state.get("_pending_reminder")

# Toast — fires once per session only for today/upcoming reminders
_visible_for_toast = (
    _all_reminders["today_count"] + _all_reminders["upcoming_count"] > 0
)
if _visible_for_toast and not st.session_state["spray_toast_shown"]:
    st.session_state["spray_toast_shown"] = True
    if _all_reminders["today_count"] > 0:
        _toast_msg = "🔔  Spray Reminder — Due Today!"
    else:
        _toast_msg = "🔔  Upcoming Spray Reminder"
    st.toast(_toast_msg, icon=None)

# ══════════════════════════════════════════════════════════════════════════════
# END NOTIFICATION BLOCK
# ══════════════════════════════════════════════════════════════════════════════

# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    # ── Branding ─────────────────────────────────────────────────────────────
    st.markdown(
        """
    <div style='padding:1.4rem 0.5rem 0.8rem; text-align:center;'>
        <div style='font-size:1.1rem; font-weight:700; color:#FFFFFF; letter-spacing:-0.3px;'>Plant Disease Detector</div>
        <div style='font-size:0.62rem; color:#E4C98F; letter-spacing:2.5px; text-transform:uppercase; margin-top:0.3rem;'>Plant Health System</div>
    </div>
    <div style='background:rgba(228,201,143,0.25); border-radius:10px; padding:0.75rem 1rem; margin:0.5rem 0 1rem; border:1px solid rgba(228,201,143,0.45);'>
        <div style='font-size:0.7rem; font-weight:600; color:#FFFFFF; margin-bottom:0.3rem;'>System Status</div>
        <div style='font-size:0.7rem; color:#E4C98F; display:flex; align-items:center; gap:6px;'>
            <span class='status-dot'></span>
            AI Model Ready
        </div>
    </div>
    <hr style='border:none; border-top:1px solid rgba(228,201,143,0.4); margin:0 0 1rem;'>
    """,
        unsafe_allow_html=True,
    )

    language = st.selectbox("Language", ["English", "Hindi", "Marathi"])

    # ── How to Use ────────────────────────────────────────────────────────────
    st.markdown(
        """
    <hr style='border:none; border-top:1px solid rgba(228,201,143,0.4); margin:1rem 0;'>
    <div style='font-size:0.62rem; color:#FFFFFF; letter-spacing:2.5px; text-transform:uppercase; margin-bottom:0.8rem;'>How to Use</div>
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
            <span style='font-size:0.68rem; font-weight:700; color:#E4C98F; min-width:22px;'>{num}</span>
            <span style='font-size:0.82rem; color:#E4C98F;'>
                <strong style='color:#FFFFFF; display:block; font-size:0.85rem;'>{title}</strong>
                {desc}
            </span>
        </div>
        """,
            unsafe_allow_html=True,
        )

    st.markdown(
        """
    <hr style='border:none; border-top:1px solid rgba(228,201,143,0.4); margin:1rem 0;'>
    <div style='background:rgba(228,201,143,0.25); border-radius:10px; padding:0.9rem 1rem; border:1px solid rgba(228,201,143,0.45);'>
        <div style='font-size:0.68rem; color:#FFFFFF; font-weight:600; margin-bottom:0.4rem; text-transform:uppercase; letter-spacing:1px;'>Pro Tip</div>
        <div style='font-size:0.72rem; color:#E4C98F; line-height:1.65;'>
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
    name_col = "#6D7E69" if is_healthy else "#8B2E2E"
    card_acc = "gcard-green" if is_healthy else "gcard-red"

    st.markdown(
        f"""
    <div class='gcard {card_acc}'>
        <span class='result-tag {tag_cls}'>{tag_txt}</span>
        <div class='result-name' style='color:{name_col};'>{disease_name}</div>
        <div class='result-meta'>Plant &nbsp;&middot;&nbsp; {plant}</div>
        <div class='result-score'>Detection_score &nbsp;<strong style='color:#2D3B2D;'>{Detection_score * 100:.1f}%</strong></div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    # ══════════════════════════════════════════════════════════════════════════
    # PREDICTION CONFIDENCE & UNCERTAINTY ANALYSIS (REDESIGNED)
    # ══════════════════════════════════════════════════════════════════════════
    st.markdown(
        """
<div style='background: linear-gradient(135deg, #263D2B 0%, #3A5A3E 100%); 
            padding: 1.2rem 1.5rem; border-radius: 12px; margin-bottom: 1.5rem;
            box-shadow: 0 4px 6px rgba(0,0,0,0.1);'>
    <div style='font-size: 1.1rem; font-weight: 700; color: #F4EBCA; 
                letter-spacing: 0.5px; margin-bottom: 0.3rem;'>
        📊 Prediction Confidence & Uncertainty Analysis
    </div>
    <div style='font-size: 0.75rem; color: #E4C98F; line-height: 1.4;'>
        Quantitative assessment of model predictions using softmax probabilities and Shannon entropy
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # Run analysis only if we have valid probabilities
    _analysis = analyse_prediction(_probs) if _probs is not None else analyse_prediction(None)

    _conf    = _analysis["confidence"]
    _entropy = _analysis["entropy"]
    _top_k   = _analysis["top_k"]
    _rel     = _analysis["reliability"]

    # ── A. Top-3 Disease Probability Distribution ──────────────────────────────
    st.markdown(
        """
<div style='font-size: 0.85rem; font-weight: 600; color: #263D2B; 
            margin-bottom: 0.8rem; padding-bottom: 0.4rem; 
            border-bottom: 2px solid #E4C98F;'>
    A. Top-3 Disease Probability Distribution
</div>
""",
        unsafe_allow_html=True,
    )

    if _analysis["valid"] and _top_k:
        # Calculate top-3 total and remaining probability
        _top3_total = sum(d["percentage"] for d in _top_k)
        _remaining = 100.0 - _top3_total
        
        # Start card container
        st.markdown(
            """
<div style='background: #F4EBCA; padding: 1.2rem 1.4rem; border-radius: 10px; 
            border-left: 4px solid #E4C98F; margin-bottom: 0.8rem;'>
""",
            unsafe_allow_html=True,
        )
        
        # Create horizontal progress bars for each disease
        for _i, _d in enumerate(_top_k):
            _disease_name = _d["label"]
            _percentage = _d["percentage"]
            
            # Add spacing between bars (except before first)
            _margin_top = "1.2rem" if _i > 0 else "0"
            
            st.markdown(
                f"""
<div style='margin-top: {_margin_top};'>
    <div style='display: flex; justify-content: space-between; align-items: center; 
                margin-bottom: 0.4rem;'>
        <span style='font-size: 0.85rem; font-weight: 600; color: #263D2B;'>
            {_disease_name}
        </span>
        <span style='font-size: 0.85rem; font-weight: 700; color: #263D2B;'>
            {_percentage:.2f}%
        </span>
    </div>
    <div style='background: #E4C98F; height: 24px; border-radius: 12px; 
                overflow: hidden; position: relative;'>
        <div style='background: #6D7E69; height: 100%; width: {_percentage:.2f}%; 
                    border-radius: 12px; transition: width 0.3s ease;'>
        </div>
    </div>
</div>
""",
                unsafe_allow_html=True,
            )
        
        # Add probability distribution summary
        st.markdown(
            f"""
<div style='margin-top: 1rem; padding-top: 0.8rem; 
            border-top: 1px solid rgba(228, 201, 143, 0.5);'>
    <div style='font-size: 0.75rem; color: #6D7E69; line-height: 1.5; text-align: center;'>
        Top-3 probabilities total <strong style='color: #263D2B;'>{_top3_total:.2f}%</strong>; 
        remaining classes account for <strong style='color: #263D2B;'>{_remaining:.2f}%</strong>.
    </div>
</div>
</div>
""",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            """
<div style='background: #F4EBCA; padding: 1rem; border-radius: 10px; 
            border-left: 4px solid #8B2E2E; margin-bottom: 0.8rem;'>
    <div style='font-size: 0.82rem; color: #8B2E2E;'>
        ⚠️ Probability distribution unavailable
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

    # ── B. Prediction Confidence Assessment ───────────────────────────────────
    st.markdown(
        """
<div style='font-size: 0.85rem; font-weight: 600; color: #263D2B; 
            margin: 1.2rem 0 0.8rem 0; padding-bottom: 0.4rem; 
            border-bottom: 2px solid #E4C98F;'>
    B. Prediction Confidence Assessment
</div>
""",
        unsafe_allow_html=True,
    )

    _conf_color = (
        "#6D7E69" if _conf["level"] == "High"
        else "#9B7730" if _conf["level"] == "Moderate"
        else "#8B2E2E"
    )
    _conf_bg = (
        "#F4EBCA" if _conf["level"] == "High"
        else "#FFF8E7" if _conf["level"] == "Moderate"
        else "#FFE8E8"
    )
    _conf_border = (
        "#9DAA79" if _conf["level"] == "High"
        else "#E4C98F" if _conf["level"] == "Moderate"
        else "#D89A9A"
    )

    st.markdown(
        f"""
<div style='background: {_conf_bg}; padding: 1.1rem; border-radius: 10px; 
            border-left: 4px solid {_conf_border}; margin-bottom: 0.8rem;'>
    <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 0.8rem; margin-bottom: 0.9rem;'>
        <div style='background: rgba(255, 255, 255, 0.5); padding: 0.75rem; border-radius: 8px;'>
            <div style='font-size: 0.72rem; color: #6D7E69; font-weight: 600; 
                        text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 0.3rem;'>
                Predicted Disease
            </div>
            <div style='font-size: 0.88rem; font-weight: 700; color: {_conf_color};'>
                {disease_name}
            </div>
        </div>
        <div style='background: rgba(255, 255, 255, 0.5); padding: 0.75rem; border-radius: 8px;'>
            <div style='font-size: 0.72rem; color: #6D7E69; font-weight: 600; 
                        text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 0.3rem;'>
                Confidence Level
            </div>
            <div style='font-size: 0.88rem; font-weight: 700; color: {_conf_color};'>
                {_conf["level"]} ({_conf["percentage"]:.1f}%)
            </div>
        </div>
    </div>
    <div style='font-size: 0.8rem; color: #263D2B; line-height: 1.6; 
                padding: 0.7rem 0.85rem; background: rgba(228, 201, 143, 0.2); 
                border-radius: 8px; border-left: 3px solid #E4C98F;'>
        <strong>Interpretation:</strong> {_conf["message"]}
    </div>
    <div style='font-size: 0.7rem; color: #6D7E69; margin-top: 0.6rem; font-style: italic;'>
        Confidence threshold: High ≥80% · Moderate 60-80% · Low &lt;60%
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # ── C. Entropy-Based Prediction Uncertainty ───────────────────────────────
    st.markdown(
        """
<div style='font-size: 0.85rem; font-weight: 600; color: #263D2B; 
            margin: 1.2rem 0 0.8rem 0; padding-bottom: 0.4rem; 
            border-bottom: 2px solid #E4C98F;'>
    C. Entropy-Based Prediction Uncertainty
</div>
""",
        unsafe_allow_html=True,
    )

    _ent_color = (
        "#6D7E69" if _entropy.get("uncertainty_level") == "Low"
        else "#9B7730" if _entropy.get("uncertainty_level") == "Moderate"
        else "#8B2E2E"
    )
    _ent_bg = (
        "#F4EBCA" if _entropy.get("uncertainty_level") == "Low"
        else "#FFF8E7" if _entropy.get("uncertainty_level") == "Moderate"
        else "#FFE8E8"
    )
    _ent_border = (
        "#9DAA79" if _entropy.get("uncertainty_level") == "Low"
        else "#E4C98F" if _entropy.get("uncertainty_level") == "Moderate"
        else "#D89A9A"
    )

    if _analysis["valid"] and _entropy.get("entropy") is not None:
        # Create 4 metric cards in a 2x2 grid
        st.markdown(
            f"""
<div style='background: {_ent_bg}; padding: 1.1rem; border-radius: 10px; 
            border-left: 4px solid {_ent_border}; margin-bottom: 0.8rem;'>
    <div style='display: grid; grid-template-columns: 1fr 1fr; gap: 0.7rem; margin-bottom: 0.9rem;'>
        <div style='background: rgba(255, 255, 255, 0.6); padding: 0.7rem; border-radius: 8px; 
                    border: 1px solid rgba(228, 201, 143, 0.3);'>
            <div style='font-size: 0.7rem; color: #6D7E69; font-weight: 600; 
                        text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 0.25rem;'>
                Shannon Entropy
            </div>
            <div style='font-size: 1.05rem; font-weight: 700; color: {_ent_color};'>
                {_entropy["entropy"]:.4f} <span style='font-size: 0.75rem; font-weight: 500;'>nats</span>
            </div>
            <div style='font-size: 0.68rem; color: #6D7E69; margin-top: 0.2rem;'>
                H(P) = −Σ P(i) × log(P(i))
            </div>
        </div>
        <div style='background: rgba(255, 255, 255, 0.6); padding: 0.7rem; border-radius: 8px; 
                    border: 1px solid rgba(228, 201, 143, 0.3);'>
            <div style='font-size: 0.7rem; color: #6D7E69; font-weight: 600; 
                        text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 0.25rem;'>
                Normalised Entropy
            </div>
            <div style='font-size: 1.05rem; font-weight: 700; color: {_ent_color};'>
                {_entropy["normalised_entropy"]:.4f}
            </div>
            <div style='font-size: 0.68rem; color: #6D7E69; margin-top: 0.2rem;'>
                H&#8345; = H(P) / log(N)
            </div>
        </div>
        <div style='background: rgba(255, 255, 255, 0.6); padding: 0.7rem; border-radius: 8px; 
                    border: 1px solid rgba(228, 201, 143, 0.3);'>
            <div style='font-size: 0.7rem; color: #6D7E69; font-weight: 600; 
                        text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 0.25rem;'>
                Uncertainty %
            </div>
            <div style='font-size: 1.05rem; font-weight: 700; color: {_ent_color};'>
                {_entropy["uncertainty_pct"]:.2f}%
            </div>
            <div style='font-size: 0.68rem; color: #6D7E69; margin-top: 0.2rem;'>
                Scale: 0% (certain) to 100% (uncertain)
            </div>
        </div>
        <div style='background: rgba(255, 255, 255, 0.6); padding: 0.7rem; border-radius: 8px; 
                    border: 1px solid rgba(228, 201, 143, 0.3);'>
            <div style='font-size: 0.7rem; color: #6D7E69; font-weight: 600; 
                        text-transform: uppercase; letter-spacing: 0.5px; margin-bottom: 0.25rem;'>
                Uncertainty Level
            </div>
            <div style='font-size: 1.05rem; font-weight: 700; color: {_ent_color};'>
                {_entropy["uncertainty_level"]}
            </div>
            <div style='font-size: 0.68rem; color: #6D7E69; margin-top: 0.2rem;'>
                N = {_entropy["n_classes"]} disease classes
            </div>
        </div>
    </div>
    <div style='font-size: 0.72rem; color: #263D2B; line-height: 1.5; 
                padding: 0.65rem 0.8rem; background: rgba(157, 170, 121, 0.15); 
                border-radius: 8px; border-left: 3px solid #9DAA79;'>
        <strong>📐 Mathematical Framework:</strong> Shannon entropy quantifies prediction uncertainty. 
        Low entropy (≤30%) indicates confident, peaked distribution; high entropy (&gt;60%) suggests 
        diffuse, uncertain distribution across multiple classes.
    </div>
    <div style='font-size: 0.68rem; color: #6D7E69; margin-top: 0.55rem; font-style: italic;'>
        Uncertainty threshold: Low ≤30% · Moderate 30-60% · High &gt;60%
    </div>
</div>
""",
            unsafe_allow_html=True,
        )
    else:
        st.markdown(
            f"""
<div style='background: #FFE8E8; padding: 1rem; border-radius: 10px; 
            border-left: 4px solid #8B2E2E; margin-bottom: 0.8rem;'>
    <div style='font-size: 0.82rem; color: #8B2E2E; font-weight: 600;'>
        ⚠️ Entropy-based uncertainty analysis unavailable
    </div>
    <div style='font-size: 0.75rem; color: #6D7E69; margin-top: 0.4rem;'>
        Probability distribution could not be extracted from this prediction.
    </div>
</div>
""",
            unsafe_allow_html=True,
        )

    # ── D. Prediction Interpretation ──────────────────────────────────────────
    st.markdown(
        """
<div style='font-size: 0.85rem; font-weight: 600; color: #263D2B; 
            margin: 1.2rem 0 0.8rem 0; padding-bottom: 0.4rem; 
            border-bottom: 2px solid #E4C98F;'>
    D. Prediction Interpretation
</div>
""",
        unsafe_allow_html=True,
    )

    _sum_icon = (
        "✅" if _rel["color_hint"] == "green"
        else "⚠️" if _rel["color_hint"] == "amber"
        else "❌"
    )
    _sum_color = (
        "#6D7E69" if _rel["color_hint"] == "green"
        else "#9B7730" if _rel["color_hint"] == "amber"
        else "#8B2E2E"
    )
    _sum_bg = (
        "#F4EBCA" if _rel["color_hint"] == "green"
        else "#FFF8E7" if _rel["color_hint"] == "amber"
        else "#FFE8E8"
    )
    _sum_border = (
        "#9DAA79" if _rel["color_hint"] == "green"
        else "#E4C98F" if _rel["color_hint"] == "amber"
        else "#D89A9A"
    )

    st.markdown(
        f"""
<div style='background: {_sum_bg}; padding: 1.2rem; border-radius: 10px; 
            border-left: 4px solid {_sum_border}; margin-bottom: 1rem;'>
    <div style='display: flex; align-items: center; gap: 0.6rem; margin-bottom: 0.8rem;'>
        <span style='font-size: 1.5rem;'>{_sum_icon}</span>
        <div style='font-size: 1rem; font-weight: 700; color: {_sum_color};'>
            {_rel["summary_text"]}
        </div>
    </div>
    <div style='font-size: 0.82rem; color: #263D2B; line-height: 1.65; 
                padding: 0.75rem 0.9rem; background: rgba(228, 201, 143, 0.25); 
                border-radius: 8px; margin-bottom: 0.8rem;'>
        <strong>Clinical Guidance:</strong> {_conf["guidance"]}
    </div>
    <div style='font-size: 0.72rem; color: #263D2B; line-height: 1.5; 
                padding: 0.65rem 0.8rem; background: rgba(139, 46, 46, 0.08); 
                border-radius: 8px; border-left: 3px solid #8B2E2E;'>
        <strong>⚠️ Academic Disclaimer:</strong> These confidence and uncertainty metrics reflect 
        the model's internal softmax probability distribution and are <strong>not scientifically 
        calibrated probabilities</strong> or diagnostic certainties. They provide relative confidence 
        indicators for decision support only. Always cross-verify predictions with expert agronomic 
        assessment, field observations, and laboratory diagnostics before treatment decisions.
    </div>
</div>
""",
        unsafe_allow_html=True,
    )

    # ── Low-confidence user warning ───────────────────────────────────────────
    if _conf["is_low_confidence"]:
        st.warning(
            "⚠️  **Low Model Confidence Detected** — The model could not confidently identify "
            "the disease. Please upload a clearer, well-lit photograph of the affected leaf area, "
            "ensuring the disease symptoms are clearly visible and in focus."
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
    <div class='gcard gcard-green'>
        <div style='font-size:0.86rem; color:#2D3B2D; line-height:1.75;'>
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
        <div style='font-size:0.88rem; color:#2D3B2D; line-height:1.6;'>
            <span style='font-weight:700; color:#2D3B2D;'>Spray Advice: </span>{advice}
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