# Contributing to Gold Rush

Gold Rush accepts focused changes that preserve deterministic behavior and keep human review possible.

## Principles

- The simulation is the gameplay source of truth; rendering does not mutate it.
- Economy and damage each have one owning system.
- Prefer one narrow, testable behavior change over a broad refactor.
- Frontier technology can be strange and advanced, but never becomes realistic firearms.
- Player-visible work must remain readable on desktop and narrow screens.

The product and art principles live in [docs/GOLD_RUSH_BRIEF.md](docs/GOLD_RUSH_BRIEF.md). The agent and evaluation architecture lives in [docs/AI-FACTORY.md](docs/AI-FACTORY.md).

## Local checks

```sh
npm ci
npm test
npm run build
```

Run `npm run test:verifiers` when changing the Prime environment. Explain the behavior being protected, not only which files changed.

## Assets

Do not add an asset without provenance and redistribution rights. Record its origin, generation or authoring method, transformations, and intended grant in [ASSETS.md](ASSETS.md). Never add private conversations, credentials, local runtime state, or production data as evidence.

## Security

Do not disclose vulnerabilities in a public issue. Follow [SECURITY.md](SECURITY.md).
