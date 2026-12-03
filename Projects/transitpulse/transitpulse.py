"""TransitPulse: route reliability analytics using Python and SQLite.

Run: python transitpulse.py
All records are fictional. On-time means a completed trip arriving no
more than five minutes late and no more than one minute early.
Cancellation rates use all scheduled trips; on-time rates use completed trips.
"""
import sqlite3

DEMO = [
    ("R1", 0), ("R1", 3), ("R1", 8), ("R1", None),
    ("R2", -2), ("R2", 1), ("R2", 5), ("R2", 12),
    ("R3", None), ("R3", None),
]

QUERY = """
SELECT route,
       COUNT(*) AS scheduled,
       COUNT(delay_minutes) AS completed,
       SUM(CASE WHEN delay_minutes IS NULL THEN 1 ELSE 0 END) AS cancelled,
       ROUND(100.0 * SUM(CASE WHEN delay_minutes BETWEEN -1 AND 5
                             THEN 1 ELSE 0 END)
             / NULLIF(COUNT(delay_minutes), 0), 1) AS on_time_pct,
       ROUND(100.0 * SUM(CASE WHEN delay_minutes IS NULL THEN 1 ELSE 0 END)
             / COUNT(*), 1) AS cancellation_pct,
       ROUND(AVG(delay_minutes), 1) AS mean_delay_minutes
FROM trips GROUP BY route ORDER BY route
"""


def summarize(trips):
    with sqlite3.connect(":memory:") as db:
        db.execute("CREATE TABLE trips (route TEXT NOT NULL, delay_minutes INTEGER)")
        db.executemany("INSERT INTO trips VALUES (?, ?)", trips)
        return db.execute(QUERY).fetchall()


def main():
    print("TransitPulse | fictional route reliability report")
    print("Route | Scheduled | Completed | Cancelled | On-time % | Cancelled % | Mean delay (min)")
    for row in summarize(DEMO):
        print(" | ".join("N/A" if x is None else str(x) for x in row))
    print("Demonstration only; not real transit performance data.")


if __name__ == "__main__":
    main()
