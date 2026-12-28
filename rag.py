"""On-device Q&A over one PDF. Everything runs locally through Ollama."""
import re
import fitz  # PyMuPDF
import numpy as np
import ollama
from rank_bm25 import BM25Okapi

PDF_PATH = "document.pdf"
LLM = "hf.co/ibm-granite/granite-3.3-2b-instruct-GGUF:Q4_K_M"
EMBEDDER = "hf.co/nomic-ai/nomic-embed-text-v1.5-GGUF:Q4_K_M"
NOT_FOUND = "Not found in the document."


def words(text):
    return re.findall(r"\w+", text.lower())


def load_chunks(path=PDF_PATH, size=200, overlap=40):
    """Split each page into overlapping word windows, keeping the page number."""
    chunks = []
    for number, page in enumerate(fitz.open(path), start=1):
        tokens = page.get_text().split()
        for start in range(0, len(tokens), size - overlap):
            chunks.append({"page": number, "text": " ".join(tokens[start:start + size])})
    if not chunks:
        raise ValueError("No text found. Is the PDF a scan?")
    return chunks


def embed(texts):
    vectors = np.array(ollama.embed(model=EMBEDDER, input=texts)["embeddings"])
    return vectors / np.linalg.norm(vectors, axis=1, keepdims=True)


class Assistant:
    def __init__(self, path=PDF_PATH):
        self.chunks = load_chunks(path)
        texts = ["search_document: " + c["text"] for c in self.chunks]
        self.vectors = np.vstack([embed(texts[i:i + 32]) for i in range(0, len(texts), 32)])
        self.bm25 = BM25Okapi([words(c["text"]) for c in self.chunks])

    def retrieve(self, question, mode="hybrid", k=4):
        similarity = self.vectors @ embed(["search_query: " + question])[0]
        rankings = [np.argsort(-similarity)]
        if mode == "hybrid":
            rankings.append(np.argsort(-self.bm25.get_scores(words(question))))
        # Reciprocal rank fusion: a chunk ranked high in either list scores well.
        scores = {}
        for ranking in rankings:
            for rank, index in enumerate(ranking[:20]):
                scores[index] = scores.get(index, 0) + 1 / (60 + rank)
        best = sorted(scores, key=scores.get, reverse=True)[:k]
        return [self.chunks[i] for i in best]

    def answer(self, question, mode="hybrid"):
        passages = self.retrieve(question, mode)
        context = "\n\n".join(f"[Page {p['page']}] {p['text']}" for p in passages)
        system = (
            "Answer only from the passages given. Cite the page as (Page N). "
            f"If the passages do not contain the answer, reply exactly: {NOT_FOUND}"
        )
        reply = ollama.chat(
            model=LLM,
            messages=[
                {"role": "system", "content": system},
                {"role": "user", "content": f"Passages:\n{context}\n\nQuestion: {question}"},
            ],
            options={"temperature": 0, "num_ctx": 4096},
        )
        return reply["message"]["content"].strip(), passages
