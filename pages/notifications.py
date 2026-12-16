import streamlit as st
import pandas as pd
from datetime import datetime
from utils.notification_manager import get_all_reminders
from utils.translator import translate_text

st.set_page_config(
    page_title="Notifications - Crop Disease Detector", page_icon="🔔", layout="wide"
)

st.markdown(
    """
<style>
    /* ============================================================
       NOTIFICATIONS PAGE — Wheat & Sage Green Theme
       Light Blue Grey  #D9E2ED   background
       Muted Sage Green #6D7E69   sidebar, primary
       Pale Cream       #F4EBCA   cards
       Warm Wheat       #E4C98F   highlights
       Soft Sage        #9DAA79   accents
       Dark text        #2D3B2D   headings
       ============================================================ */

    /* ── Hide Streamlit toolbar Deploy button and badge ── */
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
        background: #D9E2ED !important;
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

    .main-header {
        font-size: 2.2rem !important;
        font-weight: 700 !important;
        text-align: center;
        padding: 1rem 0;
        margin-bottom: 2rem;
        background: linear-gradient(135deg, #2D3B2D, #6D7E69);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }

    .notification-card {
        background: rgba(244, 235, 202, 0.88);
        backdrop-filter: blur(10px);
        border-radius: 18px;
        padding: 1.5rem;
        margin-bottom: 1.5rem;
        transition: all 0.3s ease;
        box-shadow: 0 6px 15px rgba(45, 59, 45, 0.08);
        border: 1px solid rgba(228, 201, 143, 0.35);
    }

    .notification-card:hover {
        transform: translateY(-4px);
        background: rgba(244, 235, 202, 0.98);
        box-shadow: 0 12px 20px rgba(45, 59, 45, 0.14);
    }

    .notification-card-today {
        border-left: 5px solid #6D7E69;
    }

    .notification-card-upcoming {
        border-left: 5px solid #E4C98F;
    }

    .empty-state {
        text-align: center;
        padding: 4rem 2rem;
        background: rgba(244, 235, 202, 0.6);
        border: 2px dashed rgba(228, 201, 143, 0.5);
        border-radius: 24px;
        margin: 2rem auto;
        max-width: 600px;
    }

    .nav-button {
        background: rgba(228, 201, 143, 0.25) !important;
        color: #FFFFFF !important;
        border: 1px solid rgba(228, 201, 143, 0.35) !important;
        border-radius: 12px !important;
        padding: 0.6rem 1.2rem !important;
        font-weight: 600 !important;
        font-size: 0.9rem !important;
        width: 100% !important;
        margin-bottom: 0.5rem !important;
        transition: all 0.3s ease !important;
        text-align: left !important;
    }

    .nav-button:hover {
        background: rgba(228, 201, 143, 0.45) !important;
        border-color: #E4C98F !important;
        transform: translateX(4px) !important;
    }

    .block-container {
        padding-top: 2rem;
        padding-bottom: 4rem;
        max-width: 1000px;
    }

    .stButton > button {
        background: linear-gradient(135deg, #6D7E69, #9DAA79) !important;
        color: #FFFFFF !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.7rem 2rem !important;
        font-weight: 600 !important;
        font-size: 0.95rem !important;
        width: 100% !important;
        transition: all 0.3s ease !important;
        box-shadow: 0 4px 12px rgba(45, 59, 45, 0.2);
    }

    .stButton > button:hover {
        background: linear-gradient(135deg, #2D3B2D, #6D7E69) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 20px rgba(45, 59, 45, 0.3) !important;
    }

    label, .stSelectbox label {
        color: #2D3B2D !important;
        font-size: 0.75rem !important;
        font-weight: 600 !important;
        text-transform: uppercase !important;
        letter-spacing: 1.2px !important;
    }

    div[data-testid="stSelectbox"] > div > div {
        background: rgba(244, 235, 202, 0.88) !important;
        border: 1px solid rgba(228, 201, 143, 0.4) !important;
        color: #2D3B2D !important;
        border-radius: 12px !important;
        transition: all 0.3s ease !important;
    }

    div[data-testid="stSelectbox"] > div > div:hover {
        border-color: #E4C98F !important;
        background: rgba(244, 235, 202, 1.0) !important;
    }

</style>
""",
    unsafe_allow_html=True,
)

# ── SIDEBAR ────────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown(
        """
    <div style='text-align: center; padding: 1.5rem 1rem;'>
        <div style='font-size:1.4rem; font-weight:700; color:#FFFFFF;'>
            Crop Disease Detector
        </div>
        <div style='color: #E4C98F; font-size:0.8rem; letter-spacing:2px;
                    text-transform:uppercase; margin-top:0.3rem;'>
            Notifications Panel
        </div>
    </div>
    """,
        unsafe_allow_html=True,
    )

    language = st.selectbox("Language", ["English", "Hindi", "Marathi"])

# ── MAIN CONTENT ───────────────────────────────────────────────────────────────
st.markdown(
    f"<h1 class='main-header'>🔔 Spray Reminders</h1>",
    unsafe_allow_html=True,
)

