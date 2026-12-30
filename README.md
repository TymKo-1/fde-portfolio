# Tymofii Kovalovskyi | FDE portfolio

**Early-career AI engineering / business analysis / customer-facing delivery**  
Ukraine · open to fully remote entry-level Forward Deployed Engineer opportunities

This portfolio shows how I approach ambiguous business problems, evidence-driven implementation and reliable handoffs. My background combines international B2B software sales, completed Laba Business Analyst in IT training, and independent AI-assisted engineering and analytics projects.

## Start here: customer workflow triage

A **runnable, AI-assisted portfolio reconstruction** of patterns used in my private lead-scoring MVP. The public implementation is freshly written for this portfolio; it is not the original client's code or a production deployment. All seven bundled accounts and model annotations are fictional. No third-party data, API keys, customer contacts, or original private source code are included.

| Problem | Approach | Evidence |
|---|---|---|
| A team needs to prioritize accounts from imperfect evidence without blindly trusting an AI score. | Validate input; accept only a structured annotation; calculate an auditable rule-based score; route uncertain or invalid items to a human. | [Runnable Python demo](triage.py), [synthetic fixtures](examples/), [10 workflow unit tests](tests/test_triage.py), [example output](examples/expected_output.csv). |

```mermaid
flowchart LR
  A[Synthetic account evidence] --> B[Input validation]
  M[Simulated model annotation] --> C[Contract validation]
  B --> D[Deterministic decision rules]
  C --> D
  D --> E[CSV review queue]
  E --> F[Human review and approval]
```

### Run it locally

Python 3.10+; standard library only. No external service, model account, or payment needed.

```bash
python3 triage.py --input examples/synthetic_accounts.csv \
  --annotations examples/simulated_model_annotations.json \
  --output output/review_queue.csv
python3 -m unittest discover -s tests -v
```

The expected fixture outcome: one high-priority candidate, one medium, one rejected, and four routed to review because evidence, confidence, model output or source data did not meet the decision standard. All rows require human approval; the demo never initiates outreach.

## Second demo: aggregate-only data quality

The [salary quality validator](salary_quality.py) reconstructs the input-validation stage of Ukraine Salary Analytics using a [seven-row synthetic CSV](examples/synthetic_salary.csv). It checks shape, missing fields, exact duplicates, salary formats, age ranges and raw SHA-256. It only emits aggregate counts, never individual salary rows.

```bash
python3 salary_quality.py --input examples/synthetic_salary.csv \
  --output output/salary_quality.json
```

[Expected aggregate report](examples/salary_quality_expected.json) · [4 additional tests](tests/test_salary_quality.py). Total: 14 automated tests across both demos.

## Selected case studies

1. [AI-assisted lead-scoring MVP](docs/lead-scoring.md) — private Python project using web capture, LLM text/vision analysis and deterministic scoring; 174 company-level review packages observed in project artifacts.
2. [Ukraine Salary Analytics](docs/salary-analytics.md) — source onboarding and data quality work on 14,361 survey responses × 40 fields, with integrity checks and reproducible documentation.
3. [Twyne Moments — commercial iOS product](docs/mobile-prototype.md) — [published paid App Store app](https://apps.apple.com/us/app/twyne-moments/id6754911019); AI-assisted React Native / Expo development, release troubleshooting, go-to-market and monetization strategy.

## Delivery approach

- **Discover:** clarify workflow, stakeholders, measurable outcome and constraints before choosing tooling.
- **Build:** use deterministic validation and business rules where appropriate; use AI to assist rather than silently authorize decisions.
- **Evaluate:** test expected, missing, malformed, duplicate and low-confidence inputs.
- **Handoff:** define what humans review, provide readable outputs and document known limitations.

### Scope and attribution

The private projects are summarized at a non-confidential level; I can explain the implementation and decisions in an interview. The runnable public demo was created with AI assistance for this portfolio, with synthetic input and simulated model output. It demonstrates the design and testing approach rather than claiming prior commercial deployment, live model performance, or independent authorship of every line. My current focus is strengthening Python, API integration, evaluation, RAG and agent orchestration fundamentals.
