"""
FastAPI wrapper around the agent graph. This is the one HTTPS endpoint
that the Salesforce Apex class will call.

Run locally:    uvicorn main:app --reload --port 8000
Test locally:   curl -X POST http://localhost:8000/qualify-lead \
                    -H "Content-Type: application/json" \
                    -d '{"name":"Jordan Lee","company":"Northbridge Financial","notes":"..."}'
"""

from dotenv import load_dotenv
load_dotenv()

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field

from agent import build_graph

app = FastAPI(title="Lead Qualifier Agent")
graph = build_graph()


class LeadRequest(BaseModel):
    name: str = Field(..., min_length=1)
    company: str = Field(..., min_length=1)
    notes: str = Field(..., min_length=1)


class LeadResponse(BaseModel):
    score: int
    reasoning: list[str]
    draft_email: str
    retrieved_context: list[dict]


@app.get("/health")
def health():
    return {"status": "ok"}


@app.post("/qualify-lead", response_model=LeadResponse)
def qualify_lead(lead: LeadRequest):
    try:
        result = graph.invoke({
            "name": lead.name,
            "company": lead.company,
            "notes": lead.notes,
        })
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

    return LeadResponse(
        score=result["score"],
        reasoning=result["reasoning"],
        draft_email=result["draft_email"],
        retrieved_context=result["retrieved_context"],
    )
