import sqlite3
import csv
from pathlib import Path

DB_FILE = "loblaw_bio.db"
CSV_FILE = "cell-count.csv"

def initialize_db(conn):
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS subjects (
        subject_id TEXT PRIMARY KEY,
        project TEXT,
        condition TEXT,
        age INTEGER,
        sex TEXT,
        treatment TEXT,
        response TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS samples (
        sample_id TEXT PRIMARY KEY,
        subject_id TEXT,
        sample_type TEXT,
        time_from_treatment_start REAL,
        FOREIGN KEY (subject_id) REFERENCES subjects(subject_id)
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS cell_counts (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        sample_id TEXT,
        cell_type TEXT,
        count INTEGER,
        FOREIGN KEY (sample_id) REFERENCES samples(sample_id)
    )
    """)

    conn.commit()

def load_csv(conn):
    cursor = conn.cursor()

    with open(CSV_FILE, newline="") as f:
        reader = csv.DictReader(f)

        for row in reader:

            cursor.execute("""
                INSERT OR IGNORE INTO subjects (
                    subject_id, project, condition, age, sex, treatment, response
                ) VALUES (?, ?, ?, ?, ?, ?, ?)
            """, (
                row["subject"],
                row["project"],
                row["condition"],
                int(row["age"]),
                row["sex"],
                row["treatment"],
                row["response"],
            ))

            cursor.execute("""
                INSERT OR IGNORE INTO samples (
                    sample_id, subject_id, sample_type, time_from_treatment_start
                ) VALUES (?, ?, ?, ?)
            """, (
                row["sample"],
                row["subject"],
                row["sample_type"],
                float(row["time_from_treatment_start"]),
            ))

            cell_types = [
                "b_cell",
                "cd8_t_cell",
                "cd4_t_cell",
                "nk_cell",
                "monocyte",
            ]

            for cell_type in cell_types:
                cursor.execute("""
                    INSERT INTO cell_counts (sample_id, cell_type, count)
                    VALUES (?, ?, ?)
                """, (
                    row["sample"],
                    cell_type,
                    float(row[cell_type]),
                ))

    conn.commit()

def main():
    db_path = Path(DB_FILE)
    conn = sqlite3.connect(db_path)

    initialize_db(conn)
    load_csv(conn)

    conn.close()

    print(f"Database created and populated: {DB_FILE}")

if __name__ == "__main__":
    main()