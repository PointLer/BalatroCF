from pathlib import Path

import pytest

from balatro_cf.runtime import DEFAULT_BALATRO, DEFAULT_LOVELY, RuntimeConfig


def test_experiment_runtime_is_headless_fast_and_silent():
    config = RuntimeConfig("experiment")
    command = config.command()
    assert "--headless" in command
    assert "--fast" in command
    assert "--no-audio" in command
    assert "--no-shaders" in command
    assert "--render-on-api" in command
    assert "--gamespeed" in command and command[command.index("--gamespeed") + 1] == "4"


def test_watch_runtime_is_visible_debug_and_isolated():
    config = RuntimeConfig("watch")
    command = config.command()
    assert "--no-headless" in command
    assert "--no-fast" in command
    assert "--audio" in command
    assert "--debug" in command
    assert "--gamespeed" in command and command[command.index("--gamespeed") + 1] == "1"
    assert config.effective_logs_dir == Path("outputs") / "watch" / "logs"


def test_runtime_rejects_screenshot_in_experiment():
    config = RuntimeConfig("experiment", screenshot=Path("outputs/watch/x.png"))
    with pytest.raises(ValueError):
        # RuntimeConfig accepts the path so command printing remains useful; the
        # process launcher rejects it before making an experiment artifact.
        from balatro_cf.runtime import run_runtime

        run_runtime(config, wait=False)
