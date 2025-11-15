# SnowWatch - Snowflake Account Monitoring & Cost Governance
# Real-time visibility into credit usage, alerts, and resource optimization
# Built with Snowflake brand guidelines + advanced glassmorphism

import streamlit as st
import streamlit.components.v1 as components
from snowflake.snowpark.context import get_active_session
import pandas as pd
from datetime import datetime, timedelta
import altair as alt
import time

# Import Material Symbols font BEFORE set_page_config (critical for SiS)
st.markdown(
    '<link href="https://fonts.googleapis.com/icon?family=Material+Symbols+Outlined" rel="stylesheet">',
    unsafe_allow_html=True
)

# Page configuration
st.set_page_config(
    page_title="SnowWatch | Snowflake Account Monitor",
    page_icon="❄️",
    layout="wide",
    initial_sidebar_state="expanded"
)

# Get Snowpark session
session = get_active_session()

# Initialize session state for caching and refresh
if 'last_refresh' not in st.session_state:
    st.session_state.last_refresh = datetime.now()
if 'auto_refresh' not in st.session_state:
    st.session_state.auto_refresh = False
if 'refresh_interval' not in st.session_state:
    st.session_state.refresh_interval = 30

# Enhanced CSS with advanced glassmorphism
st.markdown("""
<style>
    /* Material Symbols Styling */
    .material-symbols-outlined {
        font-family: 'Material Symbols Outlined';
        font-weight: normal;
        font-style: normal;
        font-size: 24px;
        line-height: 1;
        letter-spacing: normal;
        text-transform: none;
        display: inline-block;
        white-space: nowrap;
        word-wrap: normal;
        direction: ltr;
        -webkit-font-smoothing: antialiased;
        vertical-align: middle;
    }
    
    /* Snowflake Brand Colors + Glass Effects */
    :root {
        --snowflake-blue: #29B5E8;
        --mid-blue: #11567F;
        --star-blue: #71D3DC;
        --valencia-orange: #FF9F36;
        --glass-white: rgba(255, 255, 255, 0.12);
        --glass-border: rgba(255, 255, 255, 0.18);
        --glass-shadow: rgba(31, 38, 135, 0.07);
    }
    
    /* Advanced Glassmorphism Background with Iridescence */
    .main {
        background: linear-gradient(135deg, 
            rgba(232, 244, 248, 0.9) 0%, 
            rgba(240, 248, 251, 0.95) 50%,
            rgba(225, 242, 250, 0.9) 100%);
        background-attachment: fixed;
    }
    
    .main::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background: radial-gradient(circle at 20% 50%, rgba(41, 181, 232, 0.05) 0%, transparent 50%),
                    radial-gradient(circle at 80% 80%, rgba(113, 211, 220, 0.05) 0%, transparent 50%);
        pointer-events: none;
        z-index: 0;
    }
    
    
    /* Enhanced Header with Iridescent Glow */
    .main-header {
        color: var(--snowflake-blue);
        font-family: 'Texta', 'Lato', sans-serif;
        font-weight: 900;
        font-size: 3.5rem;
        margin-bottom: 0.5rem;
        text-shadow: 0 0 20px rgba(41, 181, 232, 0.3),
                     0 2px 8px rgba(41, 181, 232, 0.2);
        letter-spacing: -1px;
        background: linear-gradient(135deg, #29B5E8 0%, #71D3DC 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        background-clip: text;
    }
    
    .sub-header {
        color: var(--mid-blue);
        font-family: 'Lato', sans-serif;
        font-size: 1.2rem;
        font-weight: 400;
        margin-bottom: 2rem;
        opacity: 0.85;
    }
    
    /* Ultra-Glass Cards with Iridescence */
    .glass-card {
        background: linear-gradient(135deg, 
            rgba(255, 255, 255, 0.8) 0%,
            rgba(255, 255, 255, 0.6) 100%);
        backdrop-filter: blur(30px) saturate(200%);
        -webkit-backdrop-filter: blur(30px) saturate(200%);
        border-radius: 20px;
        border: 1.5px solid rgba(255, 255, 255, 0.5);
        padding: 28px;
        box-shadow: 0 8px 32px rgba(31, 38, 135, 0.08),
                    inset 0 1px 0 rgba(255, 255, 255, 0.6);
        transition: all 0.4s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    
    .glass-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 1px;
        background: linear-gradient(90deg, 
            transparent 0%, 
            rgba(41, 181, 232, 0.4) 50%, 
            transparent 100%);
    }
    
    .glass-card:hover {
        transform: translateY(-6px) scale(1.01);
        box-shadow: 0 16px 48px rgba(31, 38, 135, 0.12),
                    inset 0 1px 0 rgba(255, 255, 255, 0.8);
        border-color: rgba(41, 181, 232, 0.3);
    }
    
    /* Enhanced Metrics with Glass Effect */
    [data-testid="stMetricValue"] {
        color: var(--snowflake-blue);
        font-weight: 800;
        font-size: 2.2rem !important;
        text-shadow: 0 2px 8px rgba(41, 181, 232, 0.15);
        background: linear-gradient(135deg, #29B5E8 0%, #71D3DC 100%);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    [data-testid="stMetricLabel"] {
        color: var(--mid-blue);
        font-weight: 600;
        font-size: 0.9rem !important;
        text-transform: uppercase;
        letter-spacing: 1px;
        opacity: 0.9;
    }
    
    div[data-testid="metric-container"] {
        background: linear-gradient(135deg, 
            rgba(255, 255, 255, 0.7) 0%,
            rgba(255, 255, 255, 0.5) 100%);
        backdrop-filter: blur(15px) saturate(180%);
        border-radius: 16px;
        padding: 20px;
        border: 1px solid rgba(255, 255, 255, 0.5);
        box-shadow: 0 4px 16px rgba(31, 38, 135, 0.06);
        transition: all 0.3s ease;
    }
    
    div[data-testid="metric-container"]:hover {
        background: linear-gradient(135deg, 
            rgba(255, 255, 255, 0.85) 0%,
            rgba(255, 255, 255, 0.65) 100%);
        transform: translateY(-3px);
        box-shadow: 0 8px 28px rgba(31, 38, 135, 0.10);
    }
    
    /* Ultra-Premium Sidebar */
    section[data-testid="stSidebar"] {
        background: linear-gradient(180deg, 
            rgba(255, 255, 255, 0.95) 0%, 
            rgba(240, 248, 251, 0.98) 50%,
            rgba(255, 255, 255, 0.95) 100%);
        backdrop-filter: blur(50px) saturate(200%);
        border-right: 1.5px solid rgba(41, 181, 232, 0.15);
        box-shadow: 4px 0 24px rgba(31, 38, 135, 0.05);
    }
    
    section[data-testid="stSidebar"] > div {
        background: transparent;
    }
    
    /* Premium Buttons with Glass Effect */
    .stButton button {
        border-radius: 14px;
        font-family: 'Texta', 'Lato', sans-serif;
        font-weight: 700;
        text-transform: uppercase;
        letter-spacing: 0.8px;
        padding: 14px 28px;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        background: linear-gradient(135deg, 
            var(--snowflake-blue) 0%, 
            var(--star-blue) 100%);
        border: none;
        box-shadow: 0 6px 20px rgba(41, 181, 232, 0.35),
                    inset 0 1px 0 rgba(255, 255, 255, 0.3);
        position: relative;
        overflow: hidden;
    }
    
    .stButton button::before {
        content: '';
        position: absolute;
        top: 0;
        left: -100%;
        width: 100%;
        height: 100%;
        background: linear-gradient(90deg, 
            transparent 0%, 
            rgba(255, 255, 255, 0.3) 50%, 
            transparent 100%);
        transition: left 0.5s;
    }
    
    .stButton button:hover::before {
        left: 100%;
    }
    
    .stButton button:hover {
        transform: translateY(-3px) scale(1.02);
        box-shadow: 0 10px 30px rgba(41, 181, 232, 0.45),
                    inset 0 1px 0 rgba(255, 255, 255, 0.4);
    }
    
    .stButton button:active {
        transform: translateY(-1px) scale(0.99);
    }
    
    /* Glass Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 10px;
        background: linear-gradient(135deg, 
            rgba(255, 255, 255, 0.7) 0%,
            rgba(255, 255, 255, 0.5) 100%);
        backdrop-filter: blur(15px) saturate(180%);
        border-radius: 16px;
        padding: 10px;
        border: 1px solid rgba(255, 255, 255, 0.4);
        box-shadow: 0 4px 16px rgba(31, 38, 135, 0.06);
    }
    
    .stTabs [data-baseweb="tab"] {
        border-radius: 10px;
        padding: 14px 28px;
        font-weight: 600;
        font-size: 0.95rem;
        transition: all 0.3s ease;
        color: var(--mid-blue);
        letter-spacing: 0.5px;
    }
    
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, 
            var(--snowflake-blue) 0%, 
            var(--star-blue) 100%);
        color: white !important;
        box-shadow: 0 6px 16px rgba(41, 181, 232, 0.35),
                    inset 0 1px 0 rgba(255, 255, 255, 0.3);
    }
    
    /* Enhanced DataFrames */
    .stDataFrame {
        border-radius: 16px;
        overflow: hidden;
        box-shadow: 0 4px 20px rgba(31, 38, 135, 0.08);
        border: 1px solid rgba(255, 255, 255, 0.5);
    }
    
    /* Glass Alert Boxes */
    .stAlert {
        background: linear-gradient(135deg, 
            rgba(255, 255, 255, 0.8) 0%,
            rgba(255, 255, 255, 0.6) 100%);
        backdrop-filter: blur(15px);
        border-radius: 14px;
        border: 1px solid rgba(255, 255, 255, 0.5);
        box-shadow: 0 4px 16px rgba(31, 38, 135, 0.06);
    }
    
    /* Glass Input Fields */
    .stTextInput input, .stNumberInput input, .stSelectbox select {
        background: rgba(255, 255, 255, 0.7) !important;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.5) !important;
        border-radius: 12px !important;
        transition: all 0.3s ease;
    }
    
    .stTextInput input:focus, .stNumberInput input:focus, .stSelectbox select:focus {
        border-color: var(--snowflake-blue) !important;
        box-shadow: 0 0 0 3px rgba(41, 181, 232, 0.1) !important;
    }
    
    /* Slider Enhancement */
    .stSlider {
        padding: 10px 0;
    }
    
    /* Divider with Iridescence */
    hr {
        margin: 2.5rem 0;
        border: none;
        height: 2px;
        background: linear-gradient(90deg, 
            transparent 0%, 
            rgba(41, 181, 232, 0.15) 25%,
            rgba(113, 211, 220, 0.25) 50%,
            rgba(41, 181, 232, 0.15) 75%,
            transparent 100%);
    }
    
    /* Expander Glass Effect */
    .streamlit-expanderHeader {
        background: linear-gradient(135deg, 
            rgba(255, 255, 255, 0.7) 0%,
            rgba(255, 255, 255, 0.5) 100%);
        backdrop-filter: blur(12px);
        border-radius: 12px;
        border: 1px solid rgba(255, 255, 255, 0.4);
        font-weight: 600;
        color: var(--mid-blue);
        transition: all 0.3s ease;
    }
    
    .streamlit-expanderHeader:hover {
        background: linear-gradient(135deg, 
            rgba(255, 255, 255, 0.85) 0%,
            rgba(255, 255, 255, 0.65) 100%);
        border-color: rgba(41, 181, 232, 0.3);
    }
    
    /* Tooltip Enhancement */
    [data-testid="stTooltipIcon"] {
        color: var(--snowflake-blue);
        opacity: 0.7;
    }
    
    /* Custom Status Pills */
    .status-pill {
        display: inline-block;
        padding: 6px 14px;
        border-radius: 20px;
        font-size: 0.85rem;
        font-weight: 600;
        backdrop-filter: blur(10px);
        border: 1px solid rgba(255, 255, 255, 0.4);
    }
    
    .status-active {
        background: linear-gradient(135deg, rgba(76, 175, 80, 0.7), rgba(76, 175, 80, 0.5));
        color: #1B5E20;
    }
    
    .status-idle {
        background: linear-gradient(135deg, rgba(158, 158, 158, 0.7), rgba(158, 158, 158, 0.5));
        color: #424242;
    }
    
    .status-critical {
        background: linear-gradient(135deg, rgba(244, 67, 54, 0.7), rgba(244, 67, 54, 0.5));
        color: #B71C1C;
    }
    
    /* Enhanced Progress Bar */
    .quota-progress-container {
        position: relative;
        width: 100%;
        height: 50px;
        background: rgba(255, 255, 255, 0.3);
        border-radius: 25px;
        overflow: hidden;
        border: 2px solid rgba(255, 255, 255, 0.5);
        box-shadow: inset 0 2px 8px rgba(0, 0, 0, 0.1);
        margin: 20px 0;
    }
    
    .quota-progress-bar {
        height: 100%;
        transition: width 0.5s ease, background 0.3s ease;
        display: flex;
        align-items: center;
        justify-content: flex-end;
        padding-right: 20px;
        font-weight: bold;
        font-size: 1.1rem;
        color: white;
        text-shadow: 0 2px 4px rgba(0, 0, 0, 0.3);
    }
    
    .quota-marker {
        position: absolute;
        top: 0;
        bottom: 0;
        width: 3px;
        background: rgba(255, 255, 255, 0.8);
        box-shadow: 0 0 10px rgba(255, 255, 255, 0.5);
        z-index: 2;
    }
    
    .quota-label {
        position: absolute;
        top: -30px;
        font-size: 0.8rem;
        font-weight: 600;
        color: var(--mid-blue);
        transform: translateX(-50%);
        background: rgba(255, 255, 255, 0.9);
        padding: 2px 8px;
        border-radius: 4px;
    }
    
    /* Trending Indicator */
    .trend-indicator {
        display: inline-flex;
        align-items: center;
        gap: 4px;
        padding: 6px 12px;
        border-radius: 12px;
        font-size: 0.9rem;
        font-weight: 600;
        margin-top: 4px;
    }
    
    .trend-up {
        background: rgba(183, 28, 28, 0.15);
        color: #B71C1C;
        border: 1px solid rgba(183, 28, 28, 0.3);
    }
    
    .trend-down {
        background: rgba(46, 125, 50, 0.15);
        color: #2E7D32;
        border: 1px solid rgba(46, 125, 50, 0.3);
    }
    
    .trend-stable {
        background: rgba(245, 124, 0, 0.15);
        color: #F57C00;
        border: 1px solid rgba(245, 124, 0, 0.3);
    }
</style>
""", unsafe_allow_html=True)

