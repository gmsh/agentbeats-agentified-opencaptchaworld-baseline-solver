# Agentified OpenCaptchaWorld Benchmark Purple Agent (Baseline Solver)

This repo is a baseline solver implementation ("purple agent") of the Agentified OpenCaptchaWorld Benchmark (https://github.com/gmsh/agentified-opencaptchaworld), adapted to the default A2A agent template.
The original template README has been preserved as `README.template.md`.

## What This Agent Does

The agent accepts OpenCaptchaWorld puzzle URLs (from the judge) and returns a JSON answer.

The included pseudo purple agent supports two modes:

**Fixed Mode** (default):
```bash
--mode fixed
```
- Returns same answer for all puzzles of each type
- Achieves ~13% accuracy (62/463 puzzles)
- Demonstrates naive baseline without vision models or browser automation tools

**Ground Truth Mode**:
```bash
--mode ground_truth
```
- Returns correct answers from pre-loaded metadata
- Achieves 100% accuracy (463/463 puzzles)
- Used to verify the correctness of the judge's answer evaluation logic

## Implementing Your Own Solver

Replace the pseudo agent with a real solver that:
- Uses browser automation (Playwright, Selenium) to interact with puzzles
- Employs vision-enabled LLMs to analyze puzzle images
- Implements puzzle-specific solving strategies
- Handles different interaction types (clicks, swaps, rotations, etc.)

The solver must implement the A2A protocol and accept puzzle URLs via HTTP.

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
