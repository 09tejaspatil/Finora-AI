
from langchain_huggingface import HuggingFaceEmbeddings

from backend.config import EMBEDDING_MODEL
from backend.rag.document_loader import load_all_documents
from backend.rag.text_splitter import split_documents


def get_embeddings():

    embeddings = HuggingFaceEmbeddings(
        model_name=EMBEDDING_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True}
    )

    return embeddings


if __name__ == "__main__":

    documents = load_all_documents()
    chunks = split_documents(documents)

    print("\nLoading embedding model...")

    embeddings = get_embeddings()

    texts = [chunk.page_content for chunk in chunks]

    vectors = embeddings.embed_documents(texts)

    print("\nEmbeddings generated successfully!")
    print("Total chunks:", len(chunks))
    print("Total vectors:", len(vectors))
    print("Vector dimensions:", len(vectors[0]))

    print("\nSample vector (first 10 values):")
    print(vectors[0][:10])
