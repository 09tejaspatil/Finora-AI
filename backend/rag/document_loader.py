
import pymupdf
from langchain_core.documents import Document
from backend.config import DATA_DIR


def load_pdf(file_path):
    documents = []

    with pymupdf.open(file_path) as pdf:
        for page_number, page in enumerate(pdf, start=1):
            text = page.get_text().strip()

            if text:
                documents.append(
                    Document(
                        page_content=text,
                        metadata={
                            "source": file_path.name,
                            "page": page_number,
                            "category": file_path.parent.name,
                            "file_path": str(file_path)
                        }
                    )
                )

    return documents


def load_all_documents():
    all_documents = []
    pdf_files = sorted(DATA_DIR.rglob("*.pdf"))

    if not pdf_files:
        raise FileNotFoundError("No PDF files found.")

    for file_path in pdf_files:
        print(f"Loading: {file_path.name}")
        all_documents.extend(load_pdf(file_path))

    print(f"Total PDFs found: {len(pdf_files)}")
    print(f"Total pages loaded: {len(all_documents)}")

    return all_documents


if __name__ == "__main__":
    documents = load_all_documents()

    if documents:
        print("\nDocument extraction successful!")
        print(documents[0].page_content[:500])
        print(documents[0].metadata)
    else:
        print("No readable text found.")
