# Gold Rush

Gold Rush is a deterministic browser game and agent environment about building a frontier settlement with an AI Prospector. It combines a three.js game, a headless contract simulator, replayable evidence, and a Prime Intellect `verifiers` environment in one system.

![The Gold Rush contract board](docs/media/contract-board.png)

The unusual part is not just the game. Gold Rush was developed as a solo-directed, AI-operated software factory: one human owner set product direction and acceptance criteria while specialized agents implemented, tested, reviewed, and integrated narrow slices. [AI Factory](docs/AI-FACTORY.md) explains that process and its limits.

## Run it

Gold Rush uses the Node version in `.nvmrc`.

```sh
npm ci
npm run dev
```

Open <http://127.0.0.1:5188>. Local play requires no account, API key, or online service.

Build the audited Frontier release with:

```sh
npm run build
```

## Run the agent environment

The same deterministic simulation can run without a browser. It emits newline-delimited observations and accepts arrays of standing orders.

```sh
node scripts/gr-sim.mjs \
  --contract the-claim \
  --seed e1-the-claim-01 \
  --policy idle
```

The Prime Intellect adapter turns a contract into a multi-turn environment with code-scored rewards and replay artifacts:

```sh
npm run test:verifiers
```

Start with [the environment package](env/goldrush-verifiers/README.md), the public [agent protocol](public/skill.md), and the deterministic [headless simulation](src/sim/HeadlessContractSim.ts).

## System shape

- The fixed-step simulation owns gameplay truth; rendering consumes it.
- Contracts define environments, observations, legal actions, and terminal conditions.
- Browser and headless execution share rules but keep explicit state boundaries.
- Run tapes and replay assays make outcomes reproducible instead of anecdotal.
- Economy and combat use single-writer ownership to keep concurrent changes reviewable.

The source contains systems for later eras, while this public snapshot ships the self-contained Frontier asset set. The release build fails if it emits later-era assets or references a missing concrete asset.

![The Prospector in the town square](docs/media/town-square.png)

## Authorship and release boundary

This is a curated public snapshot, not a conventional multi-contributor team repository. Robin directed the product, architecture, priorities, and acceptance decisions; AI agents performed most implementation and factory operations under that direction. See [PROVENANCE.md](PROVENANCE.md) for the exact boundary.

Private prompts, agent messages, task databases, operational logs, credentials, deployment state, and production data are intentionally absent. Their omission is a privacy and security boundary, not a claim that the project was created without process history.

Some source comments and in-game chronicle entries retain the identifiers of excluded reviews or benchmark records. They preserve the reasoning trail without publishing the private factory material behind it.

## Contributing and security

Focused issues and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) before changing simulation behavior or assets. Report vulnerabilities privately as described in [SECURITY.md](SECURITY.md).

## License

Source code, scripts, documentation, and text/data files are licensed under [GPL-3.0-or-later](LICENSE). Images, audio, 3D models, textures, and screenshots are excluded from that grant and remain under the separate [media asset notice](ASSET-LICENSE).
