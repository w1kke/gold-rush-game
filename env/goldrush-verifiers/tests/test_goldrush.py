import asyncio
import sys
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace

from goldrush import GoldRushConfig, GoldRushData, GoldRushEnv, GoldRushTask, GoldRushTaskset


class DummyTrace:
    def __init__(self) -> None:
        self.info = {}
        self.rewards = {}
        self.metrics = {}

    def record_reward(self, name, value, weight=1.0):
        self.rewards[name] = (value, weight)

    def record_metric(self, name, value):
        self.metrics[name] = value


class DummyInteraction:
    def __init__(self) -> None:
        self.trace = DummyTrace()

    async def __aenter__(self):
        return self

    async def __aexit__(self, *_):
        return None

    async def turn(self, _message=None):
        return SimpleNamespace(terminated=False, last_reply="[]")


class DummyAgent:
    def __init__(self) -> None:
        self.session = DummyInteraction()

    def interaction(self, _task):
        return self.session


class GoldRushTests(unittest.IsolatedAsyncioTestCase):
    def test_taskset_loads_and_filters_the_frozen_matrix(self) -> None:
        self.assertEqual(len(GoldRushTaskset(GoldRushConfig()).load()), 10)
        tasks = GoldRushTaskset(
            GoldRushConfig(contracts=["the-claim"], seeds=["e1-the-claim-03"])
        ).load()
        self.assertEqual([task.key for task in tasks], ["the-claim:e1-the-claim-03"])

    async def test_stub_episode_records_code_scored_outcome_and_tape(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            runner = Path(directory) / "gr-sim.mjs"
            runner.write_text(STUB_RUNNER)
            env = GoldRushEnv.__new__(GoldRushEnv)
            env.config = SimpleNamespace(
                node_binary="node", runner_path=str(runner), repo_root=None
            )
            agent = DummyAgent()
            task = GoldRushTask(
                GoldRushData(
                    idx=0,
                    prompt="briefing",
                    contract_id="e1-dry-gulch",
                    seed="stub-win",
                )
            )
            await env.run(task, SimpleNamespace(agent=agent))
            self.assertEqual(agent.session.trace.rewards["secured"], (1.0, 1.0))
            self.assertEqual(agent.session.trace.metrics["waves"], 1.0)
            tape = agent.session.trace.info["goldrush_tape"]
            self.assertTrue(tape["outcome"]["secured"])
            self.assertEqual(
                [event["kind"] for event in tape["events"]],
                ["view", "orders", "view", "outcome"],
            )

    async def test_crashed_sim_preserves_multiline_stderr(self) -> None:
        process = await asyncio.create_subprocess_exec(
            sys.executable,
            "-c",
            "import os,time; os.close(1); time.sleep(0.05); "
            "os.write(2, b'GR-SIM crashed\\nstack frame: applyOrders\\n')",
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        from goldrush import _read_sim_reply

        with self.assertRaisesRegex(RuntimeError, "stack frame: applyOrders"):
            await _read_sim_reply(process)


STUB_RUNNER = r"""
import { createInterface } from 'node:readline';
const view = terminal => ({
  schema: 'goldrush.view.v1',
  stablePrefix: {},
  appendLog: terminal ? [{ wave: 1, outcome: 'secured' }] : [],
  now: {}, almanac: {},
});
process.stdout.write(`${JSON.stringify(view(false))}\n`);
const input = createInterface({ input: process.stdin, crlfDelay: Infinity });
for await (const line of input) {
  JSON.parse(line);
  process.stdout.write(`${JSON.stringify(view(true))}\n`);
  process.stdout.write(`${JSON.stringify({ secured: true, waves: 1, timeMs: 1000, gold: 2 })}\n`);
  break;
}
input.close();
"""


if __name__ == "__main__":
    unittest.main()
