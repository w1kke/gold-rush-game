# Asset provenance and licensing boundary

Gold Rush separates code licensing from media licensing because software, images, audio, and 3D models have different provenance and reuse expectations.

## Included families

- `assets/processed/` contains project-specific illustrated runtime derivatives produced through AI-assisted generation and deterministic extraction or optimization.
- `assets/audio/` contains project-specific generated audio and runtime manifests.
- `assets/pilots/` contains project-specific generated or procedurally authored 3D models used by the Frontier release.
- `assets/contracts/`, `assets/layer-contracts/`, and `assets/charters/` contain original project data and narrative contracts.
- `docs/media/` contains screenshots rendered from Gold Rush.

No third-party stock asset is intentionally included in this snapshot. That statement is a release-boundary assertion, not permission to import unrelated media without review.

## License

Media files are excluded from the repository's GPL grant and remain under the [Gold Rush Media Asset Notice](ASSET-LICENSE). Source code, scripts, documentation, and text/data files use `GPL-3.0-or-later`.

Every future asset contribution must record its author or generator, source, transformations, and redistribution rights. Service credentials, private prompts, paid-account records, and rejected source generations do not belong in this repository.
