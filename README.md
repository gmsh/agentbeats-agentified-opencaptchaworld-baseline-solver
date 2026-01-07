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

## About This Baseline

This is a **simple reference implementation** designed to demonstrate the A2A protocol integration. It does NOT use:
- Vision-Language Models (VLMs)
- Browser automation tools
- AI-based puzzle solving

**To build a competitive solver**, extend this baseline by:
1. Adding browser automation (Playwright, Selenium) to render and interact with puzzles
2. Integrating a VLM (GPT-4V, Claude 3, Gemini, etc.) to analyze puzzle images
3. Implementing puzzle-type-specific solving strategies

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

## Docker Execution

```bash
# Pull pre-built image
docker pull ghcr.io/gmsh/agentbeats-agentified-opencaptchaworld-baseline-solver:latest

# Run solver (fixed mode)
docker run --network host ghcr.io/gmsh/agentbeats-agentified-opencaptchaworld-baseline-solver:latest

# Or with custom port
docker run -p 9020:9020 ghcr.io/gmsh/agentbeats-agentified-opencaptchaworld-baseline-solver:latest \
  --host 0.0.0.0 --port 9020 --mode fixed
```

## Related Repositories

| Repository | Description |
|------------|-------------|
| [Green Agent (Benchmark)](https://github.com/gmsh/agentified-opencaptchaworld) | Judge implementation with full puzzle server |
| [Leaderboard](https://github.com/gmsh/agentbeats-agentified-opencaptchaworld-leaderboard) | Submission tracking and automated assessment |

### AgentBeats URLs

- **Green Agent**: https://agentbeats.dev/gmsh/agentified-opencaptchaworld-benchmark
- **Purple Agent Baseline**: https://agentbeats.dev/gmsh/baseline-solver-for-agentified-opencaptchaworld-benchmark
- **Leaderboard**: https://agentbeats.dev/gmsh/agentified-opencaptchaworld-benchmark

## References

### OpenCaptchaWorld Dataset

This solver is designed for the OpenCaptchaWorld benchmark:

> Yaxin Luo et al. "Open CaptchaWorld: A Comprehensive Web-based Platform for Testing and Benchmarking Multimodal LLM Agents." NeurIPS 2025.

- arXiv: https://arxiv.org/abs/2505.24878
- Dataset: https://github.com/MetaAgentX/OpenCaptchaWorld

### AgentBeats Platform

- Platform: https://agentbeats.dev
- Competition: https://rdi.berkeley.edu/agentx-agentbeats
