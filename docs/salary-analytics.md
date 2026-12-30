# Case study: Ukraine Salary Analytics

**Problem.** Before analyzing a survey, establish what one record means, whether source data are intact, and which fields are safe for later analysis.

**Source.** [DOU public salary survey data](https://github.com/devua/csv), summer 2026. The private project successfully loaded 14,361 published survey rows across 40 columns using Python and Pandas. It recorded the source and file integrity hash, inspected types and missing values, and created a field-level data dictionary. Salary and bonus values need numeric-format validation; the raw file remained unchanged.

**Result.** A documented onboarding workflow, not a completed predictive model or a final salary insight report. A published survey response is not necessarily a unique person; missing values may be legitimate rather than errors.

**Relevance to FDE.** Enterprise AI systems depend on correct ingestion, schema understanding, source validation and clear documentation. The next stage is detailed data quality assessment, then exploratory analysis and visualization.

The source is credited, and no raw rows, private notebooks or respondent data have been copied into this public portfolio.

**Public demonstration:** [aggregate-only data quality validator](../salary_quality.py), [synthetic CSV](../examples/synthetic_salary.csv), [expected report](../examples/salary_quality_expected.json) and [tests](../tests/test_salary_quality.py). The code is a freshly written, AI-assisted portfolio reconstruction. It is not the old notebook or a copy of row-level data.

The validator was also run locally against the original published DOU file (14,361 × 40). Under these limited checks it reported zero malformed or exact duplicate rows and zero missing/invalid values in the selected salary-income and age fields. This is a new portfolio validation run, not evidence that all 40 fields are clean or that every response represents a unique person. Only aggregate outcomes are described.