# Helper function to format timestamps
def format_timestamp(dt):
    """Format datetime for display"""
    if pd.isna(dt):
        return "N/A"
    return dt.strftime("%Y-%m-%d %H:%M:%S")

# Helper function to get progress bar color
def get_progress_color(percentage):
    """Return color based on usage percentage"""
    if percentage < 50:
        return "#4ECDC4"  # Green
    elif percentage < 80:
        return "#FFE66D"  # Yellow
    else:
        return "#FF6B6B"  # Red

# Helper function to calculate hourly trend
@st.cache_data(ttl=60)
def calculate_hourly_trend():
    """Calculate hour-over-hour trend"""
    try:
        trend_data = session.sql("""
            WITH hourly_usage AS (
                SELECT 
                    DATE_TRUNC('HOUR', start_time) as usage_hour,
                    SUM(credits_used) as credits
                FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
                WHERE start_time >= DATEADD(HOUR, -3, CURRENT_TIMESTAMP())
                GROUP BY 1
                ORDER BY 1 DESC
                LIMIT 3
            )
            SELECT 
                credits,
                LAG(credits, 1) OVER (ORDER BY usage_hour DESC) as prev_hour_credits
            FROM hourly_usage
            ORDER BY usage_hour DESC
            LIMIT 1
        """).collect()
        
        if trend_data and len(trend_data) > 0:
            current = float(trend_data[0]['CREDITS']) if trend_data[0]['CREDITS'] else 0
            previous = float(trend_data[0]['PREV_HOUR_CREDITS']) if trend_data[0]['PREV_HOUR_CREDITS'] else current
            
            if previous == 0:
                return "stable", 0
            
            pct_change = ((current - previous) / previous) * 100
            
            if abs(pct_change) < 5:
                return "stable", pct_change
            elif pct_change > 0:
                return "up", pct_change
            else:
                return "down", pct_change
        return "stable", 0
    except Exception as e:
        return "stable", 0

