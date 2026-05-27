import streamlit as st

st.set_page_config(
    page_title="SwimTrack Pro",
    page_icon="🏊",
    layout="wide",
    initial_sidebar_state="expanded"
)

st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=DM+Sans:wght@300;400;500;600&family=JetBrains+Mono:wght@400;600&display=swap');
:root {
    --primary: #00C4FF; --primary-dark: #0090C4; --accent: #00FFB3;
    --bg: #05080F; --bg-card: #0D1420; --bg-card2: #111927;
    --border: #1E2D42; --text: #E8F4FD; --text-muted: #6B8BA4;
    --relay: #FFB347; --pool25: #A78BFA; --pool50: #34D399;
}
html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; background-color: var(--bg); color: var(--text); }
.stApp { background: linear-gradient(135deg, #05080F 0%, #080E1A 50%, #050C15 100%); }
[data-testid="stSidebar"] { background: linear-gradient(180deg, #080E1A 0%, #05080F 100%) !important; border-right: 1px solid var(--border) !important; }
h1 { font-family: 'Bebas Neue', sans-serif !important; letter-spacing: 3px !important; color: var(--primary) !important; font-size: 3rem !important; }
h2 { font-family: 'Bebas Neue', sans-serif !important; letter-spacing: 2px !important; color: var(--text) !important; font-size: 2rem !important; }
h3 { font-family: 'DM Sans', sans-serif !important; font-weight: 600 !important; color: var(--text) !important; }
.swim-card { background: var(--bg-card); border: 1px solid var(--border); border-radius: 12px; padding: 1.5rem; margin-bottom: 1rem; transition: border-color 0.2s; }
.swim-card:hover { border-color: var(--primary); }
.metric-box { background: linear-gradient(135deg, var(--bg-card) 0%, var(--bg-card2) 100%); border: 1px solid var(--border); border-radius: 10px; padding: 1.2rem 1rem; text-align: center; border-top: 3px solid var(--primary); }
.metric-box .value { font-family: 'JetBrains Mono', monospace; font-size: 1.8rem; font-weight: 600; color: var(--primary); }
.metric-box .label { font-size: 0.78rem; color: var(--text-muted); text-transform: uppercase; letter-spacing: 1px; margin-top: 0.2rem; }
.pr-badge { background: linear-gradient(135deg, #00C4FF22, #00FFB322); border: 1px solid var(--accent); border-radius: 20px; padding: 0.2rem 0.7rem; font-size: 0.72rem; color: var(--accent); font-weight: 600; letter-spacing: 1px; }
.badge-25 { background: #A78BFA22; border: 1px solid var(--pool25); border-radius: 6px; padding: 0.1rem 0.5rem; font-size: 0.72rem; color: var(--pool25); font-weight: 600; }
.badge-50 { background: #34D39922; border: 1px solid var(--pool50); border-radius: 6px; padding: 0.1rem 0.5rem; font-size: 0.72rem; color: var(--pool50); font-weight: 600; }
.badge-relay { background: #FFB34722; border: 1px solid var(--relay); border-radius: 6px; padding: 0.1rem 0.5rem; font-size: 0.72rem; color: var(--relay); font-weight: 600; }
.badge-individual { background: #00C4FF22; border: 1px solid var(--primary); border-radius: 6px; padding: 0.1rem 0.5rem; font-size: 0.72rem; color: var(--primary); font-weight: 600; }
.time-display { font-family: 'JetBrains Mono', monospace; font-size: 1.1rem; font-weight: 600; color: var(--accent); }
.stButton > button { background: linear-gradient(135deg, var(--primary), var(--primary-dark)) !important; color: #05080F !important; font-weight: 700 !important; border: none !important; border-radius: 8px !important; transition: all 0.2s !important; }
.stButton > button:hover { transform: translateY(-1px) !important; box-shadow: 0 4px 20px #00C4FF44 !important; }
div[data-testid="stMetric"] { background: var(--bg-card); border: 1px solid var(--border); border-radius: 10px; padding: 1rem; border-top: 3px solid var(--primary); }
div[data-testid="stMetric"] label { color: var(--text-muted) !important; }
div[data-testid="stMetric"] div { color: var(--primary) !important; font-family: 'JetBrains Mono', monospace !important; }
.stDataFrame { border: 1px solid var(--border) !important; border-radius: 10px !important; }
.stAlert { border-radius: 10px !important; }
</style>
""", unsafe_allow_html=True)

with st.sidebar:
    st.markdown("""
    <div style="text-align:center; padding: 1rem 0 1.5rem;">
        <div style="font-family:'Bebas Neue',sans-serif; font-size:2.2rem; color:#00C4FF; letter-spacing:4px;">🏊 SWIMTRACK</div>
        <div style="font-size:0.75rem; color:#6B8BA4; letter-spacing:2px; text-transform:uppercase;">Performance Log</div>
    </div>
    """, unsafe_allow_html=True)

    page = st.radio("Navigate", ["📋 Log Results", "🏅 Personal Records", "📊 Stats & Evolution"], label_visibility="collapsed")

    st.markdown("<hr style='border-color:#1E2D42; margin: 1rem 0;'>", unsafe_allow_html=True)

    try:
        from utils.data_manager import load_data
        df_events, df_tournaments = load_data()
        n_t = int(df_tournaments.shape[0])
        n_e = int(df_events.shape[0])
        st.markdown(f"""
        <div style="padding: 0.5rem 0;">
            <div style="font-size:0.7rem; color:#6B8BA4; text-transform:uppercase; letter-spacing:1px; margin-bottom:0.8rem;">Quick Stats</div>
            <div style="display:flex; justify-content:space-between; margin-bottom:0.5rem;">
                <span style="color:#6B8BA4; font-size:0.85rem;">Tournaments</span>
                <span style="color:#00C4FF; font-family:'JetBrains Mono',monospace; font-weight:600;">{n_t}</span>
            </div>
            <div style="display:flex; justify-content:space-between;">
                <span style="color:#6B8BA4; font-size:0.85rem;">Total Swims</span>
                <span style="color:#00FFB3; font-family:'JetBrains Mono',monospace; font-weight:600;">{n_e}</span>
            </div>
        </div>
        """, unsafe_allow_html=True)
    except Exception as e:
        st.caption(f"⚠️ {e}")

if page == "📋 Log Results":
    from pages.log_results import show
    show()
elif page == "🏅 Personal Records":
    from pages.personal_records import show
    show()
elif page == "📊 Stats & Evolution":
    from pages.stats import show
    show()
