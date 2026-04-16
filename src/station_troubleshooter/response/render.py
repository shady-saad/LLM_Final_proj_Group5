from __future__ import annotations

from station_troubleshooter.contracts.models import RankedTroubleshootingResponse


def render_chat_markdown(response: RankedTroubleshootingResponse) -> str:
    lines = []
    if response.issue_hypotheses:
        lines.append(f"Likely issue: {response.issue_hypotheses[0].label}")
    if response.selected_procedure_id:
        lines.append(f"Selected procedure: `{response.selected_procedure_id}`")
    lines.append(f"Confidence: {response.procedure_confidence:.2f}")
    if response.estimated_resolution_minutes is not None:
        lines.append(f"Estimated resolution time: {response.estimated_resolution_minutes} minutes")
    if response.escalation_status != "none":
        lines.append(f"Escalation: `{response.escalation_status}`")
        if response.escalation_reason:
            lines.append(response.escalation_reason)
    lines.append("")
    lines.append("Immediate steps:")
    if response.immediate_steps:
        for step in response.immediate_steps:
            lines.append(f"{step.order}. {step.instruction} ({step.estimated_minutes} min)")
    else:
        lines.append("1. No safe immediate step is available from the current evidence.")
    if response.follow_up_steps:
        lines.append("")
        lines.append("Follow-up steps:")
        for step in response.follow_up_steps:
            lines.append(f"{step.order}. {step.instruction} ({step.estimated_minutes} min)")
    if response.citations:
        lines.append("")
        lines.append("Citations:")
        for citation in response.citations:
            lines.append(f"- {citation}")
    if response.notes:
        lines.append("")
        lines.append("Notes:")
        for note in response.notes:
            lines.append(f"- {note}")
    return "\n".join(lines)