# App header with icon
st.markdown('''
<div class="main-header">
    <span class="material-symbols-outlined" style="font-size: 3rem; vertical-align: middle;">cloud</span> 
    SnowWatch
</div>
''', unsafe_allow_html=True)
st.markdown(
    '<div class="sub-header">Real-time monitoring and cost governance for your Snowflake Data Cloud</div>',
    unsafe_allow_html=True
)

# ==================================================
# SIDEBAR - Enhanced Configuration & Controls
# ==================================================
st.sidebar.markdown("### ⚙️ Configuration")

# Auto-refresh checkbox (toggle not supported in SiS)
auto_refresh = st.sidebar.checkbox(
    "Auto-Refresh",
    value=st.session_state.auto_refresh,
    help="Automatically refresh data at specified interval"
)
st.session_state.auto_refresh = auto_refresh

if auto_refresh:
    refresh_interval = st.sidebar.slider(
        "Refresh Interval (seconds)",
        min_value=10,
        max_value=300,
        value=st.session_state.refresh_interval,
        step=10,
        help="How often to refresh data automatically"
    )
    st.session_state.refresh_interval = refresh_interval

# Manual refresh button
if st.sidebar.button("🔄 Refresh Data", use_container_width=True):
    st.session_state.last_refresh = datetime.now()
    st.cache_data.clear()
    time.sleep(0.5)
    st.experimental_rerun()

st.sidebar.caption(f"Last updated: {st.session_state.last_refresh.strftime('%H:%M:%S')}")

st.sidebar.markdown("---")

# Grace period adjustment
grace_period = st.sidebar.slider(
    "Auto-Suspend Grace Period (min)",
    min_value=5,
    max_value=60,
    value=30,
    step=5,
    help="Grace period before suspending warehouses after critical alert"
)

# Daily credit quota editor
st.sidebar.markdown("### 💰 Credit Quota Settings")

# Get current quota from resource monitor
try:
    session.sql("SHOW RESOURCE MONITORS").collect()
    rm_data = session.sql("""
        SELECT "credit_quota"
        FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
        WHERE "name" = 'DAILY_CREDIT_LIMIT'
    """).to_pandas()
    
    default_quota = float(rm_data['credit_quota'].iloc[0]) if not rm_data.empty and rm_data['credit_quota'].iloc[0] else 50
