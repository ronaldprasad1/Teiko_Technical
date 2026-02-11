Steps to run code:
    1. python3 load_data.py
    2. python3 src/initial_analysis.py
    3. python3 src/statistical_analysis.py
    4. python3 src/subset_analysis.py

To use the interactive dashboard run the following command in root directory:
    streamlit run dashboard.py

The database uses three tables: subjects, samples, and cell_counts.
    subjects: stores participant-level information (project, condition, age, sex, treatment, response).
    samples: stores individual biological samples, linked to subjects, including sample type and timepoint.
    cell_counts: stores immune cell measurements for each sample, one row per cell type.
This normalized design avoids data duplication, ensures integrity through foreign keys, and supports flexible analytics such as computing relative frequencies, comparing responders vs non-responders, and filtering by project, timepoint, or sample type. It scales efficiently to hundreds of projects, thousands of samples, and multiple assays, since subjects and samples are stored once, and large measurement tables can be indexed for fast queries.

Each part of the project got its own script.
    1. load_data.py: handles database and CSV ingestion
    2. initial_analysis.py: computes relative frequencies
    3. statistical_analysis.py: performs responder vs non-responder comparisons
    4.subset_analysis.py: handles baseline and demographic queries
    5. dashboard.py: provides an interactive dashboard to explore all results
This modular structure keeps each step focused, reproducible, and easy to extend. It also allows the workflow to scale to larger datasets or additional analyses without affecting other components.

run_query.py was a helper module to find the average number of B cells for responders at time=0 based on Melanoma males.
It can be run using: python3 src/run_query.py

required packages:
    pandas
    sqlite3         
    matplotlib      
    scipy           
    streamlit
    pathlib
    statsmodels
    
