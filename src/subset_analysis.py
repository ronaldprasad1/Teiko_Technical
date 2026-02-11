import sqlite3
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "loblaw_bio.db"

BASE_WHERE = """
WHERE
    subj.condition = 'melanoma'
    AND subj.treatment = 'miraclib'
    AND s.sample_type = 'PBMC'
    AND s.time_from_treatment_start = 0
"""

QUERIES = {
    "Samples per project": f"""
        SELECT subj.project, COUNT(DISTINCT s.sample_id) AS count
        FROM samples s
        JOIN subjects subj ON s.subject_id = subj.subject_id
        {BASE_WHERE}
        GROUP BY subj.project;
    """,

    "Responders vs Non-Responders": f"""
        SELECT subj.response, COUNT(DISTINCT subj.subject_id) AS count
        FROM samples s
        JOIN subjects subj ON s.subject_id = subj.subject_id
        {BASE_WHERE}
        GROUP BY subj.response;
    """,

    "Sex distribution": f"""
        SELECT subj.sex, COUNT(DISTINCT subj.subject_id) AS count
        FROM samples s
        JOIN subjects subj ON s.subject_id = subj.subject_id
        {BASE_WHERE}
        GROUP BY subj.sex;
    """
}

def main():
    conn = sqlite3.connect(DB_FILE)
    cursor = conn.cursor()

    for title, query, in QUERIES.items():
        print(f"\n{title}")
        print("-" * len(title))
        cursor.execute(query)
        for row in cursor.fetchall():
            print(f"{row[0]}: {row[1]}")

    conn.close()

if __name__ == "__main__":
    main()