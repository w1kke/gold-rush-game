# Gold Rush taskset for Verifiers v1

This package exposes the deterministic Gold Rush simulator as a native `verifiers.v1` taskset and environment. The model receives a contract view, replies with a JSON array of Standing Orders, and continues until the settlement is secured or the rider falls.

The environment scores `secured` directly from simulator state. `waves`, `gold`, and `timeMs` are metrics, not alternate paths to reward. Each trace retains a `goldrush_tape` containing observations, orders, the terminal outcome, and simulator diagnostics.

## Local check

From the repository root:

```bash
npm run test:verifiers
```

This creates an isolated Python 3.11–3.13 environment, installs the pinned `verifiers` 0.3.1 release, and runs the package tests. Node.js 20 or newer is also required because the environment delegates game rules to `scripts/gr-sim.mjs` instead of reimplementing them in Python.

## Evaluation

After running the local check, authenticate the model provider and run from the repository root:

```bash
env/goldrush-verifiers/.venv/bin/eval goldrush \
  -n 1 -r 1 \
  --model openai/gpt-4.1-mini \
  --no-serve --no-rich
```

The frozen taskset contains ten Trail tasks across The Dry Gulch and The Claim. Taskset config can filter `contracts` and `seeds` without changing the evaluation rows.

The current package is intentionally local-first. A hosted Prime runtime also needs the Node runner and its TypeScript game modules packaged into the runtime image; that deployment layer is not claimed here.