# Load all reminders using the existing notification manager
reminders = get_all_reminders()

# Calculate total visible reminders (today + upcoming only, no overdue)
total_visible = reminders["today_count"] + reminders["upcoming_count"]

if total_visible == 0:
    # Empty state
    st.markdown(
        """
        <div class='empty-state'>
            <div style='font-size: 4rem; margin-bottom: 1rem;'>✅</div>
            <h2 style='color: #2D3B2D; margin-bottom: 0.5rem;'>All Clear!</h2>
            <p style='color: #6D7E69; font-size: 1rem; margin-bottom: 1.5rem;'>
                You have no upcoming spray reminders at the moment.
            </p>
            <p style='color: #2D3B2D; font-size: 0.85rem; line-height: 1.6;'>
                When you create a spray schedule from the main dashboard,
                your reminders will appear here.
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )
else:
    # Show summary stats
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.markdown(
            f"""
            <div style='background: rgba(244, 235, 202, 0.88); border-radius: 16px;
                        padding: 1.5rem; text-align: center; border: 1px solid rgba(228, 201, 143, 0.35);'>
                <div style='font-size: 0.75rem; color: #2D3B2D; font-weight: 600;
                            text-transform: uppercase; letter-spacing: 1px; margin-bottom: 0.5rem;'>
                    Total Active
                </div>
                <div style='font-size: 2.5rem; font-weight: 700; color: #2D3B2D;'>
                    {total_visible}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    with col2:
        st.markdown(
            f"""
            <div style='background: rgba(244, 235, 202, 0.88); border-radius: 16px;
                        padding: 1.5rem; text-align: center; border: 1px solid rgba(228, 201, 143, 0.35);
                        border-left: 4px solid #6D7E69;'>
                <div style='font-size: 0.75rem; color: #2D3B2D; font-weight: 600;
                            text-transform: uppercase; letter-spacing: 1px; margin-bottom: 0.5rem;'>
                    Due Today
                </div>
                <div style='font-size: 2.5rem; font-weight: 700; color: #6D7E69;'>
                    {reminders["today_count"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )
    
    with col3:
        st.markdown(
            f"""
            <div style='background: rgba(244, 235, 202, 0.88); border-radius: 16px;
                        padding: 1.5rem; text-align: center; border: 1px solid rgba(228, 201, 143, 0.35);
                        border-left: 4px solid #E4C98F;'>
                <div style='font-size: 0.75rem; color: #2D3B2D; font-weight: 600;
                            text-transform: uppercase; letter-spacing: 1px; margin-bottom: 0.5rem;'>
                    Upcoming
                </div>
                <div style='font-size: 2.5rem; font-weight: 700; color: #9B7730;'>
                    {reminders["upcoming_count"]}
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

    st.markdown("<br>", unsafe_allow_html=True)

    # Helper function to render an upcoming notification card (redesigned)
    def render_upcoming_card(reminder: dict) -> None:
        """Render a clean, professional upcoming reminder card"""
        spray_date = reminder.get("spray_date")
        plant = reminder.get("plant", "") or "Unknown Plant"
        disease = reminder.get("disease", "") or "Unknown Disease"
        days_diff = reminder.get("days_diff", 0)
        
        # Format status text
        if days_diff == 1:
            status_text = "In 1 day"
        else:
            status_text = f"In {days_diff} days"
        
        # Format date
        try:
            date_formatted = spray_date.strftime("%d %B %Y")
        except:
            date_formatted = str(spray_date)
        
        # Render the complete card as a single self-contained HTML block
        st.markdown(
            f"""<div style="background: rgba(244,235,202,0.88); border-radius: 18px; padding: 1.5rem; margin-bottom: 1.5rem; box-shadow: 0 6px 15px rgba(45,59,45,0.08); border: 1px solid rgba(228,201,143,0.35); border-left: 5px solid #E4C98F;">
<div style="display:flex; justify-content:space-between; align-items:flex-start; margin-bottom:1rem;">
<div style="display:flex; align-items:flex-start; gap:0.75rem;">
<span style="font-size:1.5rem; line-height:1;">🔔</span>
<div>
<div style="font-size:1.1rem; font-weight:700; color:#263D2B; margin-bottom:0.25rem; line-height:1.3;">{plant}</div>
<div style="font-size:0.9rem; color:#6D7E69; line-height:1.3;">{disease}</div>
</div>
</div>
<span style="background:rgba(126,132,7,0.15); color:#4A5504; padding:4px 12px; border-radius:12px; font-size:0.75rem; font-weight:600; white-space:nowrap;">Upcoming</span>
</div>
<hr style="border:none; border-top:1px solid rgba(228,201,143,0.4); margin:1rem 0;">
<div style="display:flex; justify-content:space-between; align-items:flex-start;">
<div>
<div style="font-size:0.75rem; color:#6D7E69; margin-bottom:0.3rem; font-weight:500;">Scheduled Spray Date</div>
<div style="font-size:0.95rem; color:#263D2B; font-weight:600;">{date_formatted}</div>
</div>
<div style="text-align:right;">
<div style="font-size:0.75rem; color:#6D7E69; margin-bottom:0.3rem; font-weight:500;">Status</div>
<div style="font-size:0.95rem; color:#7E8407; font-weight:600;">{status_text}</div>
</div>
</div>
</div>""",
            unsafe_allow_html=True,
        )
    
    # Helper function to render a "Due Today" card
    def render_today_card(reminder: dict) -> None:
        """Render a Due Today reminder card"""
        spray_date = reminder.get("spray_date")
        plant = reminder.get("plant", "") or "Unknown Plant"
        disease = reminder.get("disease", "") or "Unknown Disease"
        
        # Format date
        try:
            date_formatted = spray_date.strftime("%d %B %Y")
        except:
            date_formatted = str(spray_date)
        
        # Build card using st.container and st.columns
        with st.container():
            # Apply card styling
            st.markdown(
                '<div style="background: #F4EBCA; border: 1px solid #6D7E69; border-left: 4px solid #6D7E69; border-radius: 16px; padding: 1.5rem; margin-bottom: 1rem; box-shadow: 0 2px 8px rgba(45, 59, 45, 0.06);">',
                unsafe_allow_html=True
            )
            
            # Top section
            col_left, col_right = st.columns([4, 1])
            with col_left:
                st.markdown(
                    f'<div style="display: flex; align-items: flex-start; gap: 0.75rem;">'
                    f'<span style="font-size: 1.5rem; line-height: 1;">🌿</span>'
                    f'<div>'
                    f'<div style="font-size: 1.1rem; font-weight: 700; color: #263D2B; margin-bottom: 0.25rem; line-height: 1.3;">{plant}</div>'
                    f'<div style="font-size: 0.9rem; color: #6D7E69; line-height: 1.3;">{disease}</div>'
                    f'</div></div>',
                    unsafe_allow_html=True
                )
            with col_right:
                st.markdown(
                    '<span style="background: rgba(109, 126, 105, 0.2); color: #2D3B2D; padding: 4px 12px; border-radius: 12px; font-size: 0.75rem; font-weight: 600; white-space: nowrap; display: inline-block;">Due Today</span>',
                    unsafe_allow_html=True
                )
            
            # Divider
            st.markdown('<hr style="border: none; border-top: 1px solid rgba(228, 201, 143, 0.4); margin: 1rem 0;">', unsafe_allow_html=True)
            
            # Bottom section
            col_date, col_status = st.columns(2)
            with col_date:
                st.markdown(
                    f'<div>'
                    f'<div style="font-size: 0.75rem; color: #6D7E69; margin-bottom: 0.3rem; font-weight: 500;">Scheduled Spray Date</div>'
                    f'<div style="font-size: 0.95rem; color: #263D2B; font-weight: 600;">{date_formatted}</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            with col_status:
                st.markdown(
                    f'<div style="text-align: right;">'
                    f'<div style="font-size: 0.75rem; color: #6D7E69; margin-bottom: 0.3rem; font-weight: 500;">Status</div>'
                    f'<div style="font-size: 0.95rem; color: #6D7E69; font-weight: 700;">Due Today</div>'
                    f'</div>',
                    unsafe_allow_html=True
                )
            
            # Close card wrapper
            st.markdown('</div>', unsafe_allow_html=True)

    # Display Due Today reminders
    if reminders["today_count"] > 0:
        st.markdown(
            f"""
            <div style='font-size: 1.25rem; font-weight: 600; color: #2D3B2D; margin: 2rem 0 1.5rem; display: flex; align-items: center; gap: 0.5rem;'>
                🌿 Due Today ({reminders["today_count"]})
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        for reminder in reminders["today"]:
            render_today_card(reminder)

    # Display Upcoming reminders
    if reminders["upcoming_count"] > 0:
        st.markdown(
            f"""
            <div style='font-size: 1.25rem; font-weight: 600; color: #2D3B2D; margin: 2rem 0 1.5rem; display: flex; align-items: center; gap: 0.5rem;'>
                🔔 Upcoming Reminders ({reminders["upcoming_count"]})
            </div>
            """,
            unsafe_allow_html=True,
        )
        
        for reminder in reminders["upcoming"]:
            render_upcoming_card(reminder)

    # Info section
    st.markdown(
        """
        <div style='background: rgba(228, 201, 143, 0.2); border-radius: 16px;
                    padding: 1.5rem; margin-top: 2rem; border: 1px solid rgba(228, 201, 143, 0.4);'>
            <div style='font-size: 0.9rem; color: #2D3B2D; line-height: 1.7;'>
                <strong style='color: #2D3B2D;'>💡 About Reminders:</strong><br>
                • Reminders are automatically created when you set a spray schedule from the main dashboard.<br>
                • They persist across application restarts.<br>
                • "Due Today" reminders require immediate attention.<br>
                • "Upcoming" reminders help you plan ahead.
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )
