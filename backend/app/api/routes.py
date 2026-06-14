from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.llm_client import analyze_ticket
from app.models.ticket import TicketAnalysis
from app.schemas.ticket import TicketAnalysisResponse, TicketCreate

router = APIRouter()


@router.post("/tickets/analyze", response_model=TicketAnalysisResponse)
async def create_ticket_analysis(
    payload: TicketCreate,
    db: Session = Depends(get_db),
) -> TicketAnalysisResponse:
    result = await analyze_ticket(payload)
    record = TicketAnalysis(
        title=payload.title,
        message=payload.message,
        customer_tier=payload.customer_tier,
        product_area=payload.product_area,
        summary=result.summary,
        priority=result.priority,
        sentiment=result.sentiment,
        tags=",".join(result.tags),
        suggested_reply=result.suggested_reply,
        escalation_required=result.escalation_required,
    )
    db.add(record)
    db.commit()
    db.refresh(record)

    return TicketAnalysisResponse(
        id=record.id,
        summary=record.summary,
        priority=record.priority,
        sentiment=record.sentiment,
        tags=result.tags,
        suggested_reply=record.suggested_reply,
        escalation_required=record.escalation_required,
    )


@router.get("/tickets/recent", response_model=list[TicketAnalysisResponse])
def list_recent_ticket_analyses(db: Session = Depends(get_db)) -> list[TicketAnalysisResponse]:
    records = db.query(TicketAnalysis).order_by(TicketAnalysis.created_at.desc()).limit(10).all()
    return [
        TicketAnalysisResponse(
            id=record.id,
            summary=record.summary,
            priority=record.priority,
            sentiment=record.sentiment,
            tags=[tag for tag in record.tags.split(",") if tag],
            suggested_reply=record.suggested_reply,
            escalation_required=record.escalation_required,
        )
        for record in records
    ]

