import assert from 'node:assert/strict';
import { spawn, spawnSync } from 'node:child_process';
import { mkdtempSync, readFileSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import test from 'node:test';

test('a generated agent tape replays to its recorded outcome and hash', async () => {
  const directory = mkdtempSync(join(tmpdir(), 'gold-rush-replay-'));
  try {
    const tapePath = join(directory, 'tape.json');
    const outcome = await ride(['--contract', 'the-claim', '--seed', 'e1-the-claim-02', '--tape', tapePath]);
    assert.equal(outcome.secured, true);

    const tape = JSON.parse(readFileSync(tapePath, 'utf8'));
    const run = spawnSync(process.execPath, ['scripts/assay-replay-agent.mjs', tapePath], {
      cwd: process.cwd(),
      encoding: 'utf8',
      timeout: 240_000,
    });
    assert.equal(run.status, 0, run.stderr);

    const replay = JSON.parse(run.stdout.trim());
    assert.equal(replay.eventLogHash, tape.eventLogHash);
    assert.deepEqual(replay.outcome, {
      secured: tape.outcome.secured,
      waves: tape.outcome.waves,
      gold: tape.outcome.gold,
      timeAlive: tape.outcome.timeAlive,
    });
  } finally {
    rmSync(directory, { recursive: true, force: true });
  }
});

const FORT = {
  sentry_beacon: {
    at: [{ x: 0, z: 13 }, { x: 0, z: 11 }, { x: 3, z: 12 }, { x: -3, z: 12 }],
    cost: [25, 35, 45, 55],
  },
  turret: {
    at: [{ x: 4, z: 14 }, { x: -4, z: 14 }, { x: 4, z: 10 }, { x: -4, z: 10 }],
    cost: [50, 70, 95, 125],
  },
};

function ordersFor(view) {
  if (view.now.pendingSecure) return [{ verb: 'SECURE_CHOICE', choice: 'bank' }];
  if (view.now.pendingOffer?.[0]) return [{ verb: 'PICK_UPGRADE', id: view.now.pendingOffer[0].id }];
  const orders = [];
  for (const [kind, plan] of Object.entries(FORT)) {
    for (let index = view.now.works.byKind[kind] ?? 0; index < plan.at.length; index += 1) {
      orders.push({ verb: 'BUILD', what: kind, where: plan.at[index], when: { goldGte: plan.cost[index] } });
    }
  }
  for (const seam of view.now.seams.filter(({ active, remaining }) => active && remaining > 0)) {
    for (let count = 0; count < 4; count += 1) orders.push({ verb: 'HARVEST', seam: seam.id });
  }
  if (view.now.works.hp > 0 && view.now.works.hp < view.now.works.maxHp * 0.6) {
    orders.push({ verb: 'REPAIR_UNDER', pct: 80 });
  }
  orders.push({ verb: 'HOLD', pos: { x: 0, z: 12 } });
  return orders.slice(0, 32);
}

function ride(args) {
  return new Promise((resolve, reject) => {
    const child = spawn(process.execPath, ['scripts/gr-sim.mjs', ...args], {
      cwd: process.cwd(),
      stdio: ['pipe', 'pipe', 'pipe'],
    });
    const timer = setTimeout(() => child.kill('SIGKILL'), 240_000);
    let buffer = '';
    let stderr = '';
    let outcome;
    child.stdout.on('data', (chunk) => {
      buffer += chunk;
      let newline;
      while ((newline = buffer.indexOf('\n')) >= 0) {
        const line = buffer.slice(0, newline);
        buffer = buffer.slice(newline + 1);
        if (!line) continue;
        const message = JSON.parse(line);
        if (message.schema === 'goldrush.view.v1') {
          child.stdin.write(`${JSON.stringify(ordersFor(message))}\n`);
        } else {
          outcome = message;
        }
      }
    });
    child.stderr.on('data', (chunk) => { stderr += chunk; });
    child.on('error', reject);
    child.on('close', (code) => {
      clearTimeout(timer);
      if (code !== 0) reject(new Error(stderr));
      else resolve(outcome);
    });
  });
}
