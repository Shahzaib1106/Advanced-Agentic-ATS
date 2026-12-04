# Known Limitations

- MiniLM and cross-encoder pretrained inference is implemented lazily on CPU but has not run in this environment because optional weights/package are unavailable. No model is downloaded automatically.
- No labeled evaluation set is supplied. Ranking effectiveness, fairness, latency, significance, and costs have no empirical result yet.
- The recruiter dashboard is Streamlit and has no browser-driven end-to-end test. Job edit/archive and candidate deletion controls are not yet in the UI.
- Workflow agents are deterministic Python components, not autonomous LLM agents. The critic validates outputs; it does not independently reason with a generative model.
- Experience and education extraction are heuristic. Resume timelines are not converted into total years. Scores are decision support and require human review.
- Protected/contact detail filtering removes explicit labels/lines and common contact strings; it cannot guarantee removal of every proxy or implicit sensitive attribute. Never use this system as an automated hiring decision.
- Retention is admin report-only; no automatic purge or configurable audit-log retention task exists.
- User provisioning uses an interactive local CLI. Tokens are short-lived (60 minutes), but token refresh, password reset, rate limiting, lockout, and audit of failed logins are not implemented.
- SQLite startup migrations are additive but ad hoc, not versioned with Alembic. Production DB backup/recovery, multi-process embedding cache concurrency, and schema rollback are not implemented.
- Data deletion is tested on temporary DB/files. A filesystem cleanup failure after database commit is reported and audited but requires manual cleanup of the staged file.
- No saved screenshots or generated evaluation charts are included.
