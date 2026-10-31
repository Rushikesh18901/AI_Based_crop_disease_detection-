# ============================================================
# Notification Manager — Persistent Spray Schedule Reminders
# ============================================================
# Reads saved reminders from database/spray_schedule.csv and
# returns the most relevant pending reminder for display.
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

# Date format used in the Next_Spray column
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

    required = {"Next_Spray"}
    if not required.issubset(set(df.columns)):
        return pd.DataFrame()

    # Drop rows with missing spray dates
    df = df.dropna(subset=["Next_Spray"])
    df = df[df["Next_Spray"].str.strip() != ""]
    return df


# ── Public API ────────────────────────────────────────────────────────────────

def get_pending_reminder() -> dict | None:
    """
    Scan spray_schedule.csv and return the most relevant pending reminder.

    Selection priority:
      1. Overdue reminders  → most recently scheduled (smallest absolute overdue days)
      2. Due-today reminders → any record whose Next_Spray == today
      3. Upcoming reminders → nearest future date

    Returns a dict with keys:
        spray_date   – datetime.date
        plant        – str  (or "" if not available)
        disease      – str  (or "" if not available)
        days_diff    – int  (negative = overdue, 0 = today, positive = upcoming)
        status       – "overdue" | "today" | "upcoming"
        total_count  – int  (total number of pending records in the CSV)
        overdue_count – int (number of overdue records)

    Returns None if there are no saved reminders or no valid dates.
    """
    df = _load_schedule()
    if df.empty:
        return None

    today = date.today()
    records = []

    for _, row in df.iterrows():
        spray_dt = _parse_spray_date(row.get("Next_Spray", ""))
        if spray_dt is None:
            continue
        diff = (spray_dt - today).days
        records.append({
            "spray_date": spray_dt,
            "plant":      str(row.get("Plant",   "")).strip(),
            "disease":    str(row.get("Disease", "")).strip(),
            "days_diff":  diff,
        })

    if not records:
        return None

    total_count   = len(records)
    overdue_count = sum(1 for r in records if r["days_diff"] < 0)

    # ── Choose the most relevant record ──────────────────────────────────────
    # Priority: overdue (least negative diff) > today > soonest upcoming
    overdue   = [r for r in records if r["days_diff"] < 0]
    today_due = [r for r in records if r["days_diff"] == 0]
    upcoming  = [r for r in records if r["days_diff"] > 0]

    if today_due:
        chosen = today_due[0]
    elif overdue:
        # Show the least-overdue record (closest to today in the past)
        chosen = max(overdue, key=lambda r: r["days_diff"])
    elif upcoming:
        chosen = min(upcoming, key=lambda r: r["days_diff"])
    else:
        return None

    diff = chosen["days_diff"]
    if diff < 0:
        status = "overdue"
    elif diff == 0:
        status = "today"
    else:
        status = "upcoming"

    return {
        "spray_date":    chosen["spray_date"],
        "plant":         chosen["plant"],
        "disease":       chosen["disease"],
        "days_diff":     diff,
        "status":        status,
        "total_count":   total_count,
        "overdue_count": overdue_count,
    }
