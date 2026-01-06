# OpenCaptchaWorld Purple Agent (Baseline Solver)

This repo is a baseline solver implementation ("purple agent") adapted to the default A2A agent template.
The original template README has been preserved as `README.template.md`.

## What This Agent Does

The agent accepts OpenCaptchaWorld puzzle URLs (from the judge) and returns a JSON answer.
It supports two modes:

- `fixed`: Naive baseline with hardcoded answers (fast, low accuracy).
- `ground_truth`: Reads answers from `src/pseudo_purple_data` (used to verify judge logic).

## Running Locally

```bash
# Install dependencies
uv sync

# Run the solver (fixed baseline)
uv run src/server.py --host 0.0.0.0 --port 9020 --mode fixed

# Or run in ground truth mode (only for validating the judge logic)
# uv run src/server.py --host 0.0.0.0 --port 9020 --mode ground_truth
```

## Notes

- The `ground_truth` mode expects answer files under `src/pseudo_purple_data/`.
- The agent card is exposed at `/.well-known/agent-card.json`.
