import streamlit as st
import pandas as pd
from utils.data_manager import load_data, get_personal_records, STROKES, POOL_TYPES

STROKE_EMOJI   = {"Freestyle":"🐬","Backstroke":"🔄","Breaststroke":"🐸","Butterfly":"🦋","Medley":"⭐"}
DISTANCE_ORDER = ["50m","100m","200m","400m","800m","1500m","4x50m","4x100m","4x200m"]


def show():
    st.markdown("# PERSONAL RECORDS")
    st.markdown("<p style='color:#6B8BA4; margin-top:-0.8rem; margin-bottom:1.5rem;'>Your best times across all events</p>", unsafe_allow_html=True)

    try:
        df_events, df_tournaments = load_data()
    except Exception as e:
        st.error(f"Could not load data: {e}")
        return

    if df_events.empty:
        st.markdown("""
        <div class="swim-card" style="text-align:center; padding:3rem;">
            <div style="font-size:3rem;">🏅</div>
            <div style="color:#6B8BA4; margin-top:1rem;">No results recorded yet.</div>
        </div>""", unsafe_allow_html=True)
        return

    c1,c2,c3 = st.columns(3)
    with c1: pool_filter       = st.selectbox("Pool Type",  ["All"] + POOL_TYPES)
    with c2: event_type_filter = st.selectbox("Event Type", ["All","Individual","Relay"])
    with c3: view_mode         = st.selectbox("View Mode",  ["By Stroke","By Distance","Table View"])

    st.markdown("<hr style='border-color:#1E2D42; margin:1rem 0;'>", unsafe_allow_html=True)

    prs = get_personal_records(df_events, df_tournaments, pool_filter, event_type_filter)
    if prs.empty:
        st.info("No records found for the selected filters.")
        return

    if   view_mode == "By Stroke":   _by_stroke(prs)
    elif view_mode == "By Distance": _by_distance(prs)
    else:                            _table(prs)


def _dk(d):
    try:    return DISTANCE_ORDER.index(d)
    except: return 99


def _by_stroke(prs):
    for stroke in STROKES:
        data = prs[prs["stroke"] == stroke]
        if data.empty: continue
        st.markdown(f"## {STROKE_EMOJI.get(stroke,'🏊')} {stroke.upper()}")
        data = data.copy()
        data["_dk"] = data["distance"].apply(_dk)
        data = data.sort_values("_dk")
        cols = st.columns(min(len(data), 4))
        for i, (_, row) in enumerate(data.iterrows()):
            pool_tag = "25m" if "25" in str(row.get("pool_type","")) else "50m"
            pool_cls = "badge-25" if "25" in str(row.get("pool_type","")) else "badge-50"
            type_cls = "badge-relay" if row["event_type"]=="Relay" else "badge-individual"
            cat     = int(row["category_rank"]) if not pd.isna(row.get("category_rank", float("nan"))) else "N/A"
            overall = int(row["overall_rank"])   if not pd.isna(row.get("overall_rank",   float("nan"))) else "N/A"
            with cols[i % 4]:
                st.markdown(f"""
                <div class="swim-card" style="border-top:3px solid #00FFB3;">
                    <div style="display:flex;justify-content:space-between;align-items:center;margin-bottom:0.5rem;">
                        <span style="font-weight:700;font-size:1.1rem;">{row['distance']}</span>
                        <span class="pr-badge">PR</span>
                    </div>
                    <div class="time-display" style="font-size:1.6rem;margin-bottom:0.6rem;">{row['time_display']}</div>
                    <div style="display:flex;gap:0.4rem;flex-wrap:wrap;margin-bottom:0.6rem;">
                        <span class="{pool_cls}">{pool_tag}</span>
                        <span class="{type_cls}">{row['event_type']}</span>
                    </div>
                    <div style="font-size:0.78rem;color:#6B8BA4;">
                        <div>📅 {row.get('date','N/A')}</div>
                        <div>🏟 {row.get('name','N/A')}</div>
                        <div style="margin-top:0.3rem;">🏆 Cat: #{cat} | Overall: #{overall}</div>
                    </div>
                </div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)


def _by_distance(prs):
    prs = prs.copy()
    prs["_dk"] = prs["distance"].apply(_dk)
    prs = prs.sort_values(["_dk","stroke"])
    for dist in DISTANCE_ORDER:
        data = prs[prs["distance"]==dist]
        if data.empty: continue
        st.markdown(f"## 🏁 {dist}")
        cols = st.columns(min(len(data),5))
        for i,(_, row) in enumerate(data.iterrows()):
            emoji    = STROKE_EMOJI.get(row["stroke"],"🏊")
            pool_tag = "25m" if "25" in str(row.get("pool_type","")) else "50m"
            pool_cls = "badge-25" if "25" in str(row.get("pool_type","")) else "badge-50"
            type_cls = "badge-relay" if row["event_type"]=="Relay" else "badge-individual"
            with cols[i%5]:
                st.markdown(f"""
                <div class="swim-card" style="border-top:3px solid #00C4FF;">
                    <div style="font-weight:600;margin-bottom:0.4rem;">{emoji} {row['stroke']}</div>
                    <div class="time-display" style="font-size:1.5rem;margin-bottom:0.5rem;">{row['time_display']}</div>
                    <div style="display:flex;gap:0.4rem;flex-wrap:wrap;margin-bottom:0.5rem;">
                        <span class="{pool_cls}">{pool_tag}</span>
                        <span class="{type_cls}">{row['event_type']}</span>
                    </div>
                    <div style="font-size:0.78rem;color:#6B8BA4;">
                        📅 {row.get('date','N/A')}<br>🏟 {row.get('name','N/A')}
                    </div>
                </div>""", unsafe_allow_html=True)
        st.markdown("<br>", unsafe_allow_html=True)


def _table(prs):
    df = prs[["distance","stroke","event_type","pool_type","time_display",
              "category_rank","overall_rank","name","date"]].copy()
    df.columns = ["Distance","Stroke","Type","Pool","Best Time","Cat. Rank","Overall Rank","Tournament","Date"]
    df["Cat. Rank"]    = df["Cat. Rank"].apply(lambda x: f"#{int(x)}" if not pd.isna(x) else "N/A")
    df["Overall Rank"] = df["Overall Rank"].apply(lambda x: f"#{int(x)}" if not pd.isna(x) else "N/A")
    st.dataframe(df, use_container_width=True, hide_index=True)
    st.download_button("📥 Download PRs as CSV", df.to_csv(index=False).encode(), "personal_records.csv", "text/csv")
