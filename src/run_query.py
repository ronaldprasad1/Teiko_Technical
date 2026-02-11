import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "loblaw_bio.db"

conn = sqlite3.connect(DB_FILE)
cursor = conn.cursor()

query = """
SELECT
    ROUND(AVG(cc.count), 2) AS avg_b_cells
FROM cell_counts cc
JOIN samples s ON cc.sample_id = s.sample_id
JOIN subjects subj ON s.subject_id = subj.subject_id
WHERE
    subj.condition = 'melanoma'
    AND subj.sex = 'M'
    AND subj.response = 'yes'
    AND subj.treatment = 'miraclib'
    AND s.sample_type = 'PBMC'
    AND s.time_from_treatment_start = 0
    AND cc.cell_type = 'b_cell';
"""

cursor.execute(query)
result = cursor.fetchone()

print("Average B cell count:", result[0])

conn.close()
