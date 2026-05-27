import streamlit as st
import pandas as pd
from datetime import date
from utils.data_manager import (
    load_data, save_tournament, save_event, delete_tournament, delete_event,
    time_to_seconds, seconds_to_display, STROKES, DISTANCES, POOL_TYPES, EVENT_TYPES
)


def show():
    st.markdown("# LOG RESULTS")
    st.markdown("<p style='color:#6B8BA4; margin-top:-0.8rem; margin-bottom:1.5rem;'>Record your tournament performances</p>", unsafe_allow_html=True)

    tab1, tab2 = st.tabs(["➕ Add Tournament", "📂 View & Manage"])

    # ── TAB 1: ADD ─────────────────────────────────────────────────────────────
    with tab1:
        st.markdown("### Tournament Details")
        col1, col2 = st.columns(2)
        with col1:
            t_name     = st.text_input("Tournament Name", placeholder="e.g. National Championship 2025")
            t_location = st.text_input("Location / Venue", placeholder="e.g. Lisbon Aquatics Center")
            t_pool     = st.selectbox("Pool Type", POOL_TYPES)
        with col2:
            t_date  = st.date_input("Date", value=date.today())
            t_link  = st.text_input("Results Link (optional)", placeholder="https://...")
            t_notes = st.text_input("Notes (optional)", placeholder="Weather, conditions, team...")

        st.markdown("<hr style='border-color:#1E2D42; margin:1.2rem 0;'>", unsafe_allow_html=True)
        st.markdown("### Events Swum")
        st.markdown("<p style='color:#6B8BA4; font-size:0.85rem;'>Add each event you competed in during this tournament.</p>", unsafe_allow_html=True)

        if "new_events" not in st.session_state:
            st.session_state.new_events = []

        ec1, ec2, ec3 = st.columns(3)
        with ec1:
            ev_distance = st.selectbox("Distance",     DISTANCES,   key="ev_dist")
            ev_stroke   = st.selectbox("Stroke / Style", STROKES,   key="ev_stroke")
        with ec2:
            ev_type = st.selectbox("Event Type", EVENT_TYPES,        key="ev_type")
            ev_time = st.text_input("Time (mm:ss.cc or ss.cc)", placeholder="1:02.34", key="ev_time")
        with ec3:
            ev_cat_rank     = st.number_input("Category Rank", min_value=1, step=1, value=1, key="ev_cat")
            ev_overall_rank = st.number_input("Overall Rank",  min_value=1, step=1, value=1, key="ev_overall")
        ev_notes = st.text_input("Event Notes (optional)", placeholder="Felt strong, bad start...", key="ev_notes")

        if st.button("➕ Add Event to List", use_container_width=True):
            if not ev_time.strip():
                st.error("Please enter a time for this event.")
            else:
                secs = time_to_seconds(ev_time)
                if secs is None:
                    st.error("Invalid time format. Use mm:ss.cc (e.g. 1:02.34) or ss.cc (e.g. 58.12)")
                else:
                    st.session_state.new_events.append({
                        "distance":      ev_distance,
                        "stroke":        ev_stroke,
                        "event_type":    ev_type,
                        "time_seconds":  secs,
                        "time_display":  seconds_to_display(secs),
                        "category_rank": int(ev_cat_rank),
                        "overall_rank":  int(ev_overall_rank),
                        "notes":         ev_notes,
                    })
                    st.success(f"Added: {ev_distance} {ev_stroke} ({ev_type}) — {seconds_to_display(secs)}")

        if st.session_state.new_events:
            st.markdown("#### Events to be saved")
            for i, ev in enumerate(st.session_state.new_events):
                ca, cb, cc, cd, ce = st.columns([2, 2, 1.5, 2, 0.7])
                with ca: st.markdown(f"**{ev['distance']} {ev['stroke']}**")
                with cb:
                    cls = "badge-relay" if ev["event_type"] == "Relay" else "badge-individual"
                    st.markdown(f'<span class="{cls}">{ev["event_type"]}</span>', unsafe_allow_html=True)
                with cc: st.markdown(f'<span class="time-display">{ev["time_display"]}</span>', unsafe_allow_html=True)
                with cd: st.markdown(f"🏆 Cat: #{ev['category_rank']}  Overall: #{ev['overall_rank']}")
                with ce:
                    if st.button("🗑", key=f"del_buf_{i}"):
                        st.session_state.new_events.pop(i)
                        st.rerun()
            st.markdown("<hr style='border-color:#1E2D42;'>", unsafe_allow_html=True)

        col_save, col_clear = st.columns([3, 1])
        with col_save:
            if st.button("💾 Save Tournament & All Events", type="primary", use_container_width=True):
                if not t_name.strip():
                    st.error("Please enter a tournament name.")
                elif not st.session_state.new_events:
                    st.error("Please add at least one event.")
                else:
                    with st.spinner("Saving to GitHub..."):
                        try:
                            t_id = save_tournament({
                                "name":         t_name.strip(),
                                "date":         str(t_date),
                                "location":     t_location.strip(),
                                "pool_type":    t_pool,
                                "results_link": t_link.strip(),
                                "notes":        t_notes.strip(),
                            })
                            for ev in st.session_state.new_events:
                                ev["tournament_id"] = t_id
                                save_event(ev)
                            count = len(st.session_state.new_events)
                            st.session_state.new_events = []
                            st.success(f"✅ '{t_name}' saved with {count} events!")
                            st.balloons()
                            st.rerun()
                        except Exception as e:
                            st.error(f"Error saving: {e}")
        with col_clear:
            if st.button("🗑 Clear All", use_container_width=True):
                st.session_state.new_events = []
                st.rerun()

    # ── TAB 2: VIEW & MANAGE ───────────────────────────────────────────────────
    with tab2:
        try:
            df_events, df_tournaments = load_data()
        except Exception as e:
            st.error(f"Could not load data: {e}")
            return

        if df_tournaments.empty:
            st.markdown("""
            <div class="swim-card" style="text-align:center; padding:3rem;">
                <div style="font-size:3rem;">🏊</div>
                <div style="color:#6B8BA4; margin-top:1rem;">No tournaments recorded yet.</div>
            </div>
            """, unsafe_allow_html=True)
            return

        df_tournaments = df_tournaments.sort_values("date", ascending=False).reset_index(drop=True)

        for _, t_row in df_tournaments.iterrows():
            t_id       = int(t_row["tournament_id"])
            t_events   = df_events[df_events["tournament_id"] == t_id]
            pool_label = "25m" if "25" in str(t_row.get("pool_type","")) else "50m"
            pool_cls   = "badge-25" if "25" in str(t_row.get("pool_type","")) else "badge-50"

            with st.expander(f"📅 {t_row['date']}  ·  {t_row['name']}  ·  {pool_label}", expanded=False):
                c1, c2, c3 = st.columns([3, 2, 1])
                with c1:
                    st.markdown(f"**📍 {t_row.get('location','N/A')}**")
                    if t_row.get("results_link"):
                        st.markdown(f"[🔗 Results Link]({t_row['results_link']})")
                with c2:
                    st.markdown(f'<span class="{pool_cls}">{t_row.get("pool_type","N/A")}</span>', unsafe_allow_html=True)
                    if t_row.get("notes"):
                        st.caption(f"📝 {t_row['notes']}")
                with c3:
                    if st.button("🗑 Delete", key=f"del_t_{t_id}"):
                        with st.spinner("Deleting..."):
                            try:
                                delete_tournament(t_id)
                                st.rerun()
                            except Exception as e:
                                st.error(str(e))

                st.markdown("<hr style='border-color:#1E2D42; margin:0.8rem 0;'>", unsafe_allow_html=True)

                if t_events.empty:
                    st.info("No events recorded for this tournament.")
                else:
                    for col, h in zip(
                        st.columns([2, 2, 1.5, 1.5, 1.5, 1.5, 0.5]),
                        ["Distance","Stroke","Type","Time","Cat. Rank","Overall Rank",""]
                    ):
                        col.markdown(f"<span style='font-size:0.75rem;color:#6B8BA4;text-transform:uppercase;letter-spacing:1px;'>{h}</span>", unsafe_allow_html=True)

                    for _, ev in t_events.iterrows():
                        ev_id = int(ev["event_id"])
                        c1,c2,c3,c4,c5,c6,c7 = st.columns([2,2,1.5,1.5,1.5,1.5,0.5])
                        with c1: st.markdown(f"**{ev['distance']}**")
                        with c2: st.write(ev["stroke"])
                        with c3:
                            cls = "badge-relay" if ev["event_type"]=="Relay" else "badge-individual"
                            st.markdown(f'<span class="{cls}">{ev["event_type"]}</span>', unsafe_allow_html=True)
                        with c4: st.markdown(f'<span class="time-display">{ev["time_display"]}</span>', unsafe_allow_html=True)
                        with c5: st.write(f"#{int(ev['category_rank'])}")
                        with c6: st.write(f"#{int(ev['overall_rank'])}")
                        with c7:
                            if st.button("🗑", key=f"del_ev_{ev_id}"):
                                with st.spinner("Deleting..."):
                                    try:
                                        delete_event(ev_id)
                                        st.rerun()
                                    except Exception as e:
                                        st.error(str(e))
