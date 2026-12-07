
from functools import lru_cache
from sentence_transformers import CrossEncoder

from backend.rag.hybrid_search import hybrid_search


@lru_cache(maxsize=1)
def get_reranker():

    return CrossEncoder(
        "cross-encoder/ms-marco-MiniLM-L-6-v2",
        device="cpu"
    )


def rerank_documents(question, documents, top_k=5):

    if not documents:
        return []

    model = get_reranker()

    pairs = [
        (question, doc.page_content)
        for doc in documents
    ]

    scores = model.predict(pairs)

    ranked_results = sorted(
        zip(documents, scores),
        key=lambda item: float(item[1]),
        reverse=True
    )

    return [
        doc for doc, score
        in ranked_results[:top_k]
    ]


def retrieve_and_rerank(question, top_k=5):

    documents = hybrid_search(
        question,
        top_k=15
    )

    return rerank_documents(
        question,
        documents,
        top_k=top_k
    )


if __name__ == "__main__":

    question = input("Enter your question: ")

    results = retrieve_and_rerank(question)

    print("\nTop relevant sources:\n")

    for index, doc in enumerate(results, start=1):

        print(
            f"{index}. "
            f"{doc.metadata.get('source')} | "
            f"Page {doc.metadata.get('page')}"
        )

    print("\nReranking completed successfully!")

