
from langchain_chroma import Chroma
from backend.config import CHROMA_DB_PATH, TOP_K
from backend.rag.embeddings import get_embeddings
from backend.rag.document_loader import load_all_documents
from backend.rag.text_splitter import split_documents

COLLECTION_NAME = "finora_financial_docs"


def get_vector_store():

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=get_embeddings(),
        persist_directory=str(CHROMA_DB_PATH),
        collection_metadata={"hnsw:space": "cosine"}
    )


def create_vector_store():

    documents = load_all_documents()
    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("No chunks available.")

    print("\nCreating ChromaDB vector database...")

    vector_store = get_vector_store()

    ids = [
        f"financial_chunk_{i}"
        for i in range(len(chunks))
    ]

    vector_store.add_documents(
        documents=chunks,
        ids=ids
    )

    print("\nVector database created successfully!")
    print("Chunks indexed:", len(chunks))
    print("Database location:", CHROMA_DB_PATH)

    return vector_store


def search_documents(query, k=TOP_K):

    vector_store = get_vector_store()

    return vector_store.similarity_search(
        query=query,
        k=k
    )


if __name__ == "__main__":

    vector_store = create_vector_store()

    query = "What happens if a UPI transaction fails?"

    print("\nTesting semantic search...")
    print("Question:", query)

    results = vector_store.similarity_search(
        query=query,
        k=3
    )

    for index, doc in enumerate(results, start=1):

        print(f"\nResult {index}")
        print("Source:", doc.metadata["source"])
        print("Page:", doc.metadata["page"])
        print("Content:", doc.page_content[:500])

    print("\nSemantic search test completed!")
