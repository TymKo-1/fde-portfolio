# Case study: AI-assisted lead-scoring MVP

**Context.** In B2B business development, qualification can require reviewing a company's website, product imagery, and evidence of business fit. The project explored whether a repeatable workflow could structure those signals without replacing human judgment.

**Prototype.** The private project contains Python modules for crawling websites with Playwright, parsing text and images, inspecting image quality, optional OpenAI text/vision analysis with JSON outputs, deterministic weighted scoring, error handling, and CSV review exports. The local project contains 174 company-level review folders with summaries, image metrics and source extracts. That is a count of generated artifacts, not a claim of 174 converted customers or validated AI accuracy.

**Engineering considerations.** Model output is uncertain; deterministic fallback, source evidence, confidence indicators, and manual review are useful controls. Incomplete crawling or ambiguous imagery should not silently produce a final lead decision.

**Public evidence.** The [offline triage demo](../triage.py) independently reconstructs the decision and validation pattern using fictional accounts and simulated model annotations. Its test suite checks malformed inputs, missing evidence, ambiguous model output, duplicate records and deterministic thresholds. It is not the original private workflow, does not call an API, and does not automate outreach.

**Next step.** A production implementation would need representative ground truth, measured precision/recall, permissions for each source, monitored failure rates and a review queue integrated into the actual business process.
