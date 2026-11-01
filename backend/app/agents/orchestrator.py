import uuid
from datetime import datetime, timezone
import logging
from typing import Any, Dict, List, Optional
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload

from app.agents.state import ResearchState
from app.langgraph.graph import neobram_lifecycle_graph
from app.models.models import (
    AgentRun,
    Alternative,
    Equipment,
    EquipmentLifecycle,
    ResearchJob,
    ResearchJobStatus,
    ResearchResult,
    ResearchSource,
)
from app.services.alert_service import alert_service
from app.services.audit_service import audit_service
from app.services.lifecycle_service import lifecycle_service

logger = logging.getLogger(__name__)


class AgentOrchestrator:
    @classmethod
    async def run_lifecycle_research(
        cls,
        db: AsyncSession,
        equipment_id: str,
        job_id: Optional[str] = None,
    ) -> ResearchState:
        """
        Executes end-to-end multi-agent lifecycle research via LangGraph:
        START -> Scout -> Sage -> Validation -> (Conditional: Swap) -> Siren -> END
        """
        eq_stmt = (
            select(Equipment)
            .where(Equipment.id == equipment_id)
            .options(
                selectinload(Equipment.manufacturer),
                selectinload(Equipment.lifecycle),
                selectinload(Equipment.plant),
            )
        )
        eq_res = await db.execute(eq_stmt)
        equipment = eq_res.scalars().first()

        if not equipment:
            raise ValueError(f"Equipment with ID {equipment_id} not found")

        initial_state = ResearchState(
            equipment_id=equipment.id,
            organization_id=equipment.organization_id,
            asset_id=equipment.asset_id,
            manufacturer=equipment.manufacturer.name if equipment.manufacturer else "Industrial OEM",
            model=equipment.model,
            part_number=equipment.part_number,
            category=equipment.category,
        )

        now = datetime.now(timezone.utc)

        # Update or create ResearchJob
        job = None
        if job_id:
            job_stmt = select(ResearchJob).where(ResearchJob.id == job_id)
            job_res = await db.execute(job_stmt)
            job = job_res.scalars().first()
        if not job:
            job = ResearchJob(
                id=str(uuid.uuid4()),
                organization_id=equipment.organization_id,
                equipment_id=equipment.id,
                job_type="LANGGRAPH_LIFECYCLE_WORKFLOW",
                status=ResearchJobStatus.RUNNING.value,
                agent_name="Sage",
                started_at=now,
            )
            db.add(job)
        else:
            job.status = ResearchJobStatus.RUNNING.value
            job.started_at = now

        await db.flush()

        try:
            # EXECUTE LANGGRAPH GRAPH WORKFLOW
            final_output = await neobram_lifecycle_graph.ainvoke(initial_state)

            if isinstance(final_output, dict):
                state = ResearchState(**final_output)
            else:
                state = final_output

            # Persist Agent Runs into DB for the Agent Playground
            # Covers all pipeline agents: normalization → scout → sage → swap → siren → notification
            for agent_name, j_type, group in [
                ("Normalization Agent", "RECORD_NORMALIZATION", "DATA_INTELLIGENCE"),
                ("Scout", "INVENTORY_NORMALIZATION", "DATA_INTELLIGENCE"),
                ("Sage", "LIFECYCLE_RESEARCH", "LIFECYCLE_INTELLIGENCE"),
                ("Swap", "ALTERNATIVE_MATCHING", "LIFECYCLE_INTELLIGENCE"),
                ("Siren", "RISK_EVALUATION", "LIFECYCLE_INTELLIGENCE"),
                ("Notification Agent", "ALERT_DISPATCH", "OPERATIONS"),
            ]:
                run = AgentRun(
                    id=str(uuid.uuid4()),
                    organization_id=equipment.organization_id,
                    agent_name=agent_name,
                    job_type=j_type,
                    status="COMPLETED",
                    agent_group=group,
                    input_data={"asset_id": state.asset_id, "model": state.model},
                    output_data={"queries": state.search_queries, "logs": state.logs[-2:]},
                    started_at=now,
                    completed_at=datetime.now(timezone.utc),
                )
                db.add(run)

            # Persist Research Results into DB
            if state.lifecycle_data:
                result_id = str(uuid.uuid4())
                res = ResearchResult(
                    id=result_id,
                    equipment_id=equipment.id,
                    job_id=job.id,
                    summary=state.lifecycle_data.summary,
                    lifecycle_status=state.lifecycle_data.product_status,
                    confidence=state.lifecycle_data.confidence,
                    structured_result={
                        "product_status": state.lifecycle_data.product_status,
                        "end_of_sale_date": str(state.lifecycle_data.end_of_sale_date) if state.lifecycle_data.end_of_sale_date else None,
                        "end_of_support_date": str(state.lifecycle_data.end_of_support_date) if state.lifecycle_data.end_of_support_date else None,
                        "end_of_service_date": str(state.lifecycle_data.end_of_service_date) if state.lifecycle_data.end_of_service_date else None,
                    },
                )
                db.add(res)

                # Persist Sources
                for s in state.lifecycle_data.evidence:
                    src = ResearchSource(
                        id=str(uuid.uuid4()),
                        research_result_id=result_id,
                        url=s.url,
                        title=s.title,
                        domain=s.domain,
                        source_type=s.source_type,
                        evidence_text=s.evidence_text,
                        confidence=s.confidence,
                        retrieved_at=datetime.now(timezone.utc),
                    )
                    db.add(src)

                # Update EquipmentLifecycle
                if not equipment.lifecycle:
                    equipment.lifecycle = EquipmentLifecycle(
                        id=str(uuid.uuid4()),
                        equipment_id=equipment.id,
                    )
                    db.add(equipment.lifecycle)

                equipment.lifecycle.product_status = state.lifecycle_data.product_status
                equipment.lifecycle.end_of_sale_date = state.lifecycle_data.end_of_sale_date
                equipment.lifecycle.end_of_support_date = state.lifecycle_data.end_of_support_date
                equipment.lifecycle.end_of_service_date = state.lifecycle_data.end_of_service_date
                equipment.lifecycle.confidence = state.lifecycle_data.confidence
                equipment.lifecycle.last_researched_at = datetime.now(timezone.utc)

                urgency, _ = lifecycle_service.calculate_urgency(
                    end_of_support_date=equipment.lifecycle.end_of_support_date,
                    end_of_service_date=equipment.lifecycle.end_of_service_date,
                    end_of_sale_date=equipment.lifecycle.end_of_sale_date,
                    product_status=equipment.lifecycle.product_status,
                )
                equipment.lifecycle.urgency = urgency

            # Persist Alternatives
            for alt in state.alternatives:
                new_alt = Alternative(
                    id=str(uuid.uuid4()),
                    equipment_id=equipment.id,
                    manufacturer=alt.manufacturer,
                    product_name=alt.product_name,
                    model=alt.model,
                    part_number=alt.part_number,
                    compatibility_status=alt.compatibility_status,
                    compatibility_score=alt.compatibility_score,
                    reason=alt.reason,
                    technical_notes=alt.technical_notes,
                    confidence=alt.confidence,
                )
                db.add(new_alt)

            # Evaluate Siren Alerts
            await alert_service.evaluate_and_generate_alerts(
                db=db,
                organization_id=equipment.organization_id,
                equipment_id=equipment.id,
            )

            job.status = ResearchJobStatus.COMPLETED.value
            job.completed_at = datetime.now(timezone.utc)

            await audit_service.log_action(
                db=db,
                organization_id=equipment.organization_id,
                action="LANGGRAPH_RESEARCH_COMPLETED",
                entity_type="EQUIPMENT",
                entity_id=equipment.id,
                new_value={
                    "status": state.lifecycle_data.product_status if state.lifecycle_data else "UNKNOWN",
                    "urgency": equipment.lifecycle.urgency if equipment.lifecycle else "UNKNOWN",
                },
            )

            await db.commit()
            return state

        except Exception as e:
            logger.error(f"Error during LangGraph research for {equipment_id}: {str(e)}", exc_info=True)
            job.status = ResearchJobStatus.FAILED.value
            job.error_message = str(e)
            job.completed_at = datetime.now(timezone.utc)
            initial_state.errors.append(str(e))
            await db.commit()
            return initial_state


agent_orchestrator = AgentOrchestrator()
