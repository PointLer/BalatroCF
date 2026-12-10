"""Shared BalatroBot runtime launcher for experiment and watch modes.

The wrapper deliberately owns only process/rendering concerns. Experiment
logic continues to use the same RPC client, checkpoints, actions and scorers in
both modes.
"""

from __future__ import annotations

import argparse
import os
import subprocess
import time
from dataclasses import dataclass
from pathlib import Path

from .rpc import BalatroBotClient


DEFAULT_BALATRO = Path(r"E:\Software\Steam\steamapps\common\Balatro\Balatro.exe")
DEFAULT_LOVELY = Path(r"E:\Software\Steam\steamapps\common\Balatro\version.dll")
PROJECT_BENCHMARK = Path(__file__).resolve().parents[2]
DEFAULT_PYTHON = PROJECT_BENCHMARK / ".cache" / "python" / "cpython-3.13.3-windows-x86_64-none" / "python.exe"
DEFAULT_UV_CACHE = PROJECT_BENCHMARK / ".cache"


@dataclass(frozen=True, slots=True)
class RuntimeConfig:
    mode: str
    balatro_path: Path = DEFAULT_BALATRO
    lovely_path: Path = DEFAULT_LOVELY
    python_path: Path | None = DEFAULT_PYTHON
    uv_cache_dir: Path | None = DEFAULT_UV_CACHE
    offline: bool = True
    host: str = "127.0.0.1"
    port: int = 12346
    logs_dir: Path = Path("outputs") / "runtime_logs"
    watch_output_dir: Path = Path("outputs") / "watch"
    screenshot: Path | None = None
    fast: bool | None = None
    headless: bool | None = None
    gamespeed: int | None = None
    debug: bool | None = None
    audio: bool | None = None

    def __post_init__(self) -> None:
        if self.mode not in {"experiment", "watch"}:
            raise ValueError("mode must be 'experiment' or 'watch'")
        if self.port <= 0 or self.port > 65535:
            raise ValueError("port must be in 1..65535")
        if self.mode == "experiment":
            object.__setattr__(self, "headless", True)
            object.__setattr__(self, "fast", True)
            object.__setattr__(self, "gamespeed", 4)
            object.__setattr__(self, "debug", False)
            object.__setattr__(self, "audio", False)
        else:
            object.__setattr__(self, "headless", False)
            object.__setattr__(self, "fast", False)
            object.__setattr__(self, "gamespeed", 1)
            object.__setattr__(self, "debug", True)
            object.__setattr__(self, "audio", True)

    @property
    def effective_logs_dir(self) -> Path:
        return self.watch_output_dir / "logs" if self.mode == "watch" else self.logs_dir

    def command(self) -> list[str]:
        """Build the official BalatroBot serve command for this mode."""

        command = [
            "uvx",
        ]
        if self.offline:
            command.append("--offline")
        if self.python_path is not None and self.python_path.exists():
            command.extend(["--python", str(self.python_path)])
        command.extend([
            "balatrobot",
            "serve",
            "--host",
            self.host,
            "--port",
            str(self.port),
            "--love-path",
            str(self.balatro_path),
            "--lovely-path",
            str(self.lovely_path),
            "--logs-path",
            str(self.effective_logs_dir),
            "--gamespeed",
            str(self.gamespeed),
        ])
        command.append("--fast" if self.fast else "--no-fast")
        command.append("--headless" if self.headless else "--no-headless")
        command.append("--audio" if self.audio else "--no-audio")
        command.append("--debug" if self.debug else "--no-debug")
        if self.mode == "experiment":
            command.extend(["--render-on-api", "--no-shaders"])
        return command


def _wait_for_health(client: BalatroBotClient, process: subprocess.Popen[bytes], timeout: float) -> None:
    deadline = time.monotonic() + timeout
    last_error: Exception | None = None
    while time.monotonic() < deadline:
        if process.poll() is not None:
            raise RuntimeError(f"BalatroBot exited with code {process.returncode}")
        try:
            client.health()
            return
        except Exception as exc:  # service can need several seconds to boot
            last_error = exc
            time.sleep(0.25)
    raise TimeoutError(f"RPC health did not become ready within {timeout}s: {last_error}")


