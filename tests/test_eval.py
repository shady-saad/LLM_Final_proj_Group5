from pathlib import Path

from station_troubleshooter.build_index import build_index_from_directory
from station_troubleshooter.config import get_settings
from station_troubleshooter.eval.runner import run_evaluation


def test_evaluation_runner_reports_case_summary() -> None:
    summary = run_evaluation(build_index_from_directory(Path("data/demo")), settings=get_settings())
    assert summary.total_cases == 2
    assert summary.procedure_hits >= 1
    assert len(summary.case_results) == 2

