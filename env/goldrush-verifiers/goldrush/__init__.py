from __future__ import annotations

import asyncio
import json
import re
import shutil
from pathlib import Path
from typing import Any

from pydantic import Field
import verifiers.v1 as vf

__all__ = ["GoldRushEnv", "GoldRushTaskset"]

_DATA = Path(__file__).with_name("data") / "eval_dataset.jsonl"
_TERMINAL_OUTCOMES = {"secured", "rider-down"}


class GoldRushData(vf.TaskData):
    contract_id: str
    seed: str
    difficulty: str = "trail"


class GoldRushTask(vf.Task[GoldRushData]):
    @property
    def key(self) -> str:
        return f"{self.data.contract_id}:{self.data.seed}"


class GoldRushConfig(vf.TasksetConfig):
    contracts: list[str] = Field(default_factory=list)
    seeds: list[str] = Field(default_factory=list)
    difficulty: str = "trail"


class GoldRushTaskset(vf.Taskset[GoldRushTask, GoldRushConfig]):
    def load(self) -> list[GoldRushTask]:
        if self.config.difficulty != "trail":
            raise ValueError("GR-SIM currently supports only the trail difficulty.")

        tasks = []
        for idx, line in enumerate(_DATA.read_text().splitlines()):
            row = json.loads(line)
            info = json.loads(row["info"])
            if self.config.contracts and info["contractId"] not in self.config.contracts:
                continue
            if self.config.seeds and info["seed"] not in self.config.seeds:
                continue
            tasks.append(
                GoldRushTask(
                    GoldRushData(
                        idx=idx,
                        name=f'{info["contractId"]}/{info["seed"]}',
                        prompt=row["prompt"][0]["content"],
                        contract_id=info["contractId"],
                        seed=info["seed"],
                        difficulty=info["difficulty"],
                    ),
                    self.config.task,
                )
            )
        if not tasks:
            raise ValueError("No frozen Gold Rush tasks match the requested contracts and seeds.")
        return tasks


class GoldRushEnvConfig(vf.EnvConfig):
    agent: vf.AgentConfig = vf.AgentConfig(max_turns=64)
    repo_root: str | None = None
    runner_path: str | None = None
    node_binary: str = "node"


class GoldRushEnv(vf.Env[GoldRushEnvConfig]):
    async def run(self, task: GoldRushTask, agents: vf.Agents) -> None:
        node = await _node(self.config.node_binary)
        runner = _runner(self.config.runner_path, self.config.repo_root)
        process = await asyncio.create_subprocess_exec(
            node,
            str(runner),
            "--contract",
            task.data.contract_id,
            "--seed",
            task.data.seed,
            cwd=runner.parent.parent,
            stdin=asyncio.subprocess.PIPE,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
        )
        tape: dict[str, Any] = {
            "version": 1,
            "contractId": task.data.contract_id,
            "seed": task.data.seed,
            "difficulty": task.data.difficulty,
            "events": [],
            "outcome": None,
            "stderr": [],
        }

        try:
            view = await _read_json(process, "initial view")
            _require_view(view)
            tape["events"].append({"kind": "view", "value": view})
            play_task = GoldRushTask(
                task.data.model_copy(
                    update={
                        "prompt": f"{task.data.prompt_text}\n\nCURRENT VIEW\n{_message(view)}"
                    }
                ),
                task.config,
            )

            async with agents.agent.interaction(play_task) as interaction:
                segment = await interaction.turn()
                while not segment.terminated:
                    try:
                        orders = json.loads(segment.last_reply.strip())
                        if not isinstance(orders, list):
                            raise ValueError("standing orders must be a JSON array")
                    except (json.JSONDecodeError, ValueError) as error:
                        tape["events"].append(
                            {"kind": "orders", "value": segment.last_reply, "accepted": False}
                        )
                        segment = await interaction.turn(
                            _message({"error": str(error), "view": view})
                        )
                        continue

                    assert process.stdin is not None
                    process.stdin.write(
                        (json.dumps(orders, separators=(",", ":")) + "\n").encode()
                    )
                    await process.stdin.drain()
                    kind, value = await _read_sim_reply(process)
                    event = {"kind": "orders", "value": orders, "accepted": kind == "view"}
                    tape["events"].append(event)
                    if kind == "rejected":
                        event["error"] = value
                        segment = await interaction.turn(
                            _message({"error": value, "view": view})
                        )
                        continue

                    view = value
                    _require_view(view)
                    tape["events"].append({"kind": "view", "value": view})
                    if _terminal(view):
                        outcome = await _read_json(process, "outcome")
                        tape["outcome"] = outcome
                        tape["events"].append({"kind": "outcome", "value": outcome})
                        await _finish(process, tape)
                        break
                    segment = await interaction.turn(_message({"view": view}))

            trace = interaction.trace
        finally:
            if process.returncode is None:
                process.terminate()
                try:
                    await asyncio.wait_for(process.wait(), 2)
                except asyncio.TimeoutError:
                    process.kill()
                    await process.wait()
                await _capture_stderr(process, tape)

        outcome = tape["outcome"] if isinstance(tape["outcome"], dict) else {}
        trace.record_reward("secured", float(outcome.get("secured") is True), 1.0)
        for name in ("waves", "gold", "timeMs"):
            trace.record_metric(name, float(outcome.get(name, 0)))
        trace.info["goldrush_tape"] = tape