def run_runtime(config: RuntimeConfig, *, wait: bool = True, health_timeout: float = 60.0) -> int:
    """Launch BalatroBot and keep it attached until Ctrl+C.

    ``watch`` artifacts are isolated under ``outputs/watch``. The returned
    process is intentionally not exposed: experiment code communicates through
    the normal JSON-RPC endpoint, exactly as it does without this wrapper.
    """

    if config.screenshot is not None and config.mode != "watch":
        raise ValueError("screenshots are only written in watch mode")
    if not config.balatro_path.exists():
        raise FileNotFoundError(f"Balatro executable not found: {config.balatro_path}")
    if not config.lovely_path.exists():
        raise FileNotFoundError(f"Lovely library not found: {config.lovely_path}")
    config.effective_logs_dir.mkdir(parents=True, exist_ok=True)
    if config.mode == "watch":
        config.watch_output_dir.mkdir(parents=True, exist_ok=True)
    env = os.environ.copy()
    if config.uv_cache_dir is not None:
        config.uv_cache_dir.mkdir(parents=True, exist_ok=True)
        env["UV_CACHE_DIR"] = str(config.uv_cache_dir.resolve())
        # Keep uvx's tool installation/lock files inside the project cache.
        # On this Windows host the per-user uv tool directory is ACL-restricted;
        # pointing it at the already-frozen project cache makes the launcher
        # reproducible without changing BalatroBot or experiment semantics.
        tool_dir = config.uv_cache_dir / "tools"
        tool_dir.mkdir(parents=True, exist_ok=True)
        env["UV_TOOL_DIR"] = str(tool_dir.resolve())
    process = subprocess.Popen(config.command(), env=env)
    client = BalatroBotClient(f"http://{config.host}:{config.port}", timeout_seconds=5)
    _wait_for_health(client, process, health_timeout)
    print({"mode": config.mode, "pid": process.pid, "rpc": f"{client.endpoint}", "command": config.command()})
    if config.screenshot is not None:
        destination = config.screenshot
        destination.parent.mkdir(parents=True, exist_ok=True)
        client.execute("screenshot", {"path": str(destination.resolve())})
        print({"screenshot": str(destination.resolve())})
    if not wait:
        return process.pid
    try:
        process.wait()
    except KeyboardInterrupt:
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()
            process.wait()
    return int(process.returncode or 0)


def add_runtime_arguments(parser: argparse.ArgumentParser) -> None:
    parser.add_argument("--mode", choices=["experiment", "watch"], required=True)
    parser.add_argument("--balatro-path", type=Path, default=DEFAULT_BALATRO)
    parser.add_argument("--lovely-path", type=Path, default=DEFAULT_LOVELY)
    parser.add_argument("--python", dest="python_path", type=Path, default=DEFAULT_PYTHON)
    parser.add_argument("--uv-cache-dir", type=Path, default=DEFAULT_UV_CACHE)
    parser.add_argument("--online", action="store_true", help="allow uvx to resolve packages from the network")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=12346)
    parser.add_argument("--logs-dir", type=Path, default=Path("outputs") / "runtime_logs")
    parser.add_argument("--watch-output-dir", type=Path, default=Path("outputs") / "watch")
    parser.add_argument("--screenshot", type=Path, help="capture one initial PNG (watch mode only)")
    parser.add_argument("--health-timeout", type=float, default=60.0)
    parser.add_argument("--print-command", action="store_true")


def config_from_args(args: argparse.Namespace) -> RuntimeConfig:
    return RuntimeConfig(
        mode=args.mode,
        balatro_path=args.balatro_path,
        lovely_path=args.lovely_path,
        python_path=args.python_path,
        uv_cache_dir=args.uv_cache_dir,
        offline=not args.online,
        host=args.host,
        port=args.port,
        logs_dir=args.logs_dir,
        watch_output_dir=args.watch_output_dir,
        screenshot=args.screenshot,
    )


def run_runtime_from_args(args: argparse.Namespace) -> int:
    config = config_from_args(args)
    if args.print_command:
        print(" ".join(config.command()))
        return 0
    return run_runtime(config, health_timeout=args.health_timeout)
