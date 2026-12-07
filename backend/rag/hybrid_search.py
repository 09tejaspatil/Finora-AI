
import re
from functools import lru_cache
from collections import defaultdict

from rank_bm25 import BM25Okapi
from langchain_core.documents import Document

from backend.rag.vector_store import get_vector_store


def tokenize(text):
    return re.findall(r"\w+", text.lower())


@lru_cache(maxsize=1)
def get_search_resources():

    store = get_vector_store()

    data = store.get(
        include=["documents", "metadatas"]
    )

    documents = {}

    for doc_id, text, metadata in zip(
        data["ids"],
        data["documents"],
        data["metadatas"]
    ):
        documents[doc_id] = Document(
            id=doc_id,
            page_content=text,
            metadata=metadata or {}
        )

    if not documents:
        raise ValueError("Vector database is empty.")

    ids = list(documents.keys())

    corpus = [
        tokenize(documents[doc_id].page_content)
        for doc_id in ids
    ]

    bm25 = BM25Okapi(corpus)

    return store, documents, ids, bm25


def hybrid_search(question, top_k=5):

    store, documents, ids, bm25 = get_search_resources()

    candidate_k = min(15, len(ids))

    # 1. Semantic search
    semantic_results = store.similarity_search(
        question,
        k=candidate_k
    )

    # 2. Keyword search
    keyword_scores = bm25.get_scores(
        tokenize(question)
    )

    keyword_indices = sorted(
        range(len(ids)),
        key=lambda i: keyword_scores[i],
        reverse=True
    )

    keyword_indices = [
        i for i in keyword_indices
        if keyword_scores[i] > 0
    ][:candidate_k]

    # 3. Combine rankings using RRF
    scores = defaultdict(float)
    rrf_constant = 60

    for rank, doc in enumerate(
        semantic_results, start=1
    ):
        if doc.id in documents:
            scores[doc.id] += 1 / (
                rrf_constant + rank
            )

    for rank, index in enumerate(
        keyword_indices, start=1
    ):
        doc_id = ids[index]

        scores[doc_id] += 1 / (
            rrf_constant + rank
        )

    # 4. Rank combined results
    ranked_ids = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    # 5. Return top documents
    return [
        documents[doc_id]
        for doc_id in ranked_ids[:top_k]
    ]


if __name__ == "__main__":

    print("=" * 60)
    print("FINORA AI - HYBRID SEARCH TEST")
    print("=" * 60)

    question = input("\nEnter your question: ")

    results = hybrid_search(question)

    for index, doc in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("-" * 60)

        print("Source:", doc.metadata.get("source"))
        print("Page:", doc.metadata.get("page"))
        print("Category:", doc.metadata.get("category"))

        print("\nContent:")
        print(doc.page_content[:600])

    print("\nHybrid search test completed!")
