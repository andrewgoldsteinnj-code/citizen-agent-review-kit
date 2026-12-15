# Citizen agent review kit: rules for Claude Code

Read DECISIONS.md before starting work. Log finished work in PROGRESS.md.

## Rules
- Build fresh. No forms, policies, reviews or client details from any company or college. Builders, teams and agents in samples are fictional and named "Sample Builder".
- No secrets ever. Never commit keys, tokens or .env files.
- Standard library only. Ask Andrew before adding a dependency or anything that costs money.
- Tier logic lives in `kit/review.py` and has tests. Change the test with the rule. Higher tiers must require everything lower tiers do.
- A builder's claim cannot create a control the intake answers contradict. Keep that test.
- `examples/` are generated from `samples/`. A test checks they are current.
- Do not cite NIST, ISO, EU AI Act or other frameworks unless checked against the source. If not checked, say so.
- Plain writing: no em dashes, no filler. A test checks the em dash rule.
- The README says it was built with Claude Code and reviewed by Andrew Goldstein, and lists known limits.
- Andrew reviews and merges every change. Small and done beats big. New ideas go in NEXT.md.

## Workflow
- Work on a feature branch and open a draft PR. Never push to main.
- Tests must pass before finishing: `python -m pytest -q`.
- Before every push or PR, run `scripts/check.sh` and paste its summary block into the PR description. GitHub Actions may be unavailable, so don't rely on it.
- Dev tools: `pip install -r requirements-dev.txt`.
