import streamlit as st
import pandas as pd
import requests
import base64
import io
from datetime import datetime

STROKES    = ["Freestyle", "Backstroke", "Breaststroke", "Butterfly", "Medley"]
DISTANCES  = ["50m", "100m", "200m", "400m", "800m", "1500m", "4x50m", "4x100m", "4x200m"]
POOL_TYPES = ["50m (Long Course)", "25m (Short Course)"]
EVENT_TYPES = ["Individual", "Relay"]

TOURNAMENTS_PATH = "data/tournaments.csv"
EVENTS_PATH      = "data/events.csv"

TOURNAMENT_COLS = ["tournament_id", "name", "date", "location", "pool_type", "results_link", "notes"]
EVENT_COLS      = ["event_id", "tournament_id", "distance", "stroke", "event_type",
                   "time_seconds", "time_display", "category_rank", "overall_rank", "notes"]


# ── GitHub API helpers ────────────────────────────────────────────────────────

def _headers():
    return {
        "Authorization": f"token {st.secrets['GITHUB_TOKEN']}",
        "Accept": "application/vnd.github.v3+json",
    }

def _repo():
    return st.secrets["GITHUB_REPO"]   # e.g. "username/swimtrack"

def _api(path):
    return f"https://api.github.com/repos/{_repo()}/contents/{path}"


def _get_file(path):
    """Fetch a file from GitHub. Returns (content_str, sha) or (None, None)."""
    r = requests.get(_api(path), headers=_headers())
    if r.status_code == 404:
        return None, None
    r.raise_for_status()
    data    = r.json()
    content = base64.b64decode(data["content"]).decode("utf-8")
    return content, data["sha"]


def _put_file(path, content_str, sha=None, message=None):
    """Create or update a file on GitHub."""
    if message is None:
        message = f"SwimTrack update {datetime.utcnow().strftime('%Y-%m-%d %H:%M:%S')}"
    payload = {
        "message": message,
        "content": base64.b64encode(content_str.encode("utf-8")).decode("utf-8"),
    }
    if sha:
        payload["sha"] = sha
    r = requests.put(_api(path), json=payload, headers=_headers())
    r.raise_for_status()


def _read_csv(path, columns):
    """Read a CSV from GitHub into a DataFrame."""
    content, _ = _get_file(path)
    if content is None:
        return pd.DataFrame(columns=columns)
    df = pd.read_csv(io.StringIO(content))
    # ensure all expected columns exist
    for col in columns:
        if col not in df.columns:
            df[col] = ""
    return df


def _write_csv(path, df):
    """Write a DataFrame back to GitHub as CSV."""
    _, sha    = _get_file(path)   # need sha to update existing file
    csv_str   = df.to_csv(index=False)
    _put_file(path, csv_str, sha=sha)


# ── Public API ────────────────────────────────────────────────────────────────

def load_data():
    df_tournaments = _read_csv(TOURNAMENTS_PATH, TOURNAMENT_COLS)
    df_events      = _read_csv(EVENTS_PATH,      EVENT_COLS)

    # coerce numeric columns safely
    for col in ["tournament_id"]:
        if col in df_tournaments.columns:
            df_tournaments[col] = pd.to_numeric(df_tournaments[col], errors="coerce").fillna(0).astype(int)
    for col in ["event_id", "tournament_id", "category_rank", "overall_rank"]:
        if col in df_events.columns:
            df_events[col] = pd.to_numeric(df_events[col], errors="coerce").fillna(0).astype(int)
    if "time_seconds" in df_events.columns:
        df_events["time_seconds"] = pd.to_numeric(df_events["time_seconds"], errors="coerce")

    return df_events, df_tournaments


def save_tournament(data: dict) -> int:
    df_events, df_tournaments = load_data()
    new_id = int(df_tournaments["tournament_id"].max()) + 1 if not df_tournaments.empty else 1
    data["tournament_id"] = new_id
    df_tournaments = pd.concat([df_tournaments, pd.DataFrame([data])], ignore_index=True)
    _write_csv(TOURNAMENTS_PATH, df_tournaments)
    return new_id


def save_event(data: dict) -> int:
    df_events, _ = load_data()
    new_id = int(df_events["event_id"].max()) + 1 if not df_events.empty else 1
    data["event_id"] = new_id
    df_events = pd.concat([df_events, pd.DataFrame([data])], ignore_index=True)
    _write_csv(EVENTS_PATH, df_events)
    return new_id


def delete_tournament(tournament_id: int):
    df_events, df_tournaments = load_data()
    df_tournaments = df_tournaments[df_tournaments["tournament_id"] != tournament_id]
    df_events      = df_events[df_events["tournament_id"]      != tournament_id]
    _write_csv(TOURNAMENTS_PATH, df_tournaments)
    _write_csv(EVENTS_PATH,      df_events)


def delete_event(event_id: int):
    df_events, _ = load_data()
    df_events = df_events[df_events["event_id"] != event_id]
    _write_csv(EVENTS_PATH, df_events)


def time_to_seconds(time_str: str):
    try:
        time_str = time_str.strip()
        if ":" in time_str:
            parts = time_str.split(":")
            return int(parts[0]) * 60 + float(parts[1])
        return float(time_str)
    except Exception:
        return None


def seconds_to_display(seconds) -> str:
    if seconds is None or pd.isna(seconds):
        return "N/A"
    seconds  = float(seconds)
    minutes  = int(seconds // 60)
    secs     = seconds % 60
    return f"{minutes}:{secs:05.2f}" if minutes > 0 else f"{secs:.2f}"


def get_personal_records(df_events, df_tournaments, pool_filter=None, event_type_filter=None):
    if df_events.empty or df_tournaments.empty:
        return pd.DataFrame()

    merged = df_events.merge(
        df_tournaments[["tournament_id", "name", "date", "pool_type"]],
        on="tournament_id", how="left"
    )
    if pool_filter and pool_filter != "All":
        merged = merged[merged["pool_type"] == pool_filter]
    if event_type_filter and event_type_filter != "All":
        merged = merged[merged["event_type"] == event_type_filter]
    if merged.empty:
        return pd.DataFrame()

    prs = merged.loc[merged.groupby(["distance", "stroke", "pool_type", "event_type"])["time_seconds"].idxmin()]
    return prs.sort_values(["stroke", "distance"]).reset_index(drop=True)
