# PDF-Based AI Chatbot with Google Gemini

A command-line prototype that extracts text from a PDF, splits it into overlapping chunks, and uses Google Gemini 2.5 Flash to answer questions using a limited section of the document as context.

## Features
- Reads selectable text from PDF files using PyPDF2.
- Splits extracted text into 1,000-character chunks with 200-character overlap.
- Sends the first three chunks and the user's question to Gemini 2.5 Flash.
- Provides an interactive question-and-answer loop.
- Handles missing API keys, invalid PDFs, empty PDFs, and API errors.

## Technology stack
Python, Google GenAI SDK, Gemini 2.5 Flash, PyPDF2, LangChain text splitters.

## Setup
```bash
python -m venv .venv
# Windows:
.venv\Scripts\activate
# macOS/Linux:
source .venv/bin/activate

pip install -r requirements.txt
```

Set your Gemini API key as an environment variable. Do not hard-code or commit API keys.

**Windows PowerShell**
```powershell
$env:GEMINI_API_KEY="your_api_key"
```

**macOS/Linux**
```bash
export GEMINI_API_KEY="your_api_key"
```

Run:
```bash
python chatbot.py path/to/document.pdf
```

## How it works
1. Read each PDF page and extract selectable text.
2. Split the extracted text into overlapping chunks.
3. Join the first three chunks into a context string.
4. Send the context and question to Gemini 2.5 Flash.
5. Print the generated answer.

## Important implementation scope
This version reflects the supplied practical code. Although the original notebook installed FAISS and related packages, it did not create embeddings, build a FAISS index, or retrieve semantically relevant chunks. It currently uses the first three chunks as context. Therefore, this should be described as a PDF-context chatbot prototype, not as a completed vector-search/RAG implementation.

Scanned PDFs without an embedded text layer may require OCR. The quality of answers is limited by the selected context window and the extracted text.
