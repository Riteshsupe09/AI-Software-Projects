import os
import sys
from pathlib import Path

import PyPDF2
from google import genai
from google.genai import types
from langchain_text_splitters import RecursiveCharacterTextSplitter


def extract_text_from_pdf(pdf_path: str) -> str:
    """Extract selectable text from every page of a PDF."""
    text_parts = []
    with open(pdf_path, "rb") as pdf_file:
        reader = PyPDF2.PdfReader(pdf_file)
        for page_number, page in enumerate(reader.pages, start=1):
            page_text = page.extract_text() or ""
            if page_text.strip():
                text_parts.append(page_text)
    return "\n".join(text_parts)


def build_chunks(text: str) -> list[str]:
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200,
    )
    return splitter.split_text(text)


def ask_gemini(client: genai.Client, context: str, question: str) -> str:
    prompt = (
        "Answer the question using only the supplied PDF context. "
        "If the answer is not present in the context, say that the "
        "provided context does not contain enough information.\n\n"
        f"PDF context:\n{context}\n\n"
        f"Question: {question}\n"
        "Answer:"
    )
    response = client.models.generate_content(
        model="gemini-2.5-flash",
        contents=prompt,
        config=types.GenerateContentConfig(tools=[]),
    )
    return response.text or "The model returned an empty response."


def main():
    if len(sys.argv) < 2:
        print("Usage: python chatbot.py path/to/document.pdf")
        raise SystemExit(1)

    pdf_path = Path(sys.argv[1])
    if not pdf_path.is_file() or pdf_path.suffix.lower() != ".pdf":
        print("Please provide a valid PDF file path.")
        raise SystemExit(1)

    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        print("Set the GEMINI_API_KEY environment variable before running.")
        raise SystemExit(1)

    try:
        pdf_text = extract_text_from_pdf(str(pdf_path))
    except Exception as exc:
        print(f"Could not read the PDF: {exc}")
        raise SystemExit(1)

    if not pdf_text.strip():
        print("No selectable text was found. Scanned PDFs may need OCR.")
        raise SystemExit(1)

    chunks = build_chunks(pdf_text)
    if not chunks:
        print("No text chunks were created from this PDF.")
        raise SystemExit(1)

    print(f"PDF loaded. Extracted {len(pdf_text)} characters.")
    print(f"Created {len(chunks)} text chunks.")

    # Faithful to the original practical: use the first three chunks as context.
    # This prototype does not implement embeddings or vector-based retrieval.
    context = "\n\n".join(chunks[:3])
    client = genai.Client(api_key=api_key)

    print("\nAsk questions about the PDF. Type 'exit' to quit.")
    while True:
        question = input("\nQuestion: ").strip()
        if question.lower() == "exit":
            break
        if not question:
            print("Please enter a question.")
            continue
        try:
            print("\nAnswer:", ask_gemini(client, context, question))
        except Exception as exc:
            print(f"\nGemini request failed: {exc}")


if __name__ == "__main__":
    main()
