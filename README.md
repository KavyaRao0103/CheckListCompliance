# Checklist Compliance Verification System

## Overview

Checklist Compliance is an AI-powered web application that checks whether requirements from a compliance checklist are satisfied by a product manual PDF.

The system uses:

- Python
- Streamlit
- PyMuPDF
- Sentence Transformers
- FAISS
- Ollama
- Llama 3.2
- Pandas
- OpenPyXL

## Workflow

1. Upload a product manual PDF.
2. Upload a compliance checklist.
3. Extract text from the PDF.
4. Split the PDF into searchable chunks.
5. Generate embeddings.
6. Store embeddings in FAISS.
7. Read each checklist requirement.
8. Perform semantic similarity search.
9. Retrieve relevant sections of the manual.
10. Send relevant evidence to the local LLM.
11. Determine PASS or FAIL.
12. Display evidence and page number.
13. Generate an Excel compliance report.

## Checklist Format

The checklist must contain a column named:

Requirement

Example:

| ID | Requirement |
|----|-------------|
| 1 | Battery capacity must be 4000mAh |
| 2 | Product must support Bluetooth 5.0 |
| 3 | Product must support WiFi |

## Installation

Create a virtual environment:

python -m venv venv

Activate on Windows:

venv\Scripts\activate

Install dependencies:

pip install -r requirements.txt

Install Ollama and download the model:

ollama pull llama3.2

Run the application:

streamlit run app.py

Open the Streamlit application in your browser.

## Output

The application provides:

- PASS/FAIL status
- Confidence score
- Evidence
- Reason
- PDF page number
- Similarity score
- Excel compliance report