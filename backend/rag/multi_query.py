
from backend.config import TOP_K

from backend.agents.query_router import route_query
from backend.agents.query_decomposer import decompose_query

from backend.rag.reranker import retrieve_and_rerank


def multi_query_retrieval(question, top_k=TOP_K):

    question = question.strip()

    if not question:
        raise ValueError("Question cannot be empty.")

    # Step 1: Understand the question

    routing = route_query(question)

    rewritten_query = routing["rewritten_query"]
    complexity = routing["complexity"]

    # Step 2: Generate search queries

    sub_queries = decompose_query(
        rewritten_query,
        complexity
    )

    search_queries = list(dict.fromkeys(
        [question, rewritten_query] + sub_queries
    ))

    # Step 3: Retrieve documents for each query

    unique_documents = {}
    scores = {}

    for query in search_queries:

        documents = retrieve_and_rerank(query)

        for rank, doc in enumerate(documents, start=1):

            document_key = (
                doc.metadata.get("source"),
                doc.metadata.get("page"),
                doc.page_content
            )

            unique_documents[document_key] = doc

            # Reciprocal Rank Fusion

            scores[document_key] = (
                scores.get(document_key, 0)
                + 1 / (60 + rank)
            )

    # Step 4: Rank combined documents

    ranked_keys = sorted(
        scores,
        key=scores.get,
        reverse=True
    )

    final_documents = [
        unique_documents[key]
        for key in ranked_keys[:top_k]
    ]

    return {
        "question": question,
        "rewritten_query": rewritten_query,
        "complexity": complexity,
        "route": routing["route"],
        "search_queries": search_queries,
        "documents": final_documents
    }


if __name__ == "__main__":

    question = (
        "What is the compensation for "
        "a failed UPI transaction?"
    )

    print("\nFINORA AI - MULTI-QUERY RETRIEVAL TEST")

    result = multi_query_retrieval(question)

    print("\nOriginal Question:")
    print(result["question"])

    print("\nComplexity:")
    print(result["complexity"])

    print("\nSearch Queries:")

    for index, query in enumerate(
        result["search_queries"], 1
    ):
        print(f"{index}. {query}")

    print("\nRetrieved Documents:")

    for index, doc in enumerate(
        result["documents"], 1
    ):

        print(f"\nDocument {index}")

        print(
            "Source:",
            doc.metadata.get("source")
        )

        print(
            "Page:",
            doc.metadata.get("page")
        )

        print(
            "Content:",
            doc.page_content[:1200]
        )

        print("-" * 60)

    print("\nMulti-query retrieval completed.")
