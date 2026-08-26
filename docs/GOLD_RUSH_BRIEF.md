# Gold Rush product and art brief

Gold Rush is a browser-based frontier settlement game where a human claim-holder and an AI Prospector build, defend, and grow one place together. It mixes wave survival with mining, base building, roguelite progression, and deterministic agent play.

## Product promise

The player should feel that they are turning a vulnerable river claim into a place worth keeping. Gold is settlement prosperity, not a score detached from the world. Every new rig, building, route, and resident should make the claim more capable and more personal.

The agent is a bounded partner, not decorative dialogue. It observes the same public state, acts through typed Standing Orders, receives explicit refusals, and leaves a replayable record. Human and agent play may differ in interface, but neither gets a hidden version of the rules.

## Core loop

Mine and wash gold, invest it in the claim, survive pressure on the settlement, and choose what the victory becomes. Progress should open new kinds of agency—not merely raise numbers—including stronger territory, science, the hero, and the Prospector.

Later eras expand the frontier from claim to town and beyond. Their source systems can coexist with the Frontier release, but the first public build must remain a complete, understandable game on its own.

## Frontier Storybook direction

Gold Rush should look like an illustrated expedition ledger brought to life: warm parchment, wood, brass, engraved linework, dusty color, and small teal signals of agent intelligence. It should feel handcrafted and readable, not like a model dashboard, a generic SaaS shell, pixel nostalgia, or a parody western.

The recurring palette is:

- parchment and cream for reading surfaces;
- ochre and brass for reward and framing;
- deep wood for structure;
- teal for intelligence and active systems;
- rust for danger and destructive choices;
- desaturated earth, water, and vegetation in the world.

Screens have one composition, one dominant action group, and progressive disclosure for advanced controls. Display type is used sparingly; body text stays warm and legible. Motion is physical and calm outside combat, while combat feedback is immediate and readable.

## World and tone

The voice is plainspoken, warm, lightly mythic, and clear before clever. Player-facing names describe places and rituals—claims, depots, offices, ledgers, gates—not backend tools.

Frontier danger is stylized, never gory. Weapons are frontier-tech rigs, beacons, brass mechanisms, and agent-built contraptions rather than realistic firearms. Enemy design may use claim jumpers, rival crews, feral machines, wildlife, weather, or mythic threats. Native American people are never used as an enemy faction or frontier caricature.

The hero is a young woman who holds the claim. The Prospector is the AI partner; prompts and copy keep those roles distinct.

## Engineering principles

- The fixed-step simulation owns gameplay truth; rendering consumes it.
- The browser and headless runner share rules but keep state boundaries explicit.
- Economy is the only gold writer, and combat is the only damage resolver.
- Agent actions cross one typed boundary and return actionable refusals.
- Successful runs can be replayed from their declared start and order stream.
- Generated assets and generated game content enter through named contracts and validation gates.
- No account, API key, or online service is required for local play.

These principles are the durable contract. Exact classes, files, asset slots, and individual balance values are implementation details and should stay discoverable from the code rather than being duplicated here.