except:
    default_quota = 50

current_quota = st.sidebar.number_input(
    "Daily Credit Quota",
    min_value=10,
    max_value=10000,
    value=int(default_quota),
    step=10,
    help="Set your daily credit limit"
)

if st.sidebar.button("📊 Update Quota", key="update_quota"):
    with st.spinner("Updating quota..."):
        try:
            session.sql(f"""
                ALTER RESOURCE MONITOR DAILY_CREDIT_LIMIT SET CREDIT_QUOTA = {current_quota}
            """).collect()
            st.sidebar.success(f"✅ Quota updated to {current_quota} credits")
            time.sleep(1)
            st.experimental_rerun()
        except Exception as e:
            st.sidebar.error(f"Error: {e}")

# Aggregation window selector
st.sidebar.markdown("### 📊 Analysis Window")
aggregation_window = st.sidebar.selectbox(
    "Time Aggregation",
    ["Hourly", "Daily", "Weekly"],
    index=1,
    help="Choose how to aggregate usage data"
)

# Manual controls section
st.sidebar.markdown("---")
st.sidebar.markdown("### 🎛️ Manual Controls")

col1, col2 = st.sidebar.columns(2)
with col1:
    if st.button("🚨 ALERT", use_container_width=True, help="Log critical alert"):
        with st.spinner("Logging alert..."):
            try:
                session.sql("""
                    CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.LOG_CRITICAL_ALERT('Manual alert from SnowWatch')
                """).collect()
                st.sidebar.success("✅ Alert logged")
            except Exception as e:
                st.sidebar.error(f"Error: {e}")

with col2:
    if st.button("🧹 CLEAR", use_container_width=True, help="Clear all alerts"):
        with st.spinner("Clearing alerts..."):
            try:
                session.sql("""
                    CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.CLEAR_ALERTS()
                """).collect()
                st.sidebar.success("✅ Cleared")
            except Exception as e:
                st.sidebar.error(f"Error: {e}")

if st.sidebar.button("🔍 CHECK NOW", use_container_width=True, help="Run auto-suspend check"):
    with st.spinner("Running check..."):
        try:
            result = session.sql(f"""
                CALL ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_ON_OVERRUN({grace_period})
            """).collect()
            st.sidebar.info(result[0][0])
        except Exception as e:
            st.sidebar.error(f"Error: {e}")

st.sidebar.markdown("---")

# Task control
st.sidebar.markdown("### 🤖 Automation Status")
try:
    session.sql("SHOW TASKS IN SCHEMA ACCOUNT_GOVERNANCE.COST_CONTROLS").collect()
    task_status = session.sql("""
        SELECT "state" 
        FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
        WHERE "name" = 'AUTO_SUSPEND_CHECKER_TASK'
    """).collect()
    
    current_task_state = task_status[0]['state'] if task_status else 'unknown'
except:
    current_task_state = 'unknown'

st.sidebar.write(f"**Task State:** `{current_task_state.upper()}`")

if current_task_state == 'suspended':
    if st.sidebar.button("▶️ ENABLE", use_container_width=True, type="primary"):
        try:
            session.sql("""
                ALTER TASK ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_CHECKER_TASK RESUME
            """).collect()
            st.sidebar.success("✅ Enabled")
            time.sleep(1)
            st.experimental_rerun()
        except Exception as e:
            st.sidebar.error(f"Error: {e}")
elif current_task_state == 'started':
    if st.sidebar.button("⏸️ DISABLE", use_container_width=True):
        try:
            session.sql("""
                ALTER TASK ACCOUNT_GOVERNANCE.COST_CONTROLS.AUTO_SUSPEND_CHECKER_TASK SUSPEND
            """).collect()
            st.sidebar.success("✅ Disabled")
            time.sleep(1)
            st.experimental_rerun()
        except Exception as e:
            st.sidebar.error(f"Error: {e}")

st.sidebar.markdown("---")
st.sidebar.caption("💡 **Tip:** Enable automation to continuously monitor and optimize costs")

# ==================================================
# MAIN TABS
# ==================================================
tab1, tab2, tab3, tab4 = st.tabs([
    "📊 Dashboard",
    "💳 Credits",
    "🏭 Warehouses",
    "💡 Insights"
])

