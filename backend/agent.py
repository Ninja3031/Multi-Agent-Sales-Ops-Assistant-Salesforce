"""
The agent: 3 small, single-purpose steps chained together with LangGraph.

    research_node -> score_node -> write_node

Each node does ONE job and only reads/writes specific keys in the shared
state. This is the whole "agentic" story: not one big prompt trying to
do everything, but a pipeline where each step is simple and debuggable
on its own.
"""

import json
from typing import TypedDict, List
from langgraph.graph import StateGraph, END

from retrieval import Retriever
from llm_client import LLMClient

retriever = Retriever()
llm = LLMClient()


class LeadState(TypedDict):
    name: str
    company: str
    notes: str
    retrieved_context: List[dict]
    score: int
    reasoning: List[str]
    draft_email: str


def research_node(state: LeadState) -> LeadState:
    """Step 1: retrieve relevant ICP/product docs based on the lead's notes."""
    query = f"{state['company']} {state['notes']}"
    results = retriever.retrieve(query, top_k=2)
    state["retrieved_context"] = results
    return state


def score_node(state: LeadState) -> LeadState:
    """Step 2: score the lead using the retrieved context."""
    context_text = "\n".join(f"- {r['title']}: {r['text']}" for r in state["retrieved_context"])

    system_prompt = (
        "You are a lead scoring assistant. Score the lead from 0-100 based on "
        "fit with the company's ICP, using the provided context. Respond ONLY "
        "with JSON: {\"score\": int, \"reasoning\": [string, string, string]}"
    )
    user_prompt = (
        f"Lead: {state['name']} at {state['company']}\n"
        f"Notes: {state['notes']}\n\n"
        f"Relevant context:\n{context_text}"
    )

    raw = llm.complete(system_prompt, user_prompt)
    parsed = _extract_json(raw)
    state["score"] = parsed["score"]
    state["reasoning"] = parsed["reasoning"]
    return state


def _extract_json(raw: str) -> dict:
    """
    Real LLMs often wrap JSON in ```json fences or add a stray sentence
    before/after it. Strip fences and grab the first {...} block so a
    slightly chatty response doesn't crash the pipeline.
    """
    cleaned = raw.strip()
    if cleaned.startswith("```"):
        cleaned = cleaned.strip("`")
        cleaned = cleaned.replace("json\n", "", 1) if cleaned.startswith("json\n") else cleaned

    start = cleaned.find("{")
    end = cleaned.rfind("}")
    if start == -1 or end == -1:
        raise ValueError(f"No JSON object found in LLM response: {raw!r}")

    return json.loads(cleaned[start:end + 1])


def write_node(state: LeadState) -> LeadState:
    """Step 3: draft a follow-up email using the score + reasoning."""
    system_prompt = (
        "You are a sales assistant. Write a short, friendly follow-up email "
        "to this lead based on their notes and qualification reasoning."
    )
    user_prompt = (
        f"Lead: {state['name']} at {state['company']}\n"
        f"Notes: {state['notes']}\n"
        f"Score: {state['score']}\n"
        f"Reasoning: {', '.join(state['reasoning'])}"
    )

    state["draft_email"] = llm.complete(system_prompt, user_prompt)
    return state


def build_graph():
    graph = StateGraph(LeadState)
    graph.add_node("research", research_node)
    graph.add_node("score", score_node)
    graph.add_node("write", write_node)

    graph.set_entry_point("research")
    graph.add_edge("research", "score")
    graph.add_edge("score", "write")
    graph.add_edge("write", END)

    return graph.compile()


if __name__ == "__main__":
    app = build_graph()
    result = app.invoke({
        "name": "Jordan Lee",
        "company": "Northbridge Financial",
        "notes": (
            "300 person fintech company, budget around $50k, need this live "
            "by end of Q1. Both IT lead and Head of Sales are on the eval."
        ),
    })

    print("\n--- RETRIEVED CONTEXT ---")
    for r in result["retrieved_context"]:
        print(f"  [{r['score']}] {r['title']}")

    print("\n--- SCORE ---")
    print(result["score"])

    print("\n--- REASONING ---")
    for r in result["reasoning"]:
        print(f"  - {r}")

    print("\n--- DRAFT EMAIL ---")
    print(result["draft_email"])
