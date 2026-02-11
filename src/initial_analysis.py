import sqlite3
from pathlib import Path
import csv

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "loblaw_bio.db"

QUERY = """
WITH totals AS (
    SELECT
        sample_id,
        SUM(count) AS total_count
    FROM cell_counts
    GROUP BY sample_id
)
SELECT
    c.sample_id AS sample,
    t.total_count,
    c.cell_type AS population,
    c.count,
    ROUND(c.count * 100.0 / t.total_count, 2) AS percentage
FROM cell_counts c
JOIN totals t
    ON c.sample_id = t.sample_id
ORDER BY c.sample_id, c.cell_type;
"""

def main():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    cursor.execute(QUERY)
    rows = cursor.fetchall()

    output_file = BASE_DIR / "cell_frequency.csv"

    with open(output_file, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(["sample", "total_count", "population", "count", "percentage"])
        writer.writerows(rows)

    print(f"Results written to {output_file}")

    conn.close()

if __name__ == "__main__":
    main()