
from langchain_text_splitters import RecursiveCharacterTextSplitter

from backend.config import CHUNK_SIZE, CHUNK_OVERLAP
from backend.rag.document_loader import load_all_documents


def split_documents(documents):

    if not documents:
        raise ValueError("No documents available for splitting.")

    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=CHUNK_SIZE,
        chunk_overlap=CHUNK_OVERLAP,
        length_function=len,
        separators=["\n\n", "\n", " ", ""]
    )

    chunks = text_splitter.split_documents(documents)

    for index, chunk in enumerate(chunks):
        chunk.metadata["chunk_id"] = index

    print(f"Total document pages: {len(documents)}")
    print(f"Total chunks created: {len(chunks)}")

    return chunks


if __name__ == "__main__":

    documents = load_all_documents()

    chunks = split_documents(documents)

    if chunks:
        print("\nText chunking successful!")

        print("\nSample chunk:")
        print(chunks[0].page_content)

        print("\nChunk metadata:")
        print(chunks[0].metadata)

        print("\nChunk length:")
        print(len(chunks[0].page_content))

    else:
        print("No chunks were generated.")
