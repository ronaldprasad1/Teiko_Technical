import sqlite3
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from scipy.stats import mannwhitneyu
from pathlib import Path

DB_FILE = "loblaw_bio.db"

st.set_page_config(page_title="Immune Cell Analysis", layout="wide")

st.title("Immune Cell Population Analysis")
st.write("Clinical trial analysis for miraclib response in melanoma patients")

# --- Load data ---
@st.cache_data
def load_data():
    conn = sqlite3.connect(DB_FILE)
    query = """
    WITH totals AS (
        SELECT sample_id, SUM(count) AS total_count
        FROM cell_counts
        GROUP BY sample_id
    )
    SELECT
        s.sample_id,
        subj.project,
        subj.condition,
        subj.sex,
        subj.response,
        subj.treatment,
        s.sample_type,
        s.time_from_treatment_start,
        cc.cell_type,
        (cc.count * 100.0 / t.total_count) AS percentage
    FROM cell_counts cc
    JOIN totals t ON cc.sample_id = t.sample_id
    JOIN samples s ON cc.sample_id = s.sample_id
    JOIN subjects subj ON s.subject_id = subj.subject_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()
    return df

df = load_data()

# --- Sidebar filters ---
st.sidebar.header("Filters")

cell_type = st.sidebar.selectbox(
    "Immune Cell Population",
    sorted(df["cell_type"].unique())
)

baseline_only = st.sidebar.checkbox("Baseline only (time = 0)", value=True)

filtered = df[
    (df.condition == "melanoma") &
    (df.treatment == "miraclib") &
    (df.sample_type == "PBMC") &
    (df.cell_type == cell_type)
]

if baseline_only:
    filtered = filtered[filtered.time_from_treatment_start == 0]

# --- Display summary ---
st.subheader(f"{cell_type} Relative Frequencies")

col1, col2 = st.columns(2)

responders = filtered[filtered.response == "yes"]["percentage"]
non_responders = filtered[filtered.response == "no"]["percentage"]

with col1:
    st.write("### Sample counts")
    st.write(f"Responders: {len(responders)}")
    st.write(f"Non-responders: {len(non_responders)}")

with col2:
    if len(responders) > 0 and len(non_responders) > 0:
        stat, p_value = mannwhitneyu(responders, non_responders, alternative="two-sided")
        st.write("### Statistical test")
        st.write(f"Mann–Whitney U p-value: **{p_value:.4f}**")
    else:
        st.write("Not enough data for statistical comparison.")

# --- Boxplot ---
st.subheader("Responder vs Non-responder Comparison")

fig, ax = plt.subplots()
ax.boxplot(
    [responders, non_responders],
    tick_labels=["Responders", "Non-Responders"],
    showfliers=False
)
ax.set_ylabel("Relative Frequency (%)")
ax.set_title(cell_type)

st.pyplot(fig)

# --- Data table ---
with st.expander("Show underlying data"):
    st.dataframe(filtered)