async def _node(binary: str) -> str:
    node = shutil.which(binary)
    if node is None:
        raise RuntimeError(f"Node.js >=20 is required, but {binary!r} was not found on PATH.")
    process = await asyncio.create_subprocess_exec(
        node,
        "--version",
        stdout=asyncio.subprocess.PIPE,
        stderr=asyncio.subprocess.PIPE,
    )
    stdout, stderr = await process.communicate()
    version = stdout.decode().strip()
    match = re.fullmatch(r"v(\d+)(?:\.\d+){0,2}", version)
    if process.returncode != 0 or match is None or int(match.group(1)) < 20:
        detail = stderr.decode().strip() or version or "no version returned"
        raise RuntimeError(f"Node.js >=20 is required; found {detail}.")
    return node


def _runner(runner_path: str | None, repo_root: str | None) -> Path:
    if runner_path:
        runner = Path(runner_path).resolve()
        if runner.is_file():
            return runner
        raise RuntimeError(f"GR-SIM runner not found: {runner}")
    roots = [Path(repo_root)] if repo_root else [Path.cwd(), *Path.cwd().parents]
    for root in roots:
        runner = root.resolve() / "scripts" / "gr-sim.mjs"
        if runner.is_file():
            return runner
    raise RuntimeError("Could not find scripts/gr-sim.mjs; run from the repository root.")


async def _read_sim_reply(process: asyncio.subprocess.Process) -> tuple[str, Any]:
    assert process.stdout is not None and process.stderr is not None
    stdout_task = asyncio.create_task(process.stdout.readline())
    stderr_task = asyncio.create_task(process.stderr.readline())
    done, pending = await asyncio.wait(
        {stdout_task, stderr_task}, return_when=asyncio.FIRST_COMPLETED
    )
    if stdout_task in done and (line := stdout_task.result()):
        for task in pending:
            task.cancel()
        await asyncio.gather(*pending, return_exceptions=True)
        return "view", _decode_json(line, "view")
    if stderr_task in done and (line := stderr_task.result().decode().strip()):
        if line.startswith("gr-sim rejected orders:"):
            for task in pending:
                task.cancel()
            await asyncio.gather(*pending, return_exceptions=True)
            return "rejected", line.removeprefix("gr-sim rejected orders:").strip()

    for task in (stdout_task, stderr_task):
        if not task.done():
            task.cancel()
    await asyncio.gather(stdout_task, stderr_task, return_exceptions=True)
    await process.wait()
    remainder = await process.stderr.read()
    detail = remainder.decode().strip()
    raise RuntimeError(f"GR-SIM exited before the next view: {detail or 'no diagnostic'}")


async def _read_json(process: asyncio.subprocess.Process, label: str) -> Any:
    assert process.stdout is not None
    line = await process.stdout.readline()
    if line:
        return _decode_json(line, label)
    await process.wait()
    assert process.stderr is not None
    detail = (await process.stderr.read()).decode().strip()
    raise RuntimeError(f"GR-SIM exited before emitting {label}: {detail or 'no diagnostic'}")


def _decode_json(line: bytes, label: str) -> Any:
    try:
        return json.loads(line)
    except json.JSONDecodeError as error:
        raise RuntimeError(f"GR-SIM emitted invalid {label} JSON: {error}") from error


def _require_view(value: Any) -> None:
    if not isinstance(value, dict) or value.get("schema") != "goldrush.view.v1":
        raise RuntimeError("GR-SIM emitted a value that is not a goldrush.view.v1 view.")


def _terminal(view: dict[str, Any]) -> bool:
    log = view.get("appendLog")
    return bool(
        isinstance(log, list)
        and log
        and isinstance(log[-1], dict)
        and log[-1].get("outcome") in _TERMINAL_OUTCOMES
    )


def _message(value: Any) -> str:
    return json.dumps(value, separators=(",", ":"))


async def _finish(process: asyncio.subprocess.Process, tape: dict[str, Any]) -> None:
    return_code = await process.wait()
    await _capture_stderr(process, tape)
    if return_code != 0:
        raise RuntimeError(f"GR-SIM exited with status {return_code} after emitting an outcome.")


async def _capture_stderr(process: asyncio.subprocess.Process, tape: dict[str, Any]) -> None:
    if process.stderr is None:
        return
    text = (await process.stderr.read()).decode().strip()
    if text:
        tape["stderr"].extend(text.splitlines())
