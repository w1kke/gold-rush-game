# Provenance and authorship

## Authorship

Gold Rush was directed by Robin as a solo product owner working with AI agents. Robin set product direction, architecture constraints, priorities, acceptance criteria, and final judgments. Claude- and Codex-based agents performed most implementation, testing, review, and factory operations under that direction.

Git author names in the private development archive identify agent roles and orchestrators; they do not represent a conventional team of human contributors.

## Snapshot origin

This public tree was curated on 2026-08-26 from private Gold Rush source commit `9b4c6426d`. Public-specific changes make the Frontier build self-contained, remove production-only configuration, and document the agent/evaluation architecture.

The snapshot uses a positive allowlist. It includes the game source, public agent protocol, headless simulator, verifier adapter, selected tests, and the runtime assets required by the public Frontier build.

It deliberately excludes:

- private prompts and agent conversations;
- task, review, and operational databases;
- factory logs and raw run archives;
- credentials, local runtime state, and deployment identifiers;
- production account, multiplayer, telemetry, and standings data;
- source-art experiments and rejected generations not needed by the release.

The private archive remains the durable development record. This repository is the reviewable product and systems-engineering artifact.
