import sqlite3
from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu
from statsmodels.stats.multitest import multipletests

BASE_DIR = Path(__file__).resolve().parent.parent
DB_FILE = BASE_DIR / "loblaw_bio.db"

QUERY = """
WITH totals AS (
    SELECT
        cc.sample_id,
        SUM(cc.count) AS total_count
    FROM cell_counts cc
    GROUP BY cc.sample_id
),
frequencies AS (
    SELECT
        s.sample_id,
        subj.response,
        s.sample_type,
        subj.condition,
        subj.treatment,
        cc.cell_type,
        (cc.count * 100.0 / t.total_count) AS percentage
    FROM cell_counts cc
    JOIN totals t ON cc.sample_id = t.sample_id
    JOIN samples s ON cc.sample_id = s.sample_id
    JOIN subjects subj ON s.subject_id = subj.subject_id
)
SELECT *
FROM frequencies
WHERE
    condition = 'melanoma'
    AND treatment = 'miraclib'
    AND sample_type = 'PBMC'
    AND response IN ('yes', 'no');
"""

def main():
    conn = sqlite3.connect(DB_FILE)
    df = pd.read_sql_query(QUERY, conn)
    conn.close()

    cell_types = df["cell_type"].unique()

    print("Statistical comparison: responders vs non-responders\n")

    p_values = []
    cells = []

    for cell in cell_types:
        responders = df[(df.cell_type == cell) & (df.response == "yes")]["percentage"]
        non_responders = df[(df.cell_type == cell) & (df.response == "no")]["percentage"]
        stat, p = mannwhitneyu(responders, non_responders, alternative="two-sided")
        p_values.append(p)
        cells.append(cell)

        # Boxplot
        plt.figure()
        plt.boxplot(
            [responders, non_responders],
            tick_labels=["Responders", "Non-Responders"]
        )
        plt.title(f"{cell} relative frequency (%)")
        plt.ylabel("Percentage")
        plt.tight_layout()
        plt.savefig(f"boxplot_{cell}.png")
        plt.close()

    reject, p_corrected, _, _ = multipletests(p_values, method="fdr_bh")

    print("\nSignificant differences (p < 0.05, FDR-corrected):")
    for cell, p_raw, p_adj, sig in zip(cells, p_values, p_corrected, reject):
        print(f"{cell:12s} p={p_raw:.4f}  adj-p={p_adj:.4f}  {'*' if sig else ''}")


if __name__ == "__main__":
    main()