# -*- coding: utf-8 -*-
import streamlit as st
import pandas as pd
import requests
import json
import time

# -- PAGE CONFIGURATION --------------------------------------------------------
st.set_page_config(
    page_title="Katrium SEO Intelligence",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded"
)

# -- SESSION STATE INITIALIZATION ----------------------------------------------
if 'results' not in st.session_state:
    st.session_state['results'] = None
if 'analysis_started' not in st.session_state:
    st.session_state['analysis_started'] = False

# -- GLOBAL CSS & THEME STYLING ------------------------------------------------
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&family=Space+Grotesk:wght@400;500;600;700&display=swap');

/* -- Reset & Base -- */
html, body, [class*="css"] { 
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    -webkit-font-smoothing: antialiased;
}

/* -- Page background -- */
.stApp { 
    background: #090d16; 
    color: #e2e8f0;
}
.main .block-container { 
    padding: 2rem 3rem 4rem; 
    max-width: 1480px; 
}

/* -- Sidebar -- */
[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0b101d 0%, #080c16 100%);
    border-right: 1px solid #1e293b;
}
[data-testid="stSidebar"] .block-container { 
    padding: 1.8rem 1.4rem; 
}

/* -- Hide Streamlit chrome -- */
#MainMenu, footer, header { visibility: hidden; }
[data-testid="stToolbar"] { display: none; }

/* -- Typography -- */
h1, h2, h3, .heading-font { 
    font-family: 'Space Grotesk', sans-serif;
    letter-spacing: -0.02em;
}

/* -- Metric cards -- */
[data-testid="stMetric"] {
    background: #0f172a;
    border: 1px solid #1e293b;
    border-radius: 14px;
    padding: 1.1rem 1.3rem !important;
    box-shadow: 0 4px 20px -2px rgba(0, 0, 0, 0.4);
    transition: all 0.25s cubic-bezier(0.16, 1, 0.3, 1);
}
[data-testid="stMetric"]:hover {
    border-color: #3b82f6;
    transform: translateY(-2px);
    box-shadow: 0 10px 25px -5px rgba(59, 130, 246, 0.15);
}
[data-testid="stMetricLabel"] { 
    color: #94a3b8 !important; 
    font-size: 0.78rem !important; 
    font-weight: 600; 
    letter-spacing: 0.05em; 
    text-transform: uppercase; 
}
[data-testid="stMetricValue"] { 
    color: #f8fafc !important; 
    font-family: 'Space Grotesk', sans-serif; 
    font-size: 1.85rem !important; 
    font-weight: 700; 
}
[data-testid="stMetricDelta"] { 
    font-size: 0.82rem !important; 
    font-weight: 600;
}

