from __future__ import annotations

from station_troubleshooter.contracts.models import CandidateProcedure, FaultInput, StepRecord


def select_steps(fault: FaultInput, procedure: CandidateProcedure) -> tuple[list[StepRecord], list[StepRecord], bool]:
    budget = fault.max_downtime_minutes or procedure.estimated_total_minutes
    immediate: list[StepRecord] = []
    follow_up: list[StepRecord] = []
    elapsed = 0
    for step in procedure.steps:
        next_elapsed = elapsed + step.estimated_minutes
        if next_elapsed <= budget or not immediate:
            immediate.append(step)
            elapsed = next_elapsed
        else:
            follow_up.append(step)
    exceeds_budget = procedure.estimated_total_minutes > budget
    return immediate, follow_up, exceeds_budget

