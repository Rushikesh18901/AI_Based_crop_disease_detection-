# ============================================================
# Notification Manager — Persistent Spray Schedule Reminders
# ============================================================
# Reads saved reminders from database/spray_schedule.csv.
#
# Storage contract (spray_schedule.csv):
#   Date        – creation date  YYYY-MM-DD
#   Plant       – crop/plant name
#   Disease     – disease name
#   Next_Spray  – scheduled spray date  dd-mm-YYYY
#
# This module is read-only: it never writes to any CSV.
# ============================================================

import os
import pandas as pd
from datetime import datetime, date

SCHEDULE_PATH = "database/spray_schedule.csv"
SPRAY_DATE_FMT = "%d-%m-%Y"


# ── Internal helpers ──────────────────────────────────────────────────────────

def _parse_spray_date(raw: str) -> date | None:
    """Parse a Next_Spray string into a date object. Returns None on failure."""
    if not isinstance(raw, str) or not raw.strip():
        return None
    for fmt in ("%d-%m-%Y", "%Y-%m-%d", "%d/%m/%Y"):
        try:
            return datetime.strptime(raw.strip(), fmt).date()
        except ValueError:
            continue
    return None


def _load_schedule() -> pd.DataFrame:
    """
    Load spray_schedule.csv and return a clean DataFrame.
    Returns an empty DataFrame if the file is missing or corrupt.
    """
    if not os.path.exists(SCHEDULE_PATH):
        return pd.DataFrame()
    try:
        df = pd.read_csv(SCHEDULE_PATH, dtype=str)
    except Exception:
        return pd.DataFrame()

    if "Next_Spray" not in df.columns:
        return pd.DataFrame()

    df = df.dropna(subset=["Next_Spray"])
    df = df[df["Next_Spray"].str.strip() != ""]
    return df


# ── Public API ────────────────────────────────────────────────────────────────

def get_all_reminders() -> dict:
    """
    Load ALL saved spray reminders and categorise them.

    Returns a dict:
        overdue   – list of reminder dicts, sorted most-overdue first
        today     – list of reminder dicts (spray date == today)
        upcoming  – list of reminder dicts, sorted nearest first
        total     – int  total active reminder count
        overdue_count  – int
        today_count    – int
        upcoming_count – int

    Each reminder dict contains:
        spray_date  – datetime.date
        plant       – str
        disease     – str
        days_diff   – int  (negative=overdue, 0=today, positive=upcoming)
        status      – "overdue" | "today" | "upcoming"

    Duplicate rows in the CSV are deduplicated by (Plant, Disease, Next_Spray).
    """
    df = _load_schedule()
    if df.empty:
        return _empty_result()

    today = date.today()

    # ── Deduplicate by (Plant, Disease, Next_Spray) ───────────────────────────
    dedup_cols = [c for c in ["Plant", "Disease", "Next_Spray"] if c in df.columns]
    if dedup_cols:
        df = df.drop_duplicates(subset=dedup_cols)

    records = []
    for _, row in df.iterrows():
        spray_dt = _parse_spray_date(str(row.get("Next_Spray", "")))
        if spray_dt is None:
            continue
        diff = (spray_dt - today).days
        if diff < 0:
            status = "overdue"
        elif diff == 0:
            status = "today"
        else:
            status = "upcoming"

        records.append({
            "spray_date": spray_dt,
            "plant":      str(row.get("Plant",   "")).strip(),
            "disease":    str(row.get("Disease", "")).strip(),
            "days_diff":  diff,
            "status":     status,
        })

    if not records:
        return _empty_result()

    overdue  = sorted([r for r in records if r["status"] == "overdue"],
                      key=lambda r: r["days_diff"])           # most overdue first
    today_l  = [r for r in records if r["status"] == "today"]
    upcoming = sorted([r for r in records if r["status"] == "upcoming"],
                      key=lambda r: r["days_diff"])           # nearest first

    total = len(overdue) + len(today_l) + len(upcoming)

    return {
        "overdue":        overdue,
        "today":          today_l,
        "upcoming":       upcoming,
        "total":          total,
        "overdue_count":  len(overdue),
        "today_count":    len(today_l),
        "upcoming_count": len(upcoming),
    }


def get_pending_reminder() -> dict | None:
    """
    Backward-compatible function — returns the single most relevant reminder
    (used by the toast notification).

    Priority: today > least-overdue > nearest upcoming.
    Returns None when no reminders exist.
    """
    result = get_all_reminders()
    if result["total"] == 0:
        return None

    if result["today"]:
        chosen = result["today"][0]
    elif result["overdue"]:
        # least-overdue = last in the list (sorted most-overdue first)
        chosen = result["overdue"][-1]
    else:
        chosen = result["upcoming"][0]

    return {
        "spray_date":    chosen["spray_date"],
        "plant":         chosen["plant"],
        "disease":       chosen["disease"],
        "days_diff":     chosen["days_diff"],
        "status":        chosen["status"],
        "total_count":   result["total"],
        "overdue_count": result["overdue_count"],
    }


def _empty_result() -> dict:
    return {
        "overdue": [], "today": [], "upcoming": [],
        "total": 0, "overdue_count": 0,
        "today_count": 0, "upcoming_count": 0,
    }
