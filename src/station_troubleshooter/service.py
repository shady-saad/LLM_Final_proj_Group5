from __future__ import annotations

from datetime import datetime, timezone

from station_troubleshooter.config import Settings, get_settings
from station_troubleshooter.contracts.models import RankedTroubleshootingResponse
from station_troubleshooter.fault_intake import parse_fault_input
from station_troubleshooter.llm.base import LLMClient
from station_troubleshooter.llm.factory import build_llm_client
from station_troubleshooter.matching.procedure_matcher import match_procedures
from station_troubleshooter.ranking.time_ranker import select_steps
from station_troubleshooter.response.citations import collect_citations
from station_troubleshooter.response.confidence import compute_confidence
from station_troubleshooter.response.escalation import determine_escalation
from station_troubleshooter.retrieval.index_store import IndexStore
from station_troubleshooter.retrieval.query import search


class TroubleshootingService:
    def __init__(
        self,
        index: IndexStore,
        settings: Settings | None = None,
        llm_client: LLMClient | None = None,
    ) -> None:
        self.index = index
        self.settings = settings or get_settings()
        self.llm_client = llm_client or build_llm_client(self.settings)

    def run(self, text: str, subsystem: str | None = None) -> RankedTroubleshootingResponse:
        fault = parse_fault_input(
            text,
            settings=self.settings,
            subsystem=subsystem,
            llm_client=self.llm_client,
        )
        retrieval_results = search(self.index, query_id=fault.report_id, query_text=fault.free_text, subsystem=fault.subsystem)
        hypotheses, ranked = match_procedures(self.index, fault, retrieval_results)
        citations = collect_citations(retrieval_results)
        top_score = ranked[0][1] if ranked else 0.0
        second_score = ranked[1][1] if len(ranked) > 1 else 0.0
        retrieval_support = retrieval_results[0].fused_score if retrieval_results else 0.0
        confidence = compute_confidence(top_score, second_score, retrieval_support, len(citations))

        selected_procedure = ranked[0][0] if ranked else None
        immediate_steps = []
        follow_up_steps = []
        exceeds_budget = False
        estimated_total = None
        if selected_procedure:
            immediate_steps, follow_up_steps, exceeds_budget = select_steps(fault, selected_procedure)
            estimated_total = selected_procedure.estimated_total_minutes
        escalation_status, escalation_reason = determine_escalation(
            fault=fault,
            confidence=confidence,
            citations=citations,
            exceeds_budget=exceeds_budget,
            settings=self.settings,
        )
        notes = []
        if retrieval_results:
            notes.append(f"Top evidence score: {retrieval_results[0].fused_score:.2f}")
        if exceeds_budget:
            notes.append("The full procedure likely exceeds the available downtime budget.")
        if not selected_procedure:
            notes.append("No procedure candidate cleared the minimum matching threshold.")
        if self.settings.use_llm_for_rationale and selected_procedure:
            rationale = self.llm_client.generate_rationale(
                fault_text=fault.free_text,
                procedure_title=selected_procedure.title,
                evidence_snippets=[item.text_snippet for item in retrieval_results],
            )
            if rationale:
                notes.append(rationale)
        llm_status = self.llm_client.status()
        if not llm_status.available:
            notes.append(f"LLM fallback active: {llm_status.detail}")
        return RankedTroubleshootingResponse(
            response_id=f"resp-{int(datetime.now(tz=timezone.utc).timestamp())}",
            report_id=fault.report_id,
            issue_hypotheses=hypotheses,
            selected_procedure_id=selected_procedure.procedure_id if selected_procedure else None,
            procedure_confidence=confidence,
            time_budget_minutes=fault.max_downtime_minutes,
            estimated_resolution_minutes=estimated_total,
            immediate_steps=immediate_steps,
            follow_up_steps=follow_up_steps,
            citations=citations,
            escalation_status=escalation_status,  # type: ignore[arg-type]
            escalation_reason=escalation_reason,
            notes=notes,
        )
