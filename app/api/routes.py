from fastapi import APIRouter
from app.core.config import settings
from app.schemas.ticket import TicketRequest
from app.schemas.response import TicketResponse
from app.services.analyzer import analyze_ticket_logic
from app.core.prompt_loader import load_prompt

router = APIRouter()


@router.get("/health")
def health():
    return {
        "status": "ok",
        "app_name": settings.app_name
    }


@router.post("/analyze-ticket", response_model=TicketResponse)
def analyze_ticket(ticket: TicketRequest):

    # Load cached prompt (no repeated file I/O)
    base_prompt = load_prompt()

    # Call business logic layer
    result = analyze_ticket_logic(ticket, base_prompt)

    return result