/* -- Buttons -- */
.stButton > button {
    font-family: 'Inter', sans-serif;
    font-weight: 600;
    font-size: 0.9rem;
    letter-spacing: 0.01em;
    border-radius: 10px;
    border: none;
    transition: all 0.2s ease;
    cursor: pointer;
}
.stButton > button[kind="primary"] {
    background: linear-gradient(135deg, #2563eb 0%, #1d4ed8 100%) !important;
    color: #ffffff !important;
    box-shadow: 0 4px 18px rgba(37, 99, 235, 0.4);
    padding: 0.75rem 1.8rem !important;
}
.stButton > button[kind="primary"]:hover {
    background: linear-gradient(135deg, #3b82f6 0%, #2563eb 100%) !important;
    box-shadow: 0 8px 25px rgba(37, 99, 235, 0.6);
    transform: translateY(-1.5px);
}
.stButton > button[kind="secondary"] {
    background: #0f172a !important;
    color: #94a3b8 !important;
    border: 1px solid #1e293b !important;
}
.stButton > button[kind="secondary"]:hover {
    background: #1e293b !important;
    color: #f8fafc !important;
    border-color: #334155 !important;
}

/* -- Tabs -- */
[data-testid="stTabs"] { background: transparent; }
button[data-baseweb="tab"] {
    font-family: 'Inter', sans-serif !important;
    font-weight: 600 !important;
    font-size: 0.88rem !important;
    color: #64748b !important;
    padding: 0.75rem 1.3rem !important;
    background: transparent !important;
    border: none !important;
    border-bottom: 2px solid transparent !important;
    transition: all 0.2s ease !important;
}
button[data-baseweb="tab"][aria-selected="true"] {
    color: #60a5fa !important;
    border-bottom: 2px solid #60a5fa !important;
}
button[data-baseweb="tab"]:hover {
    color: #f1f5f9 !important;
    background: rgba(15, 23, 42, 0.6) !important;
    border-radius: 8px 8px 0 0;
}
[data-testid="stTabContent"] { 
    background: transparent; 
    padding-top: 1.4rem; 
}

/* -- Inputs -- */
.stTextInput > div > div > input {
    background: #0f172a !important;
    border: 1px solid #1e293b !important;
    border-radius: 10px !important;
    color: #f8fafc !important;
    font-size: 0.9rem !important;
    padding: 0.65rem 0.9rem !important;
    transition: all 0.2s ease !important;
}
.stTextInput > div > div > input:focus { 
    border-color: #3b82f6 !important; 
    box-shadow: 0 0 0 3px rgba(59, 130, 246, 0.2) !important; 
}
.stTextInput > div > div > input::placeholder { color: #475569 !important; }
.stTextInput label { color: #94a3b8 !important; font-size: 0.82rem !important; font-weight: 600; }

/* -- File uploader -- */
[data-testid="stFileUploader"] {
    background: #0f172a !important;
    border: 1.5px dashed #1e293b !important;
    border-radius: 12px !important;
    padding: 0.8rem !important;
    transition: all 0.2s ease;
}
[data-testid="stFileUploader"]:hover { 
    border-color: #3b82f6 !important; 
    background: #111c35 !important;
}

/* -- Dataframe -- */
[data-testid="stDataFrame"] { border-radius: 12px; overflow: hidden; border: 1px solid #1e293b; }
[data-testid="stDataFrame"] table { background: #0f172a; color: #cbd5e1; }
[data-testid="stDataFrame"] th { 
    background: #090d16 !important; 
    color: #60a5fa !important; 
    font-size: 0.78rem; 
    font-weight: 700; 
    text-transform: uppercase; 
    letter-spacing: 0.06em; 
    padding: 0.8rem 1rem !important; 
}
[data-testid="stDataFrame"] td { 
    border-color: #1e293b !important; 
    padding: 0.7rem 1rem !important; 
    font-size: 0.85rem; 
}
[data-testid="stDataFrame"] tr:hover td { background: #1e293b !important; color: #f8fafc !important; }

/* -- Expander -- */
details { 
    background: #0f172a !important; 
    border: 1px solid #1e293b !important; 
    border-radius: 12px !important; 
    margin-bottom: 0.8rem !important; 
    transition: all 0.2s ease; 
    overflow: hidden;
}
details:hover { border-color: #334155 !important; }
details summary { 
    padding: 1rem 1.2rem !important; 
    color: #f1f5f9 !important; 
    font-weight: 600 !important; 
    font-size: 0.92rem !important; 
    cursor: pointer; 
}
details[open] { 
    border-color: #3b82f6 !important; 
    box-shadow: 0 4px 20px rgba(0, 0, 0, 0.3);
}

/* -- Progress bar -- */
[data-testid="stProgress"] > div > div {
    background: linear-gradient(90deg, #2563eb, #60a5fa) !important;
    border-radius: 8px !important;
    transition: width 0.5s ease !important;
}
[data-testid="stProgress"] > div { 
    background: #1e293b !important; 
    border-radius: 8px !important; 
    height: 10px !important; 
}

/* -- Alerts -- */
[data-testid="stAlert"] { 
    border-radius: 12px !important; 
    border-left-width: 4px !important; 
    font-size: 0.9rem !important; 
}

/* -- Download button -- */
.stDownloadButton > button {
    background: #0f172a !important;
    border: 1px solid #1e293b !important;
    color: #60a5fa !important;
    border-radius: 10px !important;
    font-weight: 600 !important;
    transition: all 0.2s ease;
    width: 100%;
    padding: 0.65rem 1rem !important;
}
.stDownloadButton > button:hover {
    background: #1e293b !important;
    border-color: #3b82f6 !important;
    color: #93c5fd !important;
    transform: translateY(-1.5px);
}

/* -- Custom UI Components -- */
.section-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.15rem; 
    font-weight: 700;
    color: #f8fafc; 
    margin-bottom: 0.25rem;
    display: flex; 
    align-items: center; 
    gap: 0.6rem;
}
.section-sub { 
    color: #94a3b8; 
    font-size: 0.85rem; 
    line-height: 1.55;
    margin-bottom: 1.2rem; 
}

.step-header {
    background: linear-gradient(135deg, #0f172a 0%, #090d16 100%);
    border: 1px solid #1e293b; 
    border-radius: 16px;
    padding: 1.4rem 1.8rem; 
    margin-bottom: 1.5rem;
    position: relative; 
    overflow: hidden;
    box-shadow: 0 4px 20px rgba(0,0,0,0.25);
}
.step-header::before {
    content: ''; 
    position: absolute; 
    top: 0; 
    left: 0;
    width: 5px; 
    height: 100%;
    background: linear-gradient(180deg, #2563eb, #60a5fa);
}
.step-number {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 0.75rem; 
    font-weight: 700;
    color: #3b82f6; 
    text-transform: uppercase; 
    letter-spacing: 0.12em;
    margin-bottom: 0.2rem;
}
.step-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.3rem; 
    font-weight: 700; 
    color: #f8fafc;
}

.priority-badge {
    display: inline-block; 
    padding: 0.25rem 0.7rem;
    border-radius: 6px; 
    font-size: 0.74rem;
    font-weight: 700; 
    letter-spacing: 0.04em;
}
.p1 { background: rgba(239, 68, 68, 0.15); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.3); }
.p2 { background: rgba(245, 158, 11, 0.15); color: #fbbf24; border: 1px solid rgba(245, 158, 11, 0.3); }
.p3 { background: rgba(59, 130, 246, 0.15); color: #60a5fa; border: 1px solid rgba(59, 130, 246, 0.3); }
.p4 { background: rgba(148, 163, 184, 0.15); color: #94a3b8; border: 1px solid rgba(148, 163, 184, 0.3); }

.tag {
    display: inline-block; 
    padding: 0.2rem 0.6rem;
    border-radius: 6px; 
    font-size: 0.74rem; 
    font-weight: 600;
    margin-right: 0.4rem; 
    margin-bottom: 0.5rem;
}
.tag-service { background: rgba(239, 68, 68, 0.12); color: #f87171; border: 1px solid rgba(239, 68, 68, 0.25); }
.tag-info { background: rgba(34, 197, 94, 0.12); color: #4ade80; border: 1px solid rgba(34, 197, 94, 0.25); }
.tag-fi { background: rgba(59, 130, 246, 0.12); color: #93c5fd; border: 1px solid rgba(59, 130, 246, 0.25); }
.tag-en { background: rgba(148, 163, 184, 0.12); color: #cbd5e1; border: 1px solid rgba(148, 163, 184, 0.25); }

.sidebar-logo {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.25rem; 
    font-weight: 700;
    color: #f8fafc; 
    letter-spacing: -0.02em;
    margin-bottom: 0.15rem;
}
.sidebar-sub { 
    color: #64748b; 
    font-size: 0.78rem; 
    font-weight: 500;
    margin-bottom: 1.2rem; 
}

.connected-badge {
    display: flex; 
    align-items: center; 
    gap: 0.6rem;
    background: rgba(34, 197, 94, 0.1); 
    border: 1px solid rgba(34, 197, 94, 0.3);
    border-radius: 10px; 
    padding: 0.65rem 0.95rem;
    color: #4ade80; 
    font-size: 0.84rem; 
    font-weight: 600;
}
.connected-dot {
    width: 8px; 
    height: 8px; 
    border-radius: 50%;
    background: #4ade80; 
    box-shadow: 0 0 10px #4ade80;
    animation: pulse 2s infinite;
}
.error-badge {
    display: flex; 
    align-items: center; 
    gap: 0.6rem;
    background: rgba(239, 68, 68, 0.1); 
    border: 1px solid rgba(239, 68, 68, 0.3);
    border-radius: 10px; 
    padding: 0.65rem 0.95rem;
    color: #f87171; 
    font-size: 0.84rem; 
    font-weight: 600;
}

.divider {
    height: 1px; 
    background: #1e293b;
    margin: 1.5rem 0; 
    border: none;
}

.how-step {
    background: #0f172a; 
    border: 1px solid #1e293b;
    border-radius: 14px; 
    padding: 1.4rem;
    text-align: left; 
    transition: all 0.25s ease;
    height: 100%;
}
.how-step:hover { 
    border-color: #3b82f6; 
    transform: translateY(-3px); 
    box-shadow: 0 8px 25px -5px rgba(59, 130, 246, 0.15);
}
.how-step .how-num {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.8rem; 
    font-weight: 700; 
    color: #3b82f6;
    line-height: 1; 
    margin-bottom: 0.6rem;
}
.how-step .how-title { 
    color: #f8fafc; 
    font-weight: 700; 
    font-size: 0.95rem; 
    margin-bottom: 0.4rem; 
}
.how-step .how-desc { 
    color: #94a3b8; 
    font-size: 0.82rem; 
    line-height: 1.55; 
}

.hero-banner {
    background: linear-gradient(135deg, #0b1120 0%, #0f172a 50%, #0d162d 100%);
    border: 1px solid #1e293b; 
    border-radius: 20px;
    padding: 2.8rem 2.8rem 2.2rem;
    margin-bottom: 2rem; 
    position: relative; 
    overflow: hidden;
    box-shadow: 0 10px 30px -10px rgba(0, 0, 0, 0.5);
    animation: fadeInUp 0.5s ease;
}
.hero-banner::after {
    content: '';
    position: absolute; 
    top: -80px; 
    right: -80px;
    width: 280px; 
    height: 280px; 
    border-radius: 50%;
    background: radial-gradient(circle, rgba(59, 130, 246, 0.15) 0%, transparent 70%);
    pointer-events: none;
}
.hero-eyebrow {
    font-size: 0.75rem; 
    font-weight: 700;
    color: #3b82f6; 
    text-transform: uppercase; 
    letter-spacing: 0.14em;
    margin-bottom: 0.7rem;
}
.hero-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 2.4rem; 
    font-weight: 700; 
    color: #f8fafc;
    line-height: 1.15; 
    margin-bottom: 0.9rem;
}
.hero-title span { color: #60a5fa; }
.hero-desc { 
    color: #94a3b8; 
    font-size: 0.96rem; 
    line-height: 1.65; 
    max-width: 580px; 
}

.results-header {
    background: linear-gradient(135deg, #0f172a 0%, #090d16 100%);
    border: 1px solid #1e293b; 
    border-radius: 16px;
    padding: 1.6rem 2.2rem; 
    margin-bottom: 1.8rem;
    box-shadow: 0 4px 20px rgba(0,0,0,0.3);
}
.results-title {
    font-family: 'Space Grotesk', sans-serif;
    font-size: 1.5rem; 
    font-weight: 700; 
    color: #f8fafc; 
    margin-bottom: 0.4rem;
}
.results-sub { color: #94a3b8; font-size: 0.88rem; }

.pill {
    display: inline-block; 
    padding: 0.2rem 0.65rem;
    border-radius: 20px; 
    font-size: 0.74rem; 
    font-weight: 600;
}

.export-card {
    background: #0f172a; 
    border: 1px solid #1e293b;
    border-radius: 14px; 
    padding: 1.6rem;
    text-align: center; 
    transition: all 0.25s ease;
    height: 100%;
}
.export-card:hover { 
    border-color: #3b82f6; 
    transform: translateY(-3px); 
    box-shadow: 0 8px 25px -5px rgba(59, 130, 246, 0.15);
}
.export-icon { font-size: 2.2rem; margin-bottom: 0.6rem; }
.export-title { color: #f8fafc; font-weight: 700; font-size: 0.95rem; margin-bottom: 0.3rem; }
.export-desc { color: #94a3b8; font-size: 0.8rem; line-height: 1.5; margin-bottom: 1.2rem; }

@keyframes fadeInUp {
    from { opacity: 0; transform: translateY(12px); }
    to   { opacity: 1; transform: translateY(0); }
}
@keyframes pulse {
    0%, 100% { opacity: 1; }
    50% { opacity: 0.4; }
}
@keyframes shimmer {
    0% { background-position: -200% 0; }
    100% { background-position: 200% 0; }
}

.loading-bar {
    height: 4px;
    background: linear-gradient(90deg, #090d16 0%, #2563eb 50%, #090d16 100%);
    background-size: 200% 100%;
    animation: shimmer 1.6s infinite;
    border-radius: 4px; 
    margin-bottom: 1.2rem;
}
</style>
""", unsafe_allow_html=True)

# -- SIDEBAR -------------------------------------------------------------------
with st.sidebar:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:0.75rem;">
        <div style="background:linear-gradient(135deg,#2563eb,#60a5fa);border-radius:10px;width:36px;height:36px;display:flex;align-items:center;justify-content:center;font-size:1.1rem;font-weight:800;color:white;font-family:'Space Grotesk',sans-serif;box-shadow:0 4px 12px rgba(37,99,235,0.4);flex-shrink:0;">K</div>
        <div>
            <div class="sidebar-logo" style="margin:0;">Katrium SEO</div>
            <div style="color:#64748b;font-size:0.75rem;font-weight:500;">Intelligence Platform · M1+M2+M3</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown('<div style="color:#94a3b8;font-size:0.78rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.8rem;">Backend & API Keys</div>', unsafe_allow_html=True)

    backend_url = st.text_input(
        "Backend URL (ngrok)",
        placeholder="https://xxxx.ngrok-free.app",
        help="Copy the ngrok URL from your Colab notebook"
    )
    groq_api_key = st.text_input(
        "Groq API Key",
        type="password",
        placeholder="gsk_...",
        help="Free at console.groq.com &mdash; used to generate AI content briefs"
    )
    serpapi_key = st.text_input(
        "SerpApi Key",
        type="password",
        placeholder="serpapi key...",
        help="serpapi.com &mdash; detects P1 competitors dynamically each month"
    )

    if backend_url:
        try:
            r = requests.get(f"{backend_url.rstrip('/')}/health", timeout=5)
            if r.status_code == 200:
                data = r.json()
                st.markdown(f"""
                <div class="connected-badge">
                    <div class="connected-dot"></div>
                    Backend connected
                </div>
                <div style="color:#64748b;font-size:0.75rem;margin-top:0.5rem;margin-left:0.2rem;line-height:1.4;">
                    Pipeline: {data.get('pipeline','M1+M2+M3')}<br>
                    Model: paraphrase-multilingual-MiniLM
                </div>
                """, unsafe_allow_html=True)
            else:
                st.markdown('<div class="error-badge">⚠ Backend unreachable</div>', unsafe_allow_html=True)
        except:
            st.markdown('<div class="error-badge">⚠ Cannot reach backend</div>', unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown('<div style="color:#94a3b8;font-size:0.78rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.8rem;">Analysis Settings</div>', unsafe_allow_html=True)

    analysis_mode = st.radio(
        "Analysis Mode",
        options=["🗓️ This Month (use saved SERP data)", "🔄 New Month (run SerpApi)"],
        index=0,
        help="This Month = use saved CSV data, no SerpApi credits used. New Month = run SerpApi dynamically.",
        label_visibility="collapsed"
    )

    use_saved_serp = (analysis_mode == "🗓️ This Month (use saved SERP data)")

    if use_saved_serp:
        st.markdown('''<div style="background:rgba(34,197,94,0.08);border:1px solid rgba(34,197,94,0.25);
                    border-radius:10px;padding:0.75rem 0.95rem;color:#4ade80;font-size:0.8rem;margin-bottom:0.6rem;">
            ✅ No SerpApi credits used &mdash; upload your saved SERP CSV files below.
        </div>''', unsafe_allow_html=True)
        serp_details_file = st.file_uploader(
            "📄 Katrium_SERP_Details.csv",
            type=["csv"],
            help="SERP details from previous month analysis"
        )
        serp_sim_file = st.file_uploader(
            "📄 Katrium_SERP_Similarity.csv",
            type=["csv"],
            help="SERP similarity scores from previous month analysis"
        )
    else:
        serp_details_file = None
        serp_sim_file     = None
        st.markdown('''<div style="background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.25);
                    border-radius:10px;padding:0.75rem 0.95rem;color:#fbbf24;font-size:0.8rem;margin-bottom:0.6rem;">
            ⚠️ SerpApi credits will be used &mdash; all MR cluster queries will be analyzed.
        </div>''', unsafe_allow_html=True)

        test_mode = st.checkbox(
            "🧪 Test mode (5 queries only)",
            value=False,
            help="Uses only 5 SerpApi credits to verify results before full run."
        )
        if test_mode:
            st.markdown('<div style="color:#fbbf24;font-size:0.75rem;margin-top:-0.3rem;">⚠️ Only 5 credits used &mdash; good for verification</div>', unsafe_allow_html=True)
    
    if not use_saved_serp and "test_mode" not in dir():
        test_mode = False

    st.markdown('<div style="height:0.4rem;"></div>', unsafe_allow_html=True)

    max_briefs = st.slider(
        "Max Content Briefs to generate",
        min_value=5,
        max_value=149,
        value=30,
        step=5,
        help="More briefs = better coverage but longer analysis time. 30 briefs &#8776; 5 min · 149 briefs &#8776; 30 min"
    )
    st.markdown(f'<div style="color:#64748b;font-size:0.75rem;margin-top:-0.3rem;">⏱ Estimated time: ~{max_briefs // 6} min for briefs generation</div>', unsafe_allow_html=True)

    st.markdown('<div style="height:0.6rem;"></div>', unsafe_allow_html=True)

    st.markdown('''
    <div style="background:rgba(59,130,246,0.08);border:1px solid rgba(59,130,246,0.25);
                border-radius:10px;padding:0.75rem 0.95rem;color:#60a5fa;font-size:0.8rem;">
        🌍 <strong>Competitor Detection</strong><br>
        <span style="color:#94a3b8;font-size:0.76rem;">Global results (no geo bias) &mdash; detects real B2B Market Research leaders worldwide</span>
    </div>
    ''', unsafe_allow_html=True)
    gl_code = None  # global results

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    if backend_url:
        if st.button("📊 Load existing results", help="Load results from a previous analysis", use_container_width=True):
            try:
                res_data = requests.get(f"{backend_url.rstrip('/')}/results", timeout=10).json()
                if res_data.get('status') == 'done':
                    st.session_state['results'] = res_data['results']
                    st.session_state['analysis_started'] = False
                    st.rerun()
                else:
                    st.warning("No results yet &mdash; run an analysis first.")
            except Exception as e:
                st.error(f"Error: {e}")

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    st.markdown("""
    <div style="font-size:0.78rem;color:#475569;line-height:1.8;">
        <div style="color:#94a3b8;font-weight:700;margin-bottom:0.5rem;font-size:0.75rem;text-transform:uppercase;letter-spacing:0.06em;">Pipeline Architecture</div>
        <div>&#9679; BERT Clustering (6 pillars)</div>
        <div>&#9679; WordPress API classification</div>
        <div>&#9679; CPS via BERT centroids</div>
        <div>&#9679; Random Forest vs SVM</div>
        <div>&#9679; LSI TF-IDF + BERT 0.40</div>
        <div>&#9679; SerpApi dynamic competitors</div>
        <div>&#9679; RAG + Llama 3.3 70B</div>
        <div style="margin-top:1.2rem;color:#475569;font-size:0.74rem;font-weight:500;">PFE Internship · Katrium · 2026</div>
    </div>
    """, unsafe_allow_html=True)

# -- HERO BANNER ---------------------------------------------------------------
if not st.session_state.get('results'):
    st.markdown("""
    <div class="hero-banner">
        <div class="hero-eyebrow">Katrium SEO Intelligence</div>
        <div class="hero-title">Your SEO data.<br><span>Fully automated.</span></div>
        <div class="hero-desc">
            Upload two CSV files from Google Search Console and get a complete audit in minutes &mdash;
            competitor intelligence, content gaps, AI-written briefs, and a prioritized action plan.
            No technical knowledge required.
        </div>
    </div>
    """, unsafe_allow_html=True)

    # -- HOW IT WORKS ----------------------------------------------------------
    c1, c2, c3, c4 = st.columns(4)
    steps = [
        ("01", "Export from GSC", "Performance &#8594; Queries &#8594; Export CSV<br>Performance &#8594; Pages &#8594; Export CSV"),
        ("02", "Start Colab backend", "Open the notebook · Run all cells<br>Copy the ngrok URL &#8594; paste in sidebar"),
        ("03", "Upload & analyse", "Upload your 2 CSV files below<br>Click Run Full Analysis · Wait ~20 min"),
        ("04", "Download results", "View all insights in the tabs below<br>Download 3 ready-to-use CSV files"),
    ]
    for col, (num, title, desc) in zip([c1,c2,c3,c4], steps):
        with col:
            st.markdown(f"""
            <div class="how-step">
                <div class="how-num">{num}</div>
                <div class="how-title">{title}</div>
                <div class="how-desc">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

# -- STEP 1 &mdash; UPLOAD -----------------------------------------------------------
st.markdown("""
<div class="step-header">
    <div class="step-number">Step 1</div>
    <div class="step-title">Upload GSC Exports</div>
</div>
""", unsafe_allow_html=True)

col1, col2 = st.columns(2)
with col1:
    st.markdown("""
    <div style="color:#cbd5e1;font-size:0.88rem;font-weight:600;margin-bottom:0.6rem;">
        📄 Queries.csv <span style="color:#64748b;font-weight:400;font-size:0.8rem;">&mdash; GSC &#8594; Performance &#8594; Queries &#8594; Export</span>
    </div>
    """, unsafe_allow_html=True)
    queries_file = st.file_uploader("Upload Queries.csv", type=["csv"], label_visibility="collapsed")
    if queries_file:
        try:
            q_preview = pd.read_csv(queries_file)
            queries_file.seek(0)
            st.markdown(f"""
            <div style="background:rgba(34,197,94,0.1);border:1px solid rgba(34,197,94,0.3);border-radius:10px;
                        padding:0.65rem 1rem;color:#4ade80;font-size:0.85rem;font-weight:600;margin-bottom:0.8rem;">
                ✓ {len(q_preview):,} queries loaded
            </div>
            """, unsafe_allow_html=True)
            st.dataframe(q_preview.head(4), use_container_width=True, hide_index=True)
        except Exception as e:
            st.error(f"Error reading file: {e}")

with col2:
    st.markdown("""
    <div style="color:#cbd5e1;font-size:0.88rem;font-weight:600;margin-bottom:0.6rem;">
        📄 Pages.csv <span style="color:#64748b;font-weight:400;font-size:0.8rem;">&mdash; GSC &#8594; Performance &#8594; Pages &#8594; Export</span>
    </div>
    """, unsafe_allow_html=True)
    pages_file = st.file_uploader("Upload Pages.csv", type=["csv"], label_visibility="collapsed")
    if pages_file:
        try:
            p_preview = pd.read_csv(pages_file)
            pages_file.seek(0)
            st.markdown(f"""
            <div style="background:rgba(34,197,94,0.1);border:1px solid rgba(34,197,94,0.3);border-radius:10px;
                        padding:0.65rem 1rem;color:#4ade80;font-size:0.85rem;font-weight:600;margin-bottom:0.8rem;">
                ✓ {len(p_preview):,} pages loaded
            </div>
            """, unsafe_allow_html=True)
            st.dataframe(p_preview.head(4), use_container_width=True, hide_index=True)
        except Exception as e:
            st.error(f"Error reading file: {e}")

st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

# -- STEP 2 &mdash; RUN -------------------------------------------------------------
st.markdown("""
<div class="step-header">
    <div class="step-number">Step 2</div>
    <div class="step-title">Run Full Analysis</div>
</div>
""", unsafe_allow_html=True)

ready = backend_url and groq_api_key and serpapi_key and queries_file and pages_file

if not backend_url:
    st.markdown('<div style="color:#fbbf24;font-size:0.88rem;padding:0.9rem 1.1rem;background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.25);border-radius:10px;">⚠ Enter the backend URL in the sidebar</div>', unsafe_allow_html=True)
elif not groq_api_key:
    st.markdown('<div style="color:#fbbf24;font-size:0.88rem;padding:0.9rem 1.1rem;background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.25);border-radius:10px;">⚠ Enter your Groq API key in the sidebar</div>', unsafe_allow_html=True)
elif not serpapi_key:
    st.markdown('<div style="color:#fbbf24;font-size:0.88rem;padding:0.9rem 1.1rem;background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.25);border-radius:10px;">⚠ Enter your SerpApi key in the sidebar</div>', unsafe_allow_html=True)
elif not queries_file or not pages_file:
    st.markdown('<div style="color:#fbbf24;font-size:0.88rem;padding:0.9rem 1.1rem;background:rgba(245,158,11,0.08);border:1px solid rgba(245,158,11,0.25);border-radius:10px;">⚠ Upload both CSV files above</div>', unsafe_allow_html=True)

if ready:
    col_run, col_check = st.columns([3, 1])
    with col_run:
        run_clicked = st.button("🚀  Run Full Analysis  &mdash;  M1 + M2 + M3", type="primary", use_container_width=True)
    with col_check:
        if st.button("&#8634;  Check results", use_container_width=True):
            try:
                res_data = requests.get(f"{backend_url.rstrip('/')}/results", timeout=10).json()
                if res_data.get('status') == 'done':
                    st.session_state['results'] = res_data['results']
                    st.session_state['analysis_started'] = False
                    st.rerun()
                else:
                    st.info("Analysis still running...")
            except Exception as e:
                st.error(f"Error: {e}")

    if run_clicked:
        with st.spinner("Sending files to backend..."):
            try:
                queries_file.seek(0); pages_file.seek(0)
                files_to_send = {
                    'queries': ('queries.csv', queries_file.read(), 'text/csv'),
                    'pages':   ('pages.csv',   pages_file.read(),  'text/csv'),
                }
                if use_saved_serp and serp_details_file and serp_sim_file:
                    serp_details_file.seek(0)
                    serp_sim_file.seek(0)
                    files_to_send['serp_details'] = ('serp_details.csv', serp_details_file.read(), 'text/csv')
                    files_to_send['serp_sim']     = ('serp_sim.csv',     serp_sim_file.read(),     'text/csv')

                response = requests.post(
                    f"{backend_url.rstrip('/')}/analyze",
                    files=files_to_send,
                    data={
                        'groq_api_key':    groq_api_key,
                        'serpapi_key':     serpapi_key,
                        'max_briefs':      str(max_briefs),
                        'test_mode':       'true' if (not use_saved_serp and test_mode) else 'false',
                        'use_saved_serp':  'true' if use_saved_serp else 'false'
                    },
                    timeout=30
                )
                if response.status_code == 200:
                    st.session_state['analysis_started'] = True
                    st.session_state['results'] = None
                    st.rerun()
                else:
                    st.error(f"Backend error: {response.text}")
            except Exception as e:
                st.error(f"Connection error: {e}")

# -- PROGRESS -----------------------------------------------------------------
if st.session_state.get('analysis_started') and backend_url:
    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
    st.markdown('<div class="loading-bar"></div>', unsafe_allow_html=True)

    try:
        prog = requests.get(f"{backend_url.rstrip('/')}/progress", timeout=5).json()
        pct  = max(0, min(100, int(prog.get('pct', 0))))
        step = prog.get('step', 'Processing...')

        col_pct, col_step = st.columns([1, 5])
        with col_pct:
            st.markdown(f'<div style="font-family:Space Grotesk,sans-serif;font-size:2.8rem;font-weight:700;color:#60a5fa;line-height:1;">{pct}%</div>', unsafe_allow_html=True)
        with col_step:
            st.markdown(f'<div style="color:#f8fafc;font-weight:600;font-size:0.95rem;padding-top:0.8rem;">{step}</div>', unsafe_allow_html=True)
            st.progress(pct / 100)

        if pct == -1:
            st.error(f"❌ Pipeline error: {step}")
            st.session_state['analysis_started'] = False
        elif pct == 100:
            res_data = requests.get(f"{backend_url.rstrip('/')}/results", timeout=10).json()
            if res_data.get('status') == 'done':
                st.session_state['results'] = res_data['results']
                st.session_state['analysis_started'] = False
                st.rerun()
    except:
        st.markdown('<div style="color:#94a3b8;font-size:0.85rem;">Connecting to backend...</div>', unsafe_allow_html=True)

    st.markdown('<div style="color:#64748b;font-size:0.8rem;margin-top:0.6rem;">Auto-refreshing every 5 seconds. Full analysis takes 20&ndash;25 minutes.</div>', unsafe_allow_html=True)
    time.sleep(5)
    st.rerun()

# -- RESULTS -------------------------------------------------------------------
if st.session_state.get('results'):
    results = st.session_state['results']
    summary = results.get('summary', {})

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # -- Results header ------------------------------------------------------
    st.markdown(f"""
    <div class="results-header">
        <div class="results-title">📊 Analysis Results</div>
        <div class="results-sub">
            {summary.get('total_queries',0):,} queries · {summary.get('total_pages',0):,} pages ·
            {summary.get('mr_cluster_queries',0)} in Market Research cluster ·
            Model: {summary.get('rf_model','Random Forest')} (F1: {summary.get('rf_f1',0):.3f})
        </div>
    </div>
    """, unsafe_allow_html=True)

    # -- KPI Row 1 &mdash; Critical metrics ----------------------------------------
    k1, k2, k3, k4, k5 = st.columns(5)
    with k1: st.metric("📉 Lost clicks/month", f"{summary.get('total_lost_clicks',0):,}", help="Clicks lost because informative pages have lower CTR than service pages")
    with k2: st.metric("💀 Dead pages", summary.get('dead_pages_0_clicks', summary.get('dead_pages',0)), delta="Needs fixing", delta_color="inverse")
    with k3: st.metric("🔍 Content gaps", summary.get('gaps_detected',0), help="Queries with no relevant landing page")
    with k4: st.metric("⚠️ Cannibalization", summary.get('cannibalization_queries',0), help="Queries competing across multiple pages")
    with k5: st.metric("📝 AI briefs", summary.get('content_briefs',0), help="Content briefs generated by Llama 3.3")

    # -- KPI Row 2 ------------------------------------------------------------
    k6, k7, k8, k9 = st.columns(4)
    with k6: st.metric("🎯 MR cluster", summary.get('mr_cluster_queries',0), help="Queries in the Market Research semantic cluster")
    with k7: st.metric("🔑 LSI terms", summary.get('lsi_semantic_terms', summary.get('lsi_terms',0)), help="Semantic terms missing vs competitors (BERT filtered)")
    with k8: st.metric("&#8618;️ Redirects", summary.get('redirect_actions',0), help="301 redirect actions identified")
    with k9:
        rf_f1 = summary.get('rf_f1', 0)
        st.metric("🤖 RF F1-score", f"{rf_f1:.3f}", help=f"Best model: {summary.get('rf_model','RF')} &mdash; {summary.get('svm_f1',0):.3f} SVM")

    # -- Priority distribution ---------------------------------------------
    pd_dist = summary.get('priority_distribution', {})
    if pd_dist:
        st.markdown('<div style="margin-top:1.2rem;margin-bottom:0.5rem;color:#94a3b8;font-size:0.78rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;">Priority Distribution</div>', unsafe_allow_html=True)
        p1,p2,p3,p4 = st.columns(4)
        with p1: st.metric("🔴 CRITIQUE", pd_dist.get('P1-CRITIQUE', pd_dist.get('🔴 CRITIQUE',0)))
        with p2: st.metric("🟠 HAUTE", pd_dist.get('P2-HAUTE', pd_dist.get('🟠 HAUTE',0)))
        with p3: st.metric("🟡 MOYENNE", pd_dist.get('P3-MOYENNE', pd_dist.get('🟡 MOYENNE',0)))
        with p4: st.metric("🟢 BASSE", pd_dist.get('P4-BASSE', pd_dist.get('🟢 BASSE',0)))

    st.markdown('<div class="divider"></div>', unsafe_allow_html=True)

    # -- TABS -----------------------------------------------------------------
    tab1, tab2, tab3, tab4, tab5, tab6, tab7 = st.tabs([
        "🎯 Opportunities", "💀 Dead Pages", "&#8618;️ Redirects",
        "🔑 LSI Terms", "📄 Content Briefs", "🌐 Competitors", "📥 Export"
    ])

    # -- TAB 1 &mdash; Opportunities -----------------------------------------------
    with tab1:
        opps = results.get('priority_opportunities', results.get('top_opportunities', []))
        st.markdown(f'<div class="section-title">🎯 Top Priority Opportunities <span style="color:#94a3b8;font-size:0.85rem;font-weight:400;margin-left:0.5rem;">({len(opps)} queries)</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Ranked by <strong>Priority Score</strong> = CPS &times; log(impressions) &times; 1/position (0-100).<br><span style="color:#f87171;">🔴 CRITIQUE &ge;75</span> · <span style="color:#fbbf24;">🟠 HAUTE &ge;50</span> · <span style="color:#f8fafc;">🟡 MOYENNE &ge;25</span> · <span style="color:#4ade80;">🟢 BASSE &lt;25</span><br><strong>CPS</strong> = commercial intent score via BERT centroids (0=informational, 1=commercial).<br><strong>Action:</strong> Start with 🔴 CRITIQUE &mdash; optimize the page title/meta/H2, or create a new page if it is a GAP.</div>', unsafe_allow_html=True)

        if opps:
            intent_col = summary.get('intent_distribution', {})
            if intent_col:
                ic1, ic2 = st.columns(2)
                with ic1: st.metric("SERVICE queries", intent_col.get('SERVICE',0))
                with ic2: st.metric("INFORMATIVE queries", intent_col.get('INFORMATIVE',0))
            st.dataframe(pd.DataFrame(opps), use_container_width=True, hide_index=True)

        qw = results.get('quick_wins', [])
        if qw:
            st.markdown('<div class="section-title" style="margin-top:1.8rem;">⚡ Quick Wins &mdash; Page 2</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-sub">Pages ranking in <strong>positions 10&ndash;20</strong> with 100+ impressions/month &mdash; already indexed by Google, just need a push.<br>These are the <strong>fastest wins</strong>: a small title/meta optimization can jump from page 2 to page 1 within weeks.<br><strong>Action:</strong> Use the New Title and New Meta recommendations &#8594; update directly in WordPress SEO plugin (Yoast or RankMath).</div>', unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(qw), use_container_width=True, hide_index=True)

        new_opps = results.get('new_content_opportunities', [])
        if new_opps:
            st.markdown('<div class="section-title" style="margin-top:1.8rem;">✨ New Content Opportunities</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-sub">Queries with <strong>commercial intent</strong> (CPS &ge; 0.50) where no Katrium page matches well (Best Fit &lt; 0.70).<br>These represent <strong>revenue opportunities</strong> &mdash; users want to hire a market research firm but find no relevant Katrium page.<br><strong>Best Fit</strong> = BERT cosine similarity between the query and the best Katrium URL (0=no match, 1=perfect).<br><strong>Action:</strong> Create a new SERVICE page for each query &mdash; use the Content Brief generated in the Content Briefs tab as your blueprint.</div>', unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(new_opps), use_container_width=True, hide_index=True)

    # -- TAB 2 &mdash; Dead Pages --------------------------------------------------
    with tab2:
        dead = results.get('dead_pages', [])
        diag = results.get('diagnostic_m1', {})
        st.markdown(f'<div class="section-title">💀 Dead Pages <span style="color:#f87171;margin-left:0.5rem;">{len(dead)} pages</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Pages with <strong>0 clicks but 100+ impressions</strong> &mdash; Google indexes them but users never click, or the page is broken/missing.<br><strong>Action:</strong> Recreate missing pages · Fix broken redirects · Add content to empty pages. Each dead page is losing real traffic every single day.</div>', unsafe_allow_html=True)

        if diag:
            d1,d2,d3,d4 = st.columns(4)
            with d1: st.metric("Dead classified", diag.get('dead_count',0))
            with d2: st.metric("SERVICE pages", diag.get('service_count',0))
            with d3: st.metric("INFORMATIVE", diag.get('info_count',0))
            with d4: st.metric("Potential clicks", f"{diag.get('total_potential',0):,}", help=f"Lost: {diag.get('total_lost',0):,} clicks/month")

        if dead:
            st.markdown("""
            <div style="background:rgba(239, 68, 68, 0.08);border:1px solid rgba(239, 68, 68, 0.25);
                        border-radius:10px;padding:0.9rem 1.1rem;color:#f87171;font-size:0.88rem;margin-bottom:1.2rem;">
                ⚠️ <strong>Action required:</strong> Recreate or restore these pages &mdash; each one is losing clicks every day.
            </div>
            """, unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(dead), use_container_width=True, hide_index=True)
        else:
            st.markdown('<div style="color:#4ade80;font-size:0.9rem;padding:1rem;">✓ No dead pages detected.</div>', unsafe_allow_html=True)

    # -- TAB 3 &mdash; Redirects ---------------------------------------------------
    with tab3:
        redir = results.get('redirect_plan', [])
        cannibal = results.get('cannibalization_detail', [])
        st.markdown(f'<div class="section-title">&#8618;️ 301 Redirect Plan <span style="color:#60a5fa;margin-left:0.5rem;">{len(redir)} actions</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Pages with <strong>0 clicks</strong> competing for the same keyword as a stronger page &mdash; consolidated via 301 redirect.<br>Language detected automatically from URL slug (Finnish/English/Swedish...) &#8594; each page redirects to its winner in the <strong>same language</strong>.<br><strong>Action:</strong> In WordPress &#8594; use the <em>Redirection</em> plugin &#8594; add each row as one 301 rule. Takes 5 minutes.</div>', unsafe_allow_html=True)

        if redir:
            st.markdown("""
            <div style="background:rgba(59, 130, 246, 0.08);border:1px solid rgba(59, 130, 246, 0.25);
                        border-radius:10px;padding:0.9rem 1.1rem;color:#60a5fa;font-size:0.88rem;margin-bottom:1.2rem;">
                💡 <strong>How to implement:</strong> In WordPress, use the Redirection plugin or add rules in .htaccess.
                Each row = one 301 redirect to add.
            </div>
            """, unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(redir), use_container_width=True, hide_index=True)

        if cannibal:
            st.markdown('<div class="section-title" style="margin-top:1.8rem;">⚠️ Cannibalization Detail</div>', unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(cannibal), use_container_width=True, hide_index=True)

        cannibal_summary = results.get('summary_cannibalization', [])
        if cannibal_summary:
            st.markdown('<div class="section-title" style="margin-top:1.8rem;">📊 Cannibalization Summary</div>', unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(cannibal_summary), use_container_width=True, hide_index=True)

    # -- TAB 4 &mdash; LSI Terms ---------------------------------------------------
    with tab4:
        lsi = results.get('lsi_semantic_gap', results.get('lsi_terms', []))
        lsi_page = results.get('lsi_tfidf_per_page', [])
        st.markdown(f'<div class="section-title">🔑 LSI Semantic Gap <span style="color:#60a5fa;margin-left:0.5rem;">{len(lsi)} terms</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub"><strong>LSI terms</strong> used heavily by P1 competitors but <strong>missing from katrium.eu</strong> &mdash; detected via TF-IDF, filtered by BERT similarity &ge; 0.40 to the MR centroid.<br><strong>GAP Score</strong> = how much more competitors use this term vs Katrium (higher = higher priority).<br><strong>Action:</strong> Add these terms naturally in H2 headings and body content. Target 1-3 terms per page section &mdash; never stuff.</div>', unsafe_allow_html=True)

        if lsi:
            st.markdown("""
            <div style="background:rgba(59, 130, 246, 0.08);border:1px solid rgba(59, 130, 246, 0.25);
                        border-radius:10px;padding:0.9rem 1.1rem;color:#93c5fd;font-size:0.88rem;margin-bottom:1.2rem;">
                💡 <strong>How to use:</strong> Integrate these terms naturally in your H2 headings and body content.
                Higher GAP Score = higher priority.
            </div>
            """, unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(lsi), use_container_width=True, hide_index=True)

        if lsi_page:
            st.markdown('<div class="section-title" style="margin-top:1.8rem;">📄 Missing Vocabulary &mdash; Per Page</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-sub">Terms that appear in your <strong>GSC queries</strong> for a page but are <strong>missing from the actual page content</strong> (TF-IDF analysis).<br>Users find your page for these terms but the page does not mention them &#8594; low relevance signal &#8594; poor ranking.<br><strong>Gap Score</strong> = query TF-IDF minus page TF-IDF (higher = more urgent). <strong>Action:</strong> Add missing terms naturally in H2 headings or FAQ section.</div>', unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(lsi_page).head(100), use_container_width=True, hide_index=True)

    # -- TAB 5 &mdash; Content Briefs ----------------------------------------------
    with tab5:
        briefs = results.get('content_briefs', [])
        st.markdown(f'<div class="section-title">📄 AI Content Briefs <span style="color:#60a5fa;margin-left:0.5rem;">{len(briefs)} pages to create</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Generated by <strong>Groq Llama 3.3 70B</strong> using RAG with real P1 competitor pages + LSI terms.<br><span style="color:#f87171;">🆕 NEW PAGE</span> = GAP &mdash; no Katrium page exists &#8594; create new page in <strong>English</strong> always.<br><span style="color:#60a5fa;">✏️ OPTIMIZE</span> = existing page &#8594; optimize title/H1/meta &#8594; <strong>language matches the existing page</strong> (Finnish/English).<br><strong>Action:</strong> Copy the slug &#8594; create/edit page in WordPress &#8594; use H2 structure as content outline &#8594; integrate LSI terms naturally.</div>', unsafe_allow_html=True)

        if briefs:
            p_colors = {'P1-CRITIQUE':('#f87171','p1'), 'P2-HAUTE':('#fbbf24','p2'), 'P3-MOYENNE':('#60a5fa','p3'), 'P4-BASSE':('#94a3b8','p4'),
                       'P1-CRITICAL':('#f87171','p1'), 'P2-HIGH':('#fbbf24','p2'), 'P3-MEDIUM':('#60a5fa','p3'), 'P4-LOW':('#94a3b8','p4')}
            for brief in briefs:
                prio = brief.get('priority','')
                color, cls = p_colors.get(prio, ('#94a3b8','p4'))
                intent = brief.get('intent','')
                lang_raw = brief.get('language','EN')
                lang = '🇫🇮' if 'FI' in str(lang_raw) else '🇬🇧'
                t_len = brief.get('title_len', len(brief.get('title_tag','')))
                m_len = brief.get('meta_len', len(brief.get('meta_description','')))
                t_ok = '✅' if 55 <= t_len <= 60 else '⚠️'
                m_ok = '✅' if 150 <= m_len <= 160 else '⚠️'

                with st.expander(f"{lang}  {prio}  &mdash;  {brief.get('query','').title()}  ·  {brief.get('impressions',0):,} impr/mo"):
                    is_gap_brief = brief.get('is_gap', True)
                    action_type  = brief.get('action_type', 'GAP_NEW_PAGE' if is_gap_brief else 'WINNER_OPTIMIZATION')
                    is_gap_brief = 'GAP' in str(action_type)
                    action_label = '🆕 NEW PAGE TO CREATE' if is_gap_brief else '✏️ EXISTING PAGE TO OPTIMIZE'
                    action_color = 'rgba(239,68,68,0.15)' if is_gap_brief else 'rgba(59,130,246,0.15)'
                    action_border= 'rgba(239,68,68,0.3)' if is_gap_brief else 'rgba(59,130,246,0.3)'
                    action_text  = '#f87171' if is_gap_brief else '#60a5fa'
                    page_katrium = brief.get('page_katrium', '')

                    c1, c2 = st.columns([3, 2])
                    with c1:
                        page_line = ''
                        if not is_gap_brief and page_katrium:
                            page_line = f'<div style="color:#94a3b8;font-size:0.8rem;margin-bottom:0.7rem;">Current page: <span style="color:#cbd5e1;font-family:monospace;">{page_katrium}</span></div>'
                        st.markdown(f"""
                        <div style="margin-bottom:0.9rem;">
                            <span style="background:{action_color};color:{action_text};border:1px solid {action_border};padding:0.25rem 0.7rem;border-radius:6px;font-size:0.74rem;font-weight:700;margin-right:0.4rem;">{action_label}</span>
                            <span class="tag {'tag-service' if intent=='SERVICE' else 'tag-info'}">{intent}</span>
                            <span class="tag {'tag-fi' if 'FI' in str(lang_raw) else 'tag-en'}">{lang} {'Finnish' if 'FI' in str(lang_raw) else 'English'}</span>
                            <span style="color:#94a3b8;font-size:0.8rem;">CPS: {brief.get('cps','')} · Position: {brief.get('position','')}</span>
                        </div>
                        {page_line}
                        <div style="background:#090d16;border-radius:10px;padding:1rem;margin-bottom:0.8rem;border:1px solid #1e293b;">
                            <div style="color:#64748b;font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.4rem;">Slug URL</div>
                            <div style="color:#60a5fa;font-family:monospace;font-size:0.88rem;">{brief.get('slug','')}</div>
                        </div>
                        <div style="background:#090d16;border-radius:10px;padding:1rem;margin-bottom:0.8rem;border:1px solid #1e293b;">
                            <div style="color:#64748b;font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.4rem;">{t_ok} Title Tag ({t_len} chars)</div>
                            <div style="color:#f8fafc;font-size:0.9rem;font-weight:600;">{brief.get('title_tag','')}</div>
                        </div>
                        <div style="background:#090d16;border-radius:10px;padding:1rem;margin-bottom:0.8rem;border:1px solid #1e293b;">
                            <div style="color:#64748b;font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.4rem;">H1 &mdash; Main Heading</div>
                            <div style="color:#f8fafc;font-size:0.92rem;font-weight:600;">{brief.get('h1','&mdash; generated in brief &mdash;')}</div>
                        </div>
                        <div style="background:#090d16;border-radius:10px;padding:1rem;margin-bottom:0.8rem;border:1px solid #1e293b;">
                            <div style="color:#64748b;font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.4rem;">{m_ok} Meta Description ({m_len} chars)</div>
                            <div style="color:#cbd5e1;font-size:0.86rem;line-height:1.55;">{brief.get('meta_description','')}</div>
                        </div>
                        <div style="display:flex;gap:1.2rem;font-size:0.85rem;flex-wrap:wrap;">
                            <div><span style="color:#64748b;">Target words:</span> <span style="color:#f8fafc;font-weight:600;">{brief.get('word_count_target','')}</span></div>
                            <div><span style="color:#64748b;">CTA:</span> <span style="color:#f8fafc;font-weight:600;">{brief.get('cta','')}</span></div>
                            <div><span style="color:#64748b;">Schema:</span> <span style="color:#f8fafc;font-weight:600;">{brief.get('schema','')}</span></div>
                        </div>
                        """, unsafe_allow_html=True)

                        kw_list = brief.get('keywords', [])
                        if isinstance(kw_list, list) and kw_list:
                            kw_pills = ' '.join([f'<span class="pill" style="background:rgba(245,158,11,0.12);color:#fbbf24;border:1px solid rgba(245,158,11,0.3);font-size:0.74rem;padding:0.25rem 0.75rem;">{k}</span>' for k in kw_list])
                            st.markdown(f'<div style="margin-top:0.9rem;"><span style="color:#64748b;font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;">🎯 Target Keywords</span><br><div style="margin-top:0.4rem;">{kw_pills}</div></div>', unsafe_allow_html=True)

                        lsi_list = brief.get('lsi_to_integrate',[])
                        if isinstance(lsi_list, list) and lsi_list:
                            pills = ' '.join([f'<span class="pill" style="background:rgba(59,130,246,0.12);color:#93c5fd;border:1px solid rgba(59,130,246,0.25);">{t}</span>' for t in lsi_list])
                            st.markdown(f'<div style="margin-top:0.9rem;"><span style="color:#64748b;font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;">LSI Terms to integrate</span><br><div style="margin-top:0.4rem;">{pills}</div></div>', unsafe_allow_html=True)

                    with c2:
                        h_struct = brief.get('h_structure',[])
                        if isinstance(h_struct, list) and h_struct:
                            st.markdown('<div style="color:#64748b;font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.6rem;">Content Structure</div>', unsafe_allow_html=True)
                            for item in h_struct[:8]:
                                if isinstance(item, dict):
                                    st.markdown(f'<div style="color:#f8fafc;font-weight:600;font-size:0.86rem;margin-bottom:0.25rem;">&#9656; {item.get("h2","")}</div>', unsafe_allow_html=True)
                                    for h3 in item.get('h3s',[])[:3]:
                                        st.markdown(f'<div style="color:#94a3b8;font-size:0.8rem;margin-left:1.1rem;margin-bottom:0.15rem;">&#8595; {h3}</div>', unsafe_allow_html=True)

                        internal_links = brief.get('internal_links_suggestion', [])
                        if isinstance(internal_links, list) and internal_links:
                            st.markdown('<div style="color:#64748b;font-size:0.72rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-top:1.1rem;margin-bottom:0.4rem;">🔗 Internal Links</div>', unsafe_allow_html=True)
                            for link in internal_links[:4]:
                                st.markdown(f'<div style="color:#60a5fa;font-size:0.8rem;font-family:monospace;margin-bottom:0.2rem;">&#8594; {link}</div>', unsafe_allow_html=True)

                    notes = brief.get('seo_notes','')
                    if notes:
                        st.markdown(f"""
                        <div style="background:rgba(34,197,94,0.08);border:1px solid rgba(34,197,94,0.25);
                                    border-radius:10px;padding:0.8rem 1.1rem;color:#4ade80;
                                    font-size:0.84rem;margin-top:0.9rem;line-height:1.55;">
                            💡 {notes}
                        </div>
                        """, unsafe_allow_html=True)
        else:
            st.markdown('<div style="color:#94a3b8;font-size:0.9rem;padding:1rem;">No content briefs generated &mdash; check that SerpApi returned results and GAPs were detected.</div>', unsafe_allow_html=True)

        title_recs = results.get('title_recommendations', [])
        if title_recs:
            st.markdown('<div class="section-title" style="margin-top:1.8rem;">✏️ Title & Meta Recommendations &mdash; Existing Pages</div>', unsafe_allow_html=True)
            st.markdown('<div class="section-sub">Optimized titles (55&ndash;60 chars) and meta descriptions (150&ndash;160 chars) for your current pages.</div>', unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(title_recs), use_container_width=True, hide_index=True)

    # -- TAB 6 &mdash; Competitors -------------------------------------------------
    with tab6:
        top5 = summary.get('top5_competitors', [])
        serp_credits = summary.get('serpapi_credits_used', 0)
        st.markdown(f'<div class="section-title">🌐 P1 Competitor Intelligence <span style="color:#60a5fa;margin-left:0.5rem;">{serp_credits} SerpApi credits used</span></div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">Top 5 domains appearing most often in <strong>Google P1</strong> across all Market Research cluster queries &mdash; detected via SerpApi.<br><strong>BERT Similarity</strong> = semantic distance between Katrium page and competitor URL (0=very different, 1=identical).<br><span style="color:#4ade80;">🟢 BON &ge;0.75</span> = good coverage · <span style="color:#fbbf24;">🟡 MOYEN &ge;0.55</span> = needs work · <span style="color:#f87171;">🔴 FAIBLE &lt;0.55</span> = rewrite needed.<br><strong>Action:</strong> For every 🔴 FAIBLE query &#8594; rewrite the Katrium page to match the structure and vocabulary of the P1 competitor shown.</div>', unsafe_allow_html=True)

        if top5:
            st.markdown(f"""
            <div style="background:rgba(59,130,246,0.08);border:1px solid rgba(59,130,246,0.2);
                        border-radius:12px;padding:1.1rem 1.3rem;margin-bottom:1.2rem;">
                <div style="color:#64748b;font-size:0.75rem;font-weight:700;text-transform:uppercase;letter-spacing:0.06em;margin-bottom:0.6rem;">Top 5 Competitors Detected This Month</div>
                <div style="display:flex;gap:0.7rem;flex-wrap:wrap;">
                    {"".join([f'<span class="pill" style="background:rgba(59,130,246,0.15);color:#93c5fd;border:1px solid rgba(59,130,246,0.3);font-size:0.84rem;padding:0.35rem 0.9rem;">{d}</span>' for d in top5])}
                </div>
            </div>
            """, unsafe_allow_html=True)

        comp_analysis = results.get('competitors_analysis', [])
        if comp_analysis:
            st.markdown('<div class="section-sub" style="margin-bottom:0.6rem;">Content metrics per competitor</div>', unsafe_allow_html=True)
            comp_df = pd.DataFrame(comp_analysis)
            display_cols = [c for c in ['name','domain','url','word_count','h2_count','h3_count','da'] if c in comp_df.columns]
            if display_cols:
                st.dataframe(comp_df[display_cols], use_container_width=True, hide_index=True)

        serp_sum = results.get('serp_summary', [])
        if serp_sum:
            st.markdown('<div class="section-title" style="margin-top:1.8rem;">BERT Similarity &mdash; Katrium vs P1 Google</div>', unsafe_allow_html=True)
            st.dataframe(pd.DataFrame(serp_sum), use_container_width=True, hide_index=True)

        main_df_data = results.get('main_df', [])
        if main_df_data:
            with st.expander("Full mapping: query &#8594; Katrium page &#8594; P1 competitor"):
                st.dataframe(pd.DataFrame(main_df_data), use_container_width=True, hide_index=True)

    # -- TAB 7 &mdash; Export ------------------------------------------------------
    with tab7:
        st.markdown('<div class="section-title">📥 Download Action Files</div>', unsafe_allow_html=True)
        st.markdown('<div class="section-sub">All files are UTF-8 encoded and ready to open in Excel or Google Sheets.</div>', unsafe_allow_html=True)

        st.markdown('<div style="height:0.8rem;"></div>', unsafe_allow_html=True)

        # Row 1 &mdash; Primary exports
        e1, e2, e3 = st.columns(3)
        with e1:
            st.markdown("""
            <div class="export-card">
                <div class="export-icon">📄</div>
                <div class="export-title">Content Briefs</div>
                <div class="export-desc">All AI-generated briefs with H2 structure, LSI terms, CTA, schema</div>
            </div>
            """, unsafe_allow_html=True)
            briefs = results.get('content_briefs', [])
            if briefs:
                export_b = []
                for b in briefs:
                    h_flat = ' | '.join([f"H2: {i.get('h2','')} &#8594; {', '.join(i.get('h3s',[]))}" for i in b.get('h_structure',[]) if isinstance(i,dict)])
                    lsi_flat = ', '.join(b.get('lsi_to_integrate',[])) if isinstance(b.get('lsi_to_integrate',[]),list) else ''
                    export_b.append({'Priority':b.get('priority',''),'Query':b.get('query',''),'Intent':b.get('intent',''),'CPS':b.get('cps',''),'Impressions':b.get('impressions',''),'Language':b.get('language',''),'Slug':b.get('slug',''),'Title_Tag':b.get('title_tag',''),'Title_Len':b.get('title_len',''),'Meta_Description':b.get('meta_description',''),'Meta_Len':b.get('meta_len',''),'Word_Count_Target':b.get('word_count_target',''),'H_Structure':h_flat,'LSI_Terms':lsi_flat,'CTA':b.get('cta',''),'Schema':b.get('schema',''),'SEO_Notes':b.get('seo_notes','')})
                st.download_button("📥 katrium_content_briefs.csv", pd.DataFrame(export_b).to_csv(index=False, encoding='utf-8-sig'), file_name="katrium_content_briefs.csv", mime="text/csv", type="primary", use_container_width=True)
            else:
                st.markdown('<div style="color:#64748b;font-size:0.82rem;text-align:center;padding:0.5rem;">No briefs available</div>', unsafe_allow_html=True)

        with e2:
            st.markdown("""
            <div class="export-card">
                <div class="export-icon">&#8618;️</div>
                <div class="export-title">Redirect Plan</div>
                <div class="export-desc">301 redirects to implement &mdash; source URL &#8594; winner URL by language</div>
            </div>
            """, unsafe_allow_html=True)
            redir = results.get('redirect_plan', [])
            if redir:
                st.download_button("📥 katrium_redirect_plan.csv", pd.DataFrame(redir).to_csv(index=False, encoding='utf-8-sig'), file_name="katrium_redirect_plan.csv", mime="text/csv", use_container_width=True)
            else:
                st.markdown('<div style="color:#64748b;font-size:0.82rem;text-align:center;padding:0.5rem;">No redirects available</div>', unsafe_allow_html=True)

        with e3:
            st.markdown("""
            <div class="export-card">
                <div class="export-icon">✏️</div>
                <div class="export-title">Title Recommendations</div>
                <div class="export-desc">Optimized title tags and meta descriptions for existing pages</div>
            </div>
            """, unsafe_allow_html=True)
            title_recs = results.get('title_recommendations', [])
            if title_recs:
                st.download_button("📥 katrium_title_recommendations.csv", pd.DataFrame(title_recs).to_csv(index=False, encoding='utf-8-sig'), file_name="katrium_title_recommendations.csv", mime="text/csv", use_container_width=True)
            else:
                st.markdown('<div style="color:#64748b;font-size:0.82rem;text-align:center;padding:0.5rem;">No recommendations available</div>', unsafe_allow_html=True)

        st.markdown('<div style="height:0.8rem;"></div>', unsafe_allow_html=True)

        # Row 2 &mdash; Secondary exports
        e4, e5, e6 = st.columns(3)
        with e4:
            opps = results.get('priority_opportunities', results.get('top_opportunities', []))
            if opps:
                st.download_button("📥 Priority opportunities CSV", pd.DataFrame(opps).to_csv(index=False, encoding='utf-8-sig'), file_name="katrium_opportunities.csv", mime="text/csv", use_container_width=True)
        with e5:
            lsi_export = results.get('export_lsi', results.get('lsi_semantic_gap', []))
            if lsi_export:
                st.download_button("📥 LSI terms CSV", pd.DataFrame(lsi_export).to_csv(index=False, encoding='utf-8-sig'), file_name="katrium_lsi_terms.csv", mime="text/csv", use_container_width=True)
        with e6:
            st.download_button("📥 Full results JSON", json.dumps(results, ensure_ascii=False, indent=2), file_name="katrium_full_results.json", mime="application/json", use_container_width=True)

        st.markdown("""
        <div style="background:rgba(34,197,94,0.08);border:1px solid rgba(34,197,94,0.25);
                    border-radius:12px;padding:1.1rem 1.3rem;margin-top:1.2rem;
                    color:#4ade80;font-size:0.86rem;line-height:1.6;">
            ✓ All files are ready. Open in Excel or Google Sheets &mdash; UTF-8 BOM encoded for correct display.
        </div>
        """, unsafe_allow_html=True)
