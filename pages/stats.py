import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from utils.data_manager import load_data, seconds_to_display, STROKES, DISTANCES, POOL_TYPES

PLOTLY_THEME = dict(
    paper_bgcolor="rgba(0,0,0,0)",
    plot_bgcolor="rgba(13,20,32,0.8)",
    font=dict(family="DM Sans, sans-serif", color="#E8F4FD"),
    xaxis=dict(gridcolor="#1E2D42", linecolor="#1E2D42", zerolinecolor="#1E2D42"),
    yaxis=dict(gridcolor="#1E2D42", linecolor="#1E2D42", zerolinecolor="#1E2D42"),
)
STROKE_COLORS = {
    "Freestyle":"#00C4FF","Backstroke":"#00FFB3","Breaststroke":"#A78BFA",
    "Butterfly":"#FFB347","Medley":"#FF6B9D",
}


def show():
    st.markdown("# STATS & EVOLUTION")
    st.markdown("<p style='color:#6B8BA4; margin-top:-0.8rem; margin-bottom:1.5rem;'>Track your progress over time</p>", unsafe_allow_html=True)

    try:
        df_events, df_tournaments = load_data()
    except Exception as e:
        st.error(f"Could not load data: {e}")
        return

    if df_events.empty or df_tournaments.empty:
        st.markdown("""<div class="swim-card" style="text-align:center;padding:3rem;">
            <div style="font-size:3rem;">📊</div>
            <div style="color:#6B8BA4;margin-top:1rem;">No data yet. Add tournaments in "Log Results".</div>
        </div>""", unsafe_allow_html=True)
        return

    merged = df_events.merge(
        df_tournaments[["tournament_id","name","date","pool_type","location"]],
        on="tournament_id", how="left"
    )
    merged["date"] = pd.to_datetime(merged["date"])
    merged = merged.sort_values("date")

    # ── TOP METRICS ────────────────────────────────────────────────────────
    metrics = [
        ("Tournaments",   df_tournaments.shape[0],                                      "#00C4FF"),
        ("Total Swims",   df_events.shape[0],                                            "#00FFB3"),
        ("Individual",    df_events[df_events["event_type"]=="Individual"].shape[0],     "#A78BFA"),
        ("Relay",         df_events[df_events["event_type"]=="Relay"].shape[0],          "#FFB347"),
        ("Best Cat. Rank",f"#{int(df_events['category_rank'].min())}",                   "#FF6B9D"),
        ("Best Overall",  f"#{int(df_events['overall_rank'].min())}",                    "#34D399"),
    ]
    for col,(label,val,color) in zip(st.columns(6), metrics):
        with col:
            st.markdown(f"""<div class="metric-box" style="border-top-color:{color};">
                <div class="value" style="color:{color};">{val}</div>
                <div class="label">{label}</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── TIME EVOLUTION ──────────────────────────────────────────────────────
    st.markdown("## ⏱ TIME EVOLUTION")
    c1,c2,c3,c4 = st.columns(4)
    with c1: evo_dist   = st.selectbox("Distance",   DISTANCES)
    with c2: evo_stroke = st.selectbox("Stroke",     STROKES)
    with c3: evo_pool   = st.selectbox("Pool Type",  ["All"]+POOL_TYPES)
    with c4: evo_type   = st.selectbox("Event Type", ["All","Individual","Relay"])

    evo = merged[(merged["distance"]==evo_dist) & (merged["stroke"]==evo_stroke)]
    if evo_pool != "All":  evo = evo[evo["pool_type"]  == evo_pool]
    if evo_type != "All":  evo = evo[evo["event_type"] == evo_type]
    evo = evo.sort_values("date")

    if evo.empty:
        st.info(f"No data for {evo_dist} {evo_stroke} with the selected filters.")
    else:
        color  = STROKE_COLORS.get(evo_stroke,"#00C4FF")
        y_vals = evo["time_seconds"].values
        import numpy as np
        padding   = (y_vals.max()-y_vals.min())*0.15 + 1
        tick_vals = np.linspace(y_vals.min()-padding*0.5, y_vals.max()+padding*0.5, 6)

        r,g,b = int(color[1:3],16), int(color[3:5],16), int(color[5:7],16)
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=evo["date"], y=evo["time_seconds"],
            fill="tozeroy", fillcolor=f"rgba({r},{g},{b},0.07)",
            line=dict(width=0), showlegend=False, hoverinfo="skip"))
        fig.add_trace(go.Scatter(
            x=evo["date"], y=evo["time_seconds"], mode="lines+markers",
            line=dict(color=color, width=2.5),
            marker=dict(size=9, color=color, line=dict(color="#05080F", width=2)),
            customdata=evo[["time_display","name","category_rank","overall_rank"]].values,
            hovertemplate=(
                "<b>%{customdata[1]}</b><br>📅 %{x|%d %b %Y}<br>"
                "⏱ Time: <b>%{customdata[0]}</b><br>"
                "🏆 Cat: #%{customdata[2]}  |  Overall: #%{customdata[3]}<extra></extra>"
            ),
        ))
        pr_row = evo.loc[evo["time_seconds"].idxmin()]
        fig.add_annotation(x=pr_row["date"], y=pr_row["time_seconds"],
            text=f"🏅 PR: {pr_row['time_display']}", showarrow=True, arrowhead=2,
            arrowcolor="#00FFB3", font=dict(color="#00FFB3",size=12),
            bgcolor="#0D1420", bordercolor="#00FFB3", borderwidth=1, borderpad=4, ay=-40)

        base = {k:v for k,v in PLOTLY_THEME.items() if k not in ("xaxis","yaxis")}
        fig.update_layout(**base, height=380, showlegend=False,
            yaxis=dict(**PLOTLY_THEME["yaxis"], tickvals=tick_vals,
                       ticktext=[seconds_to_display(v) for v in tick_vals],
                       title="Time", autorange=False,
                       range=[y_vals.min()-padding, y_vals.max()+padding]),
            xaxis=dict(**PLOTLY_THEME["xaxis"], title="Tournament Date"),
            margin=dict(l=60,r=20,t=30,b=60))
        st.plotly_chart(fig, use_container_width=True)

        for col,(label,val,clr) in zip(st.columns(3),[
            ("Personal Best", seconds_to_display(evo["time_seconds"].min()), "#00FFB3"),
            ("Average Time",  seconds_to_display(evo["time_seconds"].mean()),"#6B8BA4"),
            ("Slowest Time",  seconds_to_display(evo["time_seconds"].max()), "#FF6B9D"),
        ]):
            with col:
                st.markdown(f"""<div class="metric-box" style="border-top-color:{clr};">
                    <div class="value" style="color:{clr};">{val}</div>
                    <div class="label">{label}</div></div>""", unsafe_allow_html=True)

    st.markdown("<br>", unsafe_allow_html=True)

    # ── PERFORMANCE BREAKDOWN ───────────────────────────────────────────────
    st.markdown("## 📈 PERFORMANCE BREAKDOWN")
    tab1,tab2,tab3 = st.tabs(["By Stroke","By Tournament","Rankings"])
    base = {k:v for k,v in PLOTLY_THEME.items() if k not in ("xaxis","yaxis")}

    with tab1:
        counts = merged.groupby("stroke").agg(swims=("event_id","count")).reset_index()
        fig2 = go.Figure()
        for _,row in counts.iterrows():
            c = STROKE_COLORS.get(row["stroke"],"#00C4FF")
            fig2.add_trace(go.Bar(x=[row["stroke"]], y=[row["swims"]], name=row["stroke"],
                marker_color=c, marker_line_color="#05080F", marker_line_width=2))
        fig2.update_layout(**base, height=300, showlegend=False, bargap=0.3,
            yaxis=dict(**PLOTLY_THEME["yaxis"],title="Number of Swims"),
            xaxis=dict(**PLOTLY_THEME["xaxis"]), margin=dict(l=40,r=20,t=20,b=40))
        st.plotly_chart(fig2, use_container_width=True)

    with tab2:
        t_sum = merged.groupby(["name","date"]).agg(
            swims=("event_id","count"), best_cat=("category_rank","min")
        ).reset_index().sort_values("date")
        fig3 = go.Figure(go.Bar(x=t_sum["name"], y=t_sum["swims"],
            marker_color="#00C4FF", marker_line_color="#05080F", marker_line_width=2,
            customdata=t_sum[["date","best_cat"]].values,
            hovertemplate="<b>%{x}</b><br>📅 %{customdata[0]}<br>Swims: <b>%{y}</b><br>Best Cat: #%{customdata[1]}<extra></extra>"))
        fig3.update_layout(**base, height=300, showlegend=False, bargap=0.3,
            yaxis=dict(**PLOTLY_THEME["yaxis"],title="Swims per Tournament"),
            xaxis=dict(**PLOTLY_THEME["xaxis"],tickangle=-30), margin=dict(l=40,r=20,t=20,b=80))
        st.plotly_chart(fig3, use_container_width=True)

    with tab3:
        indiv = merged[merged["event_type"]=="Individual"].copy()
        if indiv.empty:
            st.info("No individual event data available.")
        else:
            fig4 = go.Figure()
            for stroke in STROKES:
                s = indiv[indiv["stroke"]==stroke].sort_values("date")
                if s.empty: continue
                c = STROKE_COLORS.get(stroke,"#00C4FF")
                fig4.add_trace(go.Scatter(x=s["date"], y=s["category_rank"],
                    mode="lines+markers", name=stroke,
                    line=dict(color=c,width=2), marker=dict(size=7,color=c),
                    hovertemplate=f"<b>{stroke}</b><br>%{{x|%d %b %Y}}<br>Rank: #%{{y}}<extra></extra>"))
            fig4.update_layout(**base, height=350,
                yaxis=dict(**PLOTLY_THEME["yaxis"],title="Category Rank",autorange="reversed"),
                xaxis=dict(**PLOTLY_THEME["xaxis"],title="Date"),
                margin=dict(l=40,r=20,t=20,b=60),
                legend=dict(bgcolor="rgba(0,0,0,0)",bordercolor="#1E2D42"))
            st.plotly_chart(fig4, use_container_width=True)
            st.caption("Y-axis inverted — improvement goes upward.")

    # ── RECENT ACTIVITY ─────────────────────────────────────────────────────
    st.markdown("<br>", unsafe_allow_html=True)
    st.markdown("## 🗓 RECENT ACTIVITY")
    for _,row in merged.sort_values("date",ascending=False).head(10).iterrows():
        pool_cls = "badge-25" if "25" in str(row.get("pool_type","")) else "badge-50"
        pool_tag = "25m"      if "25" in str(row.get("pool_type","")) else "50m"
        type_cls = "badge-relay" if row["event_type"]=="Relay" else "badge-individual"
        st.markdown(f"""
        <div class="swim-card" style="display:flex;align-items:center;justify-content:space-between;padding:0.8rem 1.2rem;">
            <div><span style="font-weight:600;">{row['distance']} {row['stroke']}</span>
                <span style="color:#6B8BA4;font-size:0.82rem;margin-left:0.5rem;">— {row['name']}</span></div>
            <div style="display:flex;align-items:center;gap:0.8rem;">
                <span class="{pool_cls}">{pool_tag}</span>
                <span class="{type_cls}">{row['event_type']}</span>
                <span class="time-display">{row['time_display']}</span>
                <span style="color:#6B8BA4;font-size:0.8rem;">{row['date'].strftime('%d %b %Y')}</span>
            </div>
        </div>""", unsafe_allow_html=True)
