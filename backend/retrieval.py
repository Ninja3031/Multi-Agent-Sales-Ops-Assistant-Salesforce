"""
Retrieval step for the agent's "Researcher" node.

Uses TF-IDF + cosine similarity instead of a vector DB / embedding API.
This is a deliberate choice for a small, fixed knowledge base (5 docs):
it needs no external API calls, no vector database, and is fast to run
locally — while still being genuine retrieval, not string matching.

If this were scaled to hundreds/thousands of docs, the natural next step
would be swapping this module for a proper embedding model + vector store
(e.g. Chroma) without touching the rest of the agent.
"""

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from knowledge_base import DOCUMENTS


class Retriever:
    def __init__(self, documents=None):
        self.documents = documents or DOCUMENTS
        self.texts = [doc["text"] for doc in self.documents]
        self.vectorizer = TfidfVectorizer(stop_words="english")
        self.doc_matrix = self.vectorizer.fit_transform(self.texts)

    def retrieve(self, query: str, top_k: int = 2):
        """Return the top_k most relevant documents for a query string."""
        query_vec = self.vectorizer.transform([query])
        scores = cosine_similarity(query_vec, self.doc_matrix)[0]

        ranked_indices = scores.argsort()[::-1][:top_k]
        results = []
        for idx in ranked_indices:
            results.append({
                "id": self.documents[idx]["id"],
                "title": self.documents[idx]["title"],
                "text": self.documents[idx]["text"],
                "score": round(float(scores[idx]), 3),
            })
        return results


if __name__ == "__main__":
    # Quick standalone test
    retriever = Retriever()
    sample_lead_notes = (
        "We're a 300 person fintech company looking to modernize our CRM. "
        "Budget is around $50k, need something live by end of Q1. "
        "Both our IT lead and Head of Sales are involved in this eval."
    )
    results = retriever.retrieve(sample_lead_notes, top_k=2)
    for r in results:
        print(f"[{r['score']}] {r['title']}")
