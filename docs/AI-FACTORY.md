# The Gold Rush AI factory

Gold Rush is both a game and an experiment in directing AI agents through a long-lived software project. The goal was not maximal autonomous output. The goal was to make agent work inspectable, reproducible, and subject to human authority.

## Control model

Robin acted as product owner and director: defining the world, choosing priorities, resolving ambiguity, judging play, and accepting or rejecting results. AI agents handled most implementation, testing, review, and operational bookkeeping. This was one human directing an agent factory, not a hidden human development team.

```mermaid
flowchart LR
    H[Human objective and constraints] --> T[Bounded task contract]
    T --> I[Agent implementation]
    I --> G[Deterministic and behavioral gates]
    G --> E[Evidence and review]
    E -->|accepted| M[Integrated product]
    E -->|rejected| T
    M --> O[Environment observation]
    O --> A[Agent standing orders]
    A --> V[Simulator and verifier]
    V --> O
    V --> R[Reward, trace, and replay]
```

The factory and the product use the same principle: an agent may propose an action, but a contract decides whether it is legal and evidence decides whether it worked.

## Concepts that transfer beyond games

### Environment contracts

A Gold Rush contract supplies a world, seed, constraints, observations, actions, and a terminal condition. The browser presents those rules to a person; `scripts/gr-sim.mjs` presents them as NDJSON to an agent. `env/goldrush-verifiers/` adapts the same boundary to Prime Intellect's multi-turn environment API.

The important split is between declared state and presentation. An evaluator can score what the simulation did without trusting an agent's explanation of what it did.

### Verifiers and evidence

Success is code-scored from terminal state. Auxiliary measurements such as waves, gold, and elapsed time remain visible without being allowed to impersonate the primary objective. The verifier tests include a deliberately plausible but false self-report to prove that reward follows environment state rather than model prose.

### Replays instead of anecdotes

Agent orders, observations, terminal outcomes, and simulator diagnostics are retained as a run tape. `scripts/assay-replay-agent.mjs` replays that tape through the engine that produced it and compares the resulting state. This makes a claimed success independently checkable and exposes cross-engine differences instead of smoothing them over.

## Three representative cases

### 1. Browser game to RL environment

The first boundary was making the simulation independent of visual timing. `src/sim/HeadlessContractSim.ts` runs fixed steps and publishes the same public observation schema used by the agent door. The Prime adapter then owns only process lifecycle, turn exchange, reward, cleanup, and artifacts. It does not reimplement the game.

This is the smallest reusable seam: one simulator, multiple harnesses.

### 2. Determinism with honest engine boundaries

Browser and headless execution do not silently claim byte-identical worlds. Their engine identity travels with run evidence, and the replay assay uses the matching engine. A mismatch is reported as a boundary violation rather than accepted as close enough.

The result is stronger than a golden screenshot: inputs, state transitions, and terminal facts can be replayed.

### 3. Multi-agent changes without shared ownership

Concurrent agents are useful only when they cannot casually overwrite the same truth. Gold Rush assigns single writers to high-risk state, gives each task a narrow file boundary, and requires tests plus evidence before integration. Human judgment remains mandatory for design, canon, spending, credentials, and publication.

This is intentionally conservative. Throughput comes from independent slices, not from letting every agent edit everything.

## What this is not

Gold Rush is not an RL training stack, and the game itself is not evidence of frontier-model research. It is evidence of agent-systems engineering: environment design, tool boundaries, deterministic evaluation, trace retention, failure analysis, and human control over long-horizon work. The `verifiers` package is the direct RL/evaluation bridge.

## Public evidence boundary

This snapshot publishes the product code, deterministic runner, verifier adapter, focused tests, and enough assets to build the Frontier release. It does not publish raw prompts, private messages, operational databases, deployment state, production data, or the factory's full internal history.

That boundary favors inspectable technical evidence over a data dump. [PROVENANCE.md](../PROVENANCE.md) records how the snapshot relates to the private development archive.