# ==================================================
# TAB 1: ENHANCED DASHBOARD
# ==================================================
with tab1:
    st.markdown('''
    <h2><span class="material-symbols-outlined" style="vertical-align: middle; font-size: 2rem;">monitoring</span> Account Health Dashboard</h2>
    ''', unsafe_allow_html=True)
    
    # Resource Monitor Status
    try:
        session.sql("SHOW RESOURCE MONITORS").collect()
        rm_data = session.sql("""
            SELECT 
                "name",
                "credit_quota",
                "frequency",
                "start_time"
            FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
            WHERE "name" = 'DAILY_CREDIT_LIMIT'
        """).to_pandas()
        
        if not rm_data.empty:
            quota = float(rm_data['credit_quota'].iloc[0]) if rm_data['credit_quota'].iloc[0] else 0
            
            # Get today's usage
            today_usage = session.sql("""
                SELECT COALESCE(SUM(credits_used), 0) as total_credits
                FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
                WHERE start_time::date = CURRENT_DATE()
            """).collect()
            
            credits_today = float(today_usage[0]['TOTAL_CREDITS']) if today_usage else 0
            pct_used = (credits_today / quota * 100) if quota > 0 else 0
            credits_remaining = max(0, quota - credits_today)
            
            # Threshold indicators with visual guides
            
            # Calculate hourly trend
            trend_direction, trend_pct = calculate_hourly_trend()
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown("#### 📊 Daily Credit Quota")
                st.markdown(f"<h3 style='color: var(--snowflake-blue); margin: 0;'>{quota:.0f} cr</h3>", unsafe_allow_html=True)
                st.caption("Total allocated credits for today")
            
            with col2:
                trend_icon = "↑" if trend_direction == "up" else "↓" if trend_direction == "down" else "→"
                trend_class = f"trend-{trend_direction}"
                st.markdown("#### 💳 Today\'s Usage")
                st.markdown(f"""
                <h3 style='color: var(--valencia-orange); margin: 0;'>{credits_today:.1f} cr</h3>
                <div class='trend-indicator {trend_class}'>
                    {trend_icon} {abs(trend_pct):.1f}% vs last hour
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                st.markdown("#### 🎯 Remaining")
                st.markdown(f"<h3 style='color: var(--star-blue); margin: 0;'>{credits_remaining:.1f} cr</h3>", unsafe_allow_html=True)
                st.caption(f"{100-pct_used:.1f}% of quota available")
            
            with col4:
                alert_color = "#B71C1C" if pct_used >= 100 else "#F57C00" if pct_used >= 80 else "#2E7D32"
                alert_status = "CRITICAL" if pct_used >= 100 else "WARNING" if pct_used >= 80 else "NORMAL"
                st.markdown("#### 🚦 Alert Status")
                st.markdown(f"<h3 style='color: {alert_color}; margin: 0;'>{alert_status}</h3>", unsafe_allow_html=True)
                st.caption(f"{pct_used:.1f}% of quota used")
            
            st.markdown("---")
            
            # Enhanced Interactive Progress Bar
            st.markdown("### 📈 Credit Quota Progress")
            
            progress_color = get_progress_color(pct_used)
            
            progress_html = f"""
            <div class="quota-progress-container">
                <div class="quota-marker" style="left: 50%;">
                    <div class="quota-label">50%</div>
                </div>
                <div class="quota-marker" style="left: 80%;">
                    <div class="quota-label">80%</div>
                </div>
                <div class="quota-progress-bar" style="width: {min(pct_used, 100)}%; background: {progress_color};">
                    {pct_used:.1f}%
                </div>
            </div>
            <div style="display: flex; justify-content: space-between; margin-top: 8px; font-size: 0.85rem; color: var(--mid-blue);">
                <span>0 credits</span>
                <span>{quota:.0f} credits (100%)</span>
            </div>
            """
            st.markdown(progress_html, unsafe_allow_html=True)
            
            progress_html = f"""
            <div style="
                width: 100%;
                height: 40px;
                background: linear-gradient(135deg, rgba(255,255,255,0.7), rgba(255,255,255,0.5));
                border-radius: 20px;
                border: 1px solid rgba(255,255,255,0.5);
                overflow: hidden;
                position: relative;
                backdrop-filter: blur(10px);
            ">
                <div style="
                    width: {min(pct_used, 100)}%;
                    height: 100%;
                    background: linear-gradient(90deg, 
                        {'#4CAF50' if pct_used < 50 else '#FF9F36' if pct_used < 80 else '#F44336'} 0%,
                        {'#66BB6A' if pct_used < 50 else '#FFB74D' if pct_used < 80 else '#EF5350'} 100%);
                    transition: width 0.3s ease;
                    display: flex;
                    align-items: center;
                    justify-content: center;
                    color: white;
                    font-weight: 600;
                    font-size: 0.9rem;
                ">
                    {pct_used:.1f}%
                </div>
                <div style="
                    position: absolute;
                    top: 0;
                    left: 80%;
                    width: 2px;
                    height: 100%;
                    background: rgba(255,255,255,0.5);
                    box-shadow: 0 0 10px rgba(255,159,54,0.5);
                "></div>
                <div style="
                    position: absolute;
                    top: -25px;
                    left: 80%;
                    transform: translateX(-50%);
                    font-size: 0.75rem;
                    color: #FF9F36;
                    font-weight: 600;
                ">NOTIFY</div>
            </div>
            """
            st.markdown(progress_html, unsafe_allow_html=True)
            
    except Exception as e:
        st.error(f"Error fetching resource monitor: {str(e)}")
    
    st.markdown("---")
    
    # Alert & Warehouse Status Side by Side
    col1, col2 = st.columns(2)
    
    with col1:
        st.markdown('<h4><span class="material-symbols-outlined" style="vertical-align: middle;">notifications</span> Alert Status (24h)</h4>', unsafe_allow_html=True)
        try:
            alerts = session.sql("""
                SELECT 
                    alert_level,
                    COUNT(*) as count,
                    MAX(alert_timestamp) as last_alert
                FROM ACCOUNT_GOVERNANCE.COST_CONTROLS.RESOURCE_MONITOR_ALERTS
                WHERE alert_timestamp >= DATEADD(HOUR, -24, CURRENT_TIMESTAMP())
                GROUP BY alert_level
                ORDER BY 
                    CASE alert_level 
                        WHEN 'CRITICAL' THEN 1 
                        WHEN 'WARNING' THEN 2 
                        ELSE 3 
                    END
            """).to_pandas()
            
            if not alerts.empty:
                for _, row in alerts.iterrows():
                    level = row['ALERT_LEVEL']
                    count = row['COUNT']
                    
                    if level == 'CRITICAL':
                        st.metric(f"🔴 Critical", count)
                    elif level == 'WARNING':
                        st.metric(f"⚠️ Warning", count)
                    else:
                        st.metric(f"ℹ️ Info", count)
            else:
                st.success(f"✅ All Clear")
        except Exception as e:
            st.info("No alerts logged")
    
    with col2:
        st.markdown('<h4><span class="material-symbols-outlined" style="vertical-align: middle;">factory</span> Warehouse State</h4>', unsafe_allow_html=True)
        try:
            session.sql("SHOW WAREHOUSES").collect()
            wh_summary = session.sql("""
                SELECT 
                    "state",
                    COUNT(*) as count
                FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
                GROUP BY "state"
            """).to_pandas()
            
            if not wh_summary.empty:
                for _, row in wh_summary.iterrows():
                    state = row['state']
                    count = row['COUNT']
                    
                    if state == 'STARTED':
                        st.metric(f"▶️ Active", count)
                    elif state == 'SUSPENDED':
                        st.metric(f"⏸️ Idle", count)
                    elif state == 'RESUMING':
                        st.metric(f"🔄 Starting", count)
            else:
                st.info("No warehouses found")
        except Exception as e:
            st.error(f"Error: {e}")
    
    st.markdown("---")
    
    # Enhanced Quick Statistics
    st.markdown('''<h3><span class="material-symbols-outlined" style="vertical-align: middle;">bar_chart</span> Quick Statistics</h3>''', unsafe_allow_html=True)
    
    # Time window selector
    stat_window = st.selectbox(
        "Analysis Period",
        ["Last 24 Hours", "Last 7 Days", "Last 30 Days", "Last 90 Days"],
        index=1,
        key="stat_window"
    )
    
    days_map = {
        "Last 24 Hours": 1,
        "Last 7 Days": 7,
        "Last 30 Days": 30,
        "Last 90 Days": 90
    }
    days_back = days_map[stat_window]
    
    # Quick stats for the period
    try:
        period_stats = session.sql(f"""
            SELECT 
                COALESCE(SUM(credits_used), 0) as total_credits,
                COUNT(DISTINCT warehouse_name) as unique_warehouses,
                COUNT(*) as total_queries
            FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
            WHERE start_time >= DATEADD(DAY, -{days_back}, CURRENT_TIMESTAMP())
        """).collect()[0]
        
        period_credits = float(period_stats['TOTAL_CREDITS'])
        daily_avg = period_credits / days_back
        monthly_proj = daily_avg * 30 * 4.0  # Business Critical pricing
        
        col1, col2, col3, col4 = st.columns(4)
        with col1:
            st.metric(f"{days_back}-Day Total", f"{period_credits:.0f} cr")
        with col2:
            st.metric("Daily Average", f"{daily_avg:.1f} cr")
        with col3:
            st.metric("Active Warehouses", period_stats['UNIQUE_WAREHOUSES'])
        with col4:
            st.metric("Monthly Projection", f"${monthly_proj:,.0f}")
    except Exception as e:
        st.error(f"Error loading statistics: {e}")

# ==================================================
# TAB 2: CREDITS TAB
# ==================================================
with tab2:
    st.markdown('''
    <h2><span class="material-symbols-outlined" style="vertical-align: middle; font-size: 2rem;">credit_card</span> Credit Usage Analysis</h2>
    ''', unsafe_allow_html=True)
    
    # Time period selector
    col1, col2 = st.columns([3, 1])
    with col1:
        analysis_period = st.selectbox(
            "Analysis Period",
            ["Last 7 Days", "Last 30 Days", "Last 90 Days"],
            index=1,
            key="credit_period"
        )
    with col2:
        if st.button("🔄 Refresh Data", key="refresh_credits"):
            st.experimental_rerun()
            time.sleep(1)
    
    period_days = {"Last 7 Days": 7, "Last 30 Days": 30, "Last 90 Days": 90}[analysis_period]
    
    try:
        with st.spinner("Loading credit analysis..."):
            # Get credit usage by warehouse
            credit_by_wh = session.sql(f"""
                SELECT 
                    warehouse_name,
                    SUM(credits_used) as total_credits,
                    COUNT(*) as query_count,
                    AVG(credits_used) as avg_per_query
                FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
                WHERE start_time >= DATEADD(DAY, -{period_days}, CURRENT_TIMESTAMP())
                GROUP BY warehouse_name
                ORDER BY total_credits DESC
            """).to_pandas()
            
            if not credit_by_wh.empty:
                # Summary metrics
                total_credits = credit_by_wh['TOTAL_CREDITS'].sum()
                daily_avg = total_credits / period_days
                cost_per_day = daily_avg * 4.0  # Business Critical pricing
                
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Credits", f"{total_credits:.1f} cr")
                with col2:
                    st.metric("Daily Average", f"{daily_avg:.1f} cr/day")
                with col3:
                    st.metric("Estimated Cost", f"${cost_per_day * period_days:,.0f}")
                with col4:
                    st.metric("Active Warehouses", len(credit_by_wh))
                
                st.markdown("---")
                
                # Top consumers chart
                st.markdown("### 🏆 Top Credit Consumers")
                top_10 = credit_by_wh.head(10)
                
                chart = alt.Chart(top_10).mark_bar().encode(
                    x=alt.X('TOTAL_CREDITS:Q', title='Credits Used'),
                    y=alt.Y('WAREHOUSE_NAME:N', title='Warehouse', sort='-x'),
                    color=alt.Color('TOTAL_CREDITS:Q', 
                                  scale=alt.Scale(scheme='blues'),
                                  legend=None),
                    tooltip=[
                        alt.Tooltip('WAREHOUSE_NAME:N', title='Warehouse'),
                        alt.Tooltip('TOTAL_CREDITS:Q', title='Total Credits', format='.2f'),
                        alt.Tooltip('QUERY_COUNT:Q', title='Queries', format=','),
                        alt.Tooltip('AVG_PER_QUERY:Q', title='Avg/Query', format='.4f')
                    ]
                ).properties(height=400)
                
                st.altair_chart(chart, use_container_width=True)
                
                # Detailed table
                st.markdown("### 📊 Detailed Breakdown")
                credit_by_wh['COST_ESTIMATE'] = credit_by_wh['TOTAL_CREDITS'] * 4.0
                st.dataframe(
                    credit_by_wh.style.format({
                        'TOTAL_CREDITS': '{:.2f}',
                        'AVG_PER_QUERY': '{:.4f}',
                        'COST_ESTIMATE': '${:,.2f}'
                    }),
                    use_container_width=True
                )
                
                # Time series chart
                st.markdown("### 📈 Credit Usage Trend")
                time_series = session.sql(f"""
                    SELECT 
                        DATE_TRUNC('DAY', start_time) as usage_date,
                        SUM(credits_used) as daily_credits
                    FROM SNOWFLAKE.ACCOUNT_USAGE.WAREHOUSE_METERING_HISTORY
                    WHERE start_time >= DATEADD(DAY, -{period_days}, CURRENT_TIMESTAMP())
                    GROUP BY 1
                    ORDER BY 1
                """).to_pandas()
                
                if not time_series.empty:
                    trend_chart = alt.Chart(time_series).mark_area(
                        line={'color': '#29B5E8'},
                        color=alt.Gradient(
                            gradient='linear',
                            stops=[
                                alt.GradientStop(color='#29B5E8', offset=0),
                                alt.GradientStop(color='#71D3DC', offset=1)
                            ],
                            x1=0, x2=0, y1=1, y2=0
                        )
                    ).encode(
                        x=alt.X('USAGE_DATE:T', title='Date'),
                        y=alt.Y('DAILY_CREDITS:Q', title='Credits Used'),
                        tooltip=[
                            alt.Tooltip('USAGE_DATE:T', title='Date'),
                            alt.Tooltip('DAILY_CREDITS:Q', title='Credits', format='.2f')
                        ]
                    ).properties(height=300)
                    
                    st.altair_chart(trend_chart, use_container_width=True)
            else:
                st.info(f"No credit usage data found for the selected period ({analysis_period})")
                
    except Exception as e:
        st.error(f"Error loading credit analysis: {e}")

# ==================================================
# TAB 3: WAREHOUSES TAB
# ==================================================
with tab3:
    st.markdown('''
    <h2><span class="material-symbols-outlined" style="vertical-align: middle; font-size: 2rem;">warehouse</span> Warehouse Management</h2>
    ''', unsafe_allow_html=True)
    
    # Search and filter controls
    col1, col2, col3 = st.columns([2, 2, 1])
    with col1:
        search_term = st.text_input("🔍 Search Warehouses", placeholder="Enter warehouse name...", key="wh_search")
    with col2:
        idle_filter = st.selectbox(
            "Filter by Idle Time",
            ["All", "Used Today", "Idle > 2 Weeks", "Idle > 1 Month", "Idle > 3 Months"],
            key="idle_filter"
        )
    with col3:
        if st.button("🔄 Refresh", key="refresh_wh"):
            st.experimental_rerun()
            time.sleep(1)
    
    try:
        with st.spinner("Loading warehouse data..."):
            session.sql("SHOW WAREHOUSES").collect()
            wh_df = session.sql("""
                SELECT 
                    "name" as warehouse_name,
                    "state",
                    "size",
                    "auto_suspend",
                    "auto_resume",
                    "created_on"
                FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
            """).to_pandas()
            
            if not wh_df.empty:
                # Apply search filter
                if search_term:
                    wh_df = wh_df[wh_df['warehouse_name'].str.contains(search_term, case=False, na=False)]
                
                # Summary metrics
                col1, col2, col3, col4 = st.columns(4)
                with col1:
                    st.metric("Total Warehouses", len(wh_df))
                with col2:
                    running = len(wh_df[wh_df['state'] == 'STARTED'])
                    st.metric("🟢 Running", running)
                with col3:
                    suspended = len(wh_df[wh_df['state'] == 'SUSPENDED'])
                    st.metric("🟡 Suspended", suspended)
                with col4:
                    resizing = len(wh_df[wh_df['state'] == 'RESIZING'])
                    st.metric("🔄 Resizing", resizing)
                
                st.markdown("---")
                
                # Warehouse table with actions
                st.markdown("### 📋 Warehouse Inventory")
                
                for idx, row in wh_df.iterrows():
                    wh_name = row['warehouse_name']
                    wh_state = row['state']
                    wh_size = row['size']
                    
                    with st.expander(f"{'🟢' if wh_state == 'STARTED' else '🟡'} {wh_name} ({wh_size}) - {wh_state}"):
                        col1, col2, col3 = st.columns(3)
                        
                        with col1:
                            st.write(f"**Auto-Suspend:** {row['auto_suspend']}s")
                            st.write(f"**Auto-Resume:** {row['auto_resume']}")
                            st.write(f"**Created:** {row['created_on']}")
                        
                        with col2:
                            # Quick actions
                            if wh_state == 'STARTED':
                                if st.button(f"⏸️ Suspend", key=f"suspend_{wh_name}"):
                                    try:
                                        with st.spinner(f"Suspending {wh_name}..."):
                                            session.sql(f"ALTER WAREHOUSE {wh_name} SUSPEND").collect()
                                            st.success(f"✅ {wh_name} suspended")
                                            st.experimental_rerun()
                                            time.sleep(1)
                                    except Exception as e:
                                        st.error(f"Error: {e}")
                            else:
                                if st.button(f"▶️ Resume", key=f"resume_{wh_name}"):
                                    try:
                                        with st.spinner(f"Resuming {wh_name}..."):
                                            session.sql(f"ALTER WAREHOUSE {wh_name} RESUME").collect()
                                            st.success(f"✅ {wh_name} resumed")
                                            st.experimental_rerun()
                                            time.sleep(1)
                                    except Exception as e:
                                        st.error(f"Error: {e}")
                        
                        with col3:
                            # Configure auto-suspend
                            new_suspend = st.number_input(
                                "Set Auto-Suspend (seconds)",
                                min_value=60,
                                max_value=3600,
                                value=int(row['auto_suspend']) if row['auto_suspend'] else 300,
                                step=60,
                                key=f"suspend_time_{wh_name}"
                            )
                            
                            if st.button(f"💾 Update", key=f"update_{wh_name}"):
                                try:
                                    with st.spinner(f"Updating {wh_name}..."):
                                        session.sql(f"ALTER WAREHOUSE {wh_name} SET AUTO_SUSPEND = {new_suspend}").collect()
                                        st.success(f"✅ Auto-suspend updated to {new_suspend}s")
                                        st.experimental_rerun()
                                        time.sleep(1)
                                except Exception as e:
                                    st.error(f"Error: {e}")
                
                st.markdown("---")
                st.markdown("### 📊 Warehouse Details Table")
                st.dataframe(wh_df, use_container_width=True)
            else:
                st.info("No warehouses found")
                
    except Exception as e:
        st.error(f"Error loading warehouses: {e}")

# ==================================================
# TAB 4: INSIGHTS TAB  
# ==================================================
with tab4:
    st.markdown('''
    <h2><span class="material-symbols-outlined" style="vertical-align: middle; font-size: 2rem;">insights</span> Cost Optimization Insights</h2>
    ''', unsafe_allow_html=True)
    
    # Get optimization recommendations
    try:
        with st.spinner("Analyzing your account for optimization opportunities..."):
            # Check for warehouses with long auto-suspend times
            session.sql("SHOW WAREHOUSES").collect()
            wh_config = session.sql("""
                SELECT 
                    "name" as warehouse_name,
                    "size",
                    "auto_suspend",
                    "auto_resume"
                FROM TABLE(RESULT_SCAN(LAST_QUERY_ID()))
            """).to_pandas()
            
            recommendations = []
            potential_savings = 0
            
            if not wh_config.empty:
                # Check auto-suspend settings
                long_suspend = wh_config[wh_config['auto_suspend'] > 300]
                if len(long_suspend) > 0:
                    recommendations.append({
                        'priority': '🔴 HIGH',
                        'category': 'Auto-Suspend',
                        'issue': f'{len(long_suspend)} warehouse(s) with auto-suspend > 5 minutes',
                        'action': 'Reduce auto-suspend to 60-120 seconds for dev warehouses',
                        'impact': '30-50% cost reduction on idle time'
                    })
                    potential_savings += len(long_suspend) * 2  # Estimate $2/day per warehouse
                
                # Check for disabled auto-resume
                no_auto_resume = wh_config[wh_config['auto_resume'] == 'false']
                if len(no_auto_resume) > 0:
                    recommendations.append({
                        'priority': '🟡 MEDIUM',
                        'category': 'Auto-Resume',
                        'issue': f'{len(no_auto_resume)} warehouse(s) without auto-resume',
                        'action': 'Enable auto-resume for better user experience',
                        'impact': 'Prevents manual intervention, improves query response time'
                    })
                
                # Check for oversized warehouses
                large_wh = wh_config[wh_config['size'].isin(['LARGE', 'X-LARGE', '2X-LARGE', '3X-LARGE', '4X-LARGE'])]
                if len(large_wh) > 0:
                    recommendations.append({
                        'priority': '🔴 HIGH',
                        'category': 'Warehouse Sizing',
                        'issue': f'{len(large_wh)} large warehouse(s) detected',
                        'action': 'Review if X-Small or Small warehouses can handle workload',
                        'impact': 'Up to 90% cost reduction if downsizing is possible'
                    })
                    potential_savings += len(large_wh) * 50  # Estimate $50/day per large warehouse
            
            # Display recommendations
            if recommendations:
                st.markdown(f"### 🎯 Optimization Opportunities (Est. Savings: ${potential_savings}/day)")
                
                for rec in recommendations:
                    with st.container():
                        st.markdown(f"""
                        <div style="background: rgba(255, 255, 255, 0.7); backdrop-filter: blur(12px); border-radius: 12px; padding: 20px; margin: 10px 0; border-left: 4px solid #29B5E8;">
                            <h4 style="margin: 0 0 10px 0;">{rec['priority']} - {rec['category']}</h4>
                            <p style="margin: 5px 0;"><strong>Issue:</strong> {rec['issue']}</p>
                            <p style="margin: 5px 0;"><strong>Action:</strong> {rec['action']}</p>
                            <p style="margin: 5px 0; color: #11567F;"><strong>Impact:</strong> {rec['impact']}</p>
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.success("✅ No major optimization opportunities detected. Your configuration looks good!")
            
            st.markdown("---")
            
            # Best Practices Section
            st.markdown("### 📚 Snowflake Cost Optimization Best Practices")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.markdown("""
                #### 🚩 Quick Wins
                1. **Auto-Suspend:** 60s for dev, 5-10 min for prod
                2. **Start Small:** Use X-Small/Small, scale up as needed
                3. **Auto-Resume:** Enable for all warehouses
                4. **Resource Monitors:** Set at 50%, 80%, 100%
                5. **Idle Warehouses:** Suspend or delete unused ones
                """)
                
                st.markdown("""
                #### 🏗️ Warehouse Optimization
                - **Multi-cluster:** Only for concurrent workloads
                - **Scaling Policy:** STANDARD for known patterns
                - **Query Timeout:** Set limits to prevent runaway queries
                - **Statement Queuing:** Enable for burst workloads
                """)
            
            with col2:
                st.markdown("""
                #### 📊 Query Optimization
                - **Clustering:** For large tables with filter patterns
                - **Result Caching:** Leverage 24-hour cache
                - **Materialized Views:** Pre-compute aggregations
                - **Search Optimization:** For selective queries
                - **Partition Pruning:** Use date/time filters
                """)
                
                st.markdown("""
                #### 🔍 Monitoring & Governance
                - **Account Usage Views:** Track credit consumption
                - **Query History:** Identify expensive queries
                - **Warehouse Metering:** Per-warehouse cost tracking
                - **Cost Per Query:** Monitor with QUERY_HISTORY
                - **Tags:** Organize and track resources
                """)
            
            st.markdown("---")
            
            # Cost Calculator
            st.markdown("### 💰 Cost Impact Calculator")
            
            calc_col1, calc_col2 = st.columns(2)
            
            with calc_col1:
                current_size = st.selectbox(
                    "Current Warehouse Size",
                    ["X-Small", "Small", "Medium", "Large", "X-Large", "2X-Large", "3X-Large", "4X-Large"],
                    index=3
                )
                hours_per_day = st.slider("Hours Running Per Day", 1, 24, 8)
                
            with calc_col2:
                target_size = st.selectbox(
                    "Target Warehouse Size",
                    ["X-Small", "Small", "Medium", "Large", "X-Large", "2X-Large", "3X-Large", "4X-Large"],
                    index=1
                )
            
            # Credits per hour for Business Critical
            size_credits = {
                "X-Small": 2, "Small": 4, "Medium": 8, "Large": 16,
                "X-Large": 32, "2X-Large": 64, "3X-Large": 128, "4X-Large": 256
            }
            
            current_cost_per_day = size_credits[current_size] * hours_per_day * 4.0
            target_cost_per_day = size_credits[target_size] * hours_per_day * 4.0
            savings_per_day = current_cost_per_day - target_cost_per_day
            savings_per_month = savings_per_day * 30
            savings_per_year = savings_per_day * 365
            
            st.markdown("#### 📈 Potential Savings")
            col1, col2, col3 = st.columns(3)
            with col1:
                st.metric("Per Day", f"${savings_per_day:,.2f}")
            with col2:
                st.metric("Per Month", f"${savings_per_month:,.2f}")
            with col3:
                st.metric("Per Year", f"${savings_per_year:,.2f}")
            
            if savings_per_day > 0:
                st.success(f"✅ Downsizing from {current_size} to {target_size} could save ${savings_per_year:,.0f}/year!")
            elif savings_per_day < 0:
                st.warning(f"⚠️ Upsizing would increase costs by ${abs(savings_per_year):,.0f}/year")
            else:
                st.info("ℹ️ No size change selected")
                
    except Exception as e:
        st.error(f"Error generating insights: {e}")

# Footer
st.markdown("---")
st.markdown(f"""
<div style="text-align: center; padding: 20px; color: var(--mid-blue); opacity: 0.8;">
    <p style="margin: 0; font-size: 0.9rem;">
        ☁️ <strong>SnowWatch</strong> | Powered by Snowflake Data Cloud
    </p>
    <p style="margin: 5px 0 0 0; font-size: 0.85rem;">
        Last updated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
    </p>
</div>
""", unsafe_allow_html=True)
