# AI Lead Qualifier

An AI agent embedded in Salesforce that reads a lead's notes, researches
relevant context, scores the lead, and drafts a follow-up email — all from
one button on the Lead record page.

## Why this exists

Sales reps spend time manually triaging new leads before their first
follow-up. This automates that first pass: it looks up relevant ICP/product
context, scores the lead against it, and gives the rep a ready-to-edit
email — turning a 10-minute task into a 30-second review.

## Architecture

```
 Lightning Web Component (Lead record page)
              |
              v  (Apex @AuraEnabled method)
      LeadQualifierService.cls
              |
              v  HTTPS callout (Named Credential)
   FastAPI backend  ->  LangGraph agent:
                          1. research_node  (TF-IDF retrieval over ICP/product docs)
                          2. score_node     (LLM scores lead using retrieved context)
                          3. write_node     (LLM drafts follow-up email)
              |
              v
   Result saved back onto the Lead record + shown in the LWC
```

## Why it's built this way (things worth explaining in an interview)

- **3 separate agent steps, not 1 big prompt.** Each step does one job, so
  it's easy to debug, test, and improve independently — e.g. swapping the
  retrieval method later doesn't touch the scoring or writing logic.
- **TF-IDF instead of a vector database.** With a small, fixed knowledge
  base, TF-IDF retrieval is fast, needs no external embedding API, and is
  simple to explain. A vector store (Chroma, etc.) is the natural next
  step if the knowledge base grew to hundreds of documents.
- **Named Credential instead of a hardcoded URL.** Keeps the backend
  endpoint (and any future auth) managed centrally in Salesforce Setup,
  not buried in Apex code — the standard enterprise pattern.
- **Mock LLM mode.** The whole pipeline is testable end-to-end without an
  API key, so development doesn't depend on a live external service.

## Project structure

```
backend/
  knowledge_base.py   - sample ICP/product docs (the RAG source)
  retrieval.py         - TF-IDF retrieval step
  llm_client.py         - LLM wrapper (mock mode + real Groq call)
  agent.py               - LangGraph 3-node agent
  main.py                  - FastAPI app exposing /qualify-lead
  requirements.txt
  .env.example

salesforce/
  classes/
    LeadQualifierService.cls       - Apex callout + save logic
    LeadQualifierServiceTest.cls    - Apex test (mocked callout)
  lwc/leadQualifier/                 - the UI component

docs/
  SALESFORCE_SETUP.md   - custom fields, Named Credential, deployment steps
```

## Running the backend locally

```bash
cd backend
pip install -r requirements.txt
cp .env.example .env          # fill in GROQ_API_KEY when ready
uvicorn main:app --reload --port 8000
```

Test it:
```bash
curl -X POST http://localhost:8000/qualify-lead \
  -H "Content-Type: application/json" \
  -d '{"name":"Jordan Lee","company":"Northbridge Financial","notes":"300 person fintech company, budget around $50k, need this live by end of Q1."}'
```

## Deploying

- **Backend**: deploy `backend/` to Render or Railway (free tier), set
  `GROQ_API_KEY` and `LLM_MOCK_MODE=false` as environment variables there.
- **Salesforce**: see `docs/SALESFORCE_SETUP.md`.

## What I'd add at enterprise scale

- Swap TF-IDF for a proper vector store once the knowledge base grows
- Route scored leads automatically via a Salesforce Flow based on score
- Add a feedback loop where reps rate the AI's suggestions, to track and
  improve accuracy over time
- Use Salesforce's native Agentforce tooling instead of a separate backend
