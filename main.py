from fastapi import FastAPI, HTTPException, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.orm import Session
import uuid
import threading
import json
import time
import asyncio

from models import CaseCreateRequest, HumanDecisionRequest
from database import get_db, CaseDB, SessionLocal
from agent.loop import run_investigation

app = FastAPI(title="KYC Agent API")


@app.post("/cases")
def create_case(request: CaseCreateRequest, db: Session = Depends(get_db)):
    case_id = str(uuid.uuid4())[:8].upper()

    new_case = CaseDB(
        case_id=case_id,
        application_id=request.application_id,
        status="CREATED"
    )

    db.add(new_case)
    db.commit()

    def _run():
        db_session = SessionLocal()
        try:
            run_investigation(case_id, request.application_id, db_session)
        finally:
            db_session.close()

    thread = threading.Thread(target=_run, daemon=True)
    thread.start()

    return {
        "case_id": case_id,
        "application_id": request.application_id,
        "status": "CREATED",
        "message": "Case created and investigation started"
    }


@app.get("/cases/{case_id}")
def get_case(case_id: str, db: Session = Depends(get_db)):
    case = db.query(CaseDB).filter(CaseDB.case_id == case_id).first()

    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    return {
        "case_id": case.case_id,
        "application_id": case.application_id,
        "status": case.status,
        "disposition": case.disposition,
        "risk_assessment": case.risk_assessment,
        "narrative": case.narrative,
        "created_at": case.created_at
    }


@app.post("/cases/{case_id}/decision")
def make_decision(case_id: str, request: HumanDecisionRequest, db: Session = Depends(get_db)):
    case = db.query(CaseDB).filter(CaseDB.case_id == case_id).first()

    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    if case.status != "PENDING_HUMAN_REVIEW":
        raise HTTPException(status_code=400, detail="Case is not pending review")

    case.human_decision = request.decision.value
    case.human_notes = request.notes

    if request.decision.value == "CONFIRM":
        pass
    elif request.decision.value == "OVERRIDE":
        if request.override_disposition:
            case.disposition = request.override_disposition.value
    elif request.decision.value == "REQUEST_INFO":
        case.status = "REQUIRES_INFO"
        db.commit()
        return _case_response(case)

    if case.disposition == "AUTO_APPROVE":
        case.status = "APPROVED"
    else:
        case.status = "BLOCKED"

    db.commit()
    return _case_response(case)


def _case_response(case: CaseDB) -> dict:
    return {
        "case_id": case.case_id,
        "application_id": case.application_id,
        "status": case.status,
        "disposition": case.disposition,
        "risk_assessment": case.risk_assessment,
        "narrative": case.narrative,
        "human_decision": case.human_decision,
        "human_notes": case.human_notes,
        "created_at": str(case.created_at) if case.created_at else None,
        "updated_at": str(case.updated_at) if case.updated_at else None,
    }


@app.get("/cases/{case_id}/trace")
def get_trace(case_id: str, db: Session = Depends(get_db)):
    case = db.query(CaseDB).filter(CaseDB.case_id == case_id).first()

    if not case:
        raise HTTPException(status_code=404, detail="Case not found")

    steps = []
    if case.identity_check is not None:
        steps.append("identity_validation")
    if case.screening_hits is not None:
        steps.append("screening")
    if case.hit_verdicts is not None:
        steps.append("adjudication")
    if case.risk_assessment is not None:
        steps.append("risk_scoring")
    if case.narrative is not None:
        steps.append("narrative")
    if case.disposition is not None:
        steps.append("disposition")

    return {
        "case_id": case.case_id,
        "application_id": case.application_id,
        "status": case.status,
        "disposition": case.disposition,
        "created_at": str(case.created_at) if case.created_at else None,
        "updated_at": str(case.updated_at) if case.updated_at else None,
        "steps_completed": steps,
    }


@app.get("/cases/{case_id}/stream")
def stream_case(case_id: str):
    TERMINAL_STATUSES = {"APPROVED", "BLOCKED", "REQUIRES_INFO"}

    async def event_generator():
        while True:
            db = SessionLocal()
            try:
                case = db.query(CaseDB).filter(CaseDB.case_id == case_id).first()
                if not case:
                    data = json.dumps({"error": "Case not found"})
                    yield f"data: {data}\n\n"
                    break

                data = json.dumps({
                    "case_id": case.case_id,
                    "status": case.status,
                    "disposition": case.disposition,
                })
                yield f"data: {data}\n\n"

                if case.status in TERMINAL_STATUSES:
                    break
            finally:
                db.close()

            await asyncio.sleep(2)

    return StreamingResponse(event_generator(), media_type="text/event-stream")
