import json

from balatro_cf.agents import RandomLegalAgent, RolloutReferenceAgent
from balatro_cf.data_access import load_cases
from balatro_cf.report import write_reports
from balatro_cf.runner import run_agents


def test_offline_report_generation(tmp_path):
    cases = load_cases()
    runs = run_agents(
        cases, [RandomLegalAgent(seed=4), RolloutReferenceAgent()], repeats=3
    )
    paths = write_reports(tmp_path, cases, runs)
    assert all(path.exists() and path.stat().st_size > 0 for path in paths.values())
    summary = json.loads(paths["summary"].read_text(encoding="utf-8"))
    assert summary["counts"] == {"cases": 9, "runs": 54, "agents": 2}
    report = paths["report"].read_text(encoding="utf-8")
    assert "Material Passport" in report
    assert "不是全局最优策略" in report
