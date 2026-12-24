"""Rules for odd rows, shared by both drive loaders.

A rejected row is never silently dropped: it is logged in rejected_rows.
Blank temperature, energy or charge values are NOT a reason to reject. They stay blank.
"""
MAX_AVG_SPEED_KMH = 150  # nobody averages this over a whole drive


def reject_reason(km, speed_kmh):
    """Return why a drive can't be trusted, or None if it is fine."""
    if km <= 0:
        return "distance is not positive"
    if speed_kmh is not None and speed_kmh > MAX_AVG_SPEED_KMH:
        return f"average speed above {MAX_AVG_SPEED_KMH} km/h"
    return None


def log_rejection(conn, source, source_row, reason):
    conn.execute(
        "INSERT OR IGNORE INTO rejected_rows VALUES (?, ?, ?)",
        (source, source_row, reason),
    )
