# Finora AI

### Agentic RAG-Based Financial Intelligence Assistant

![Python](https://img.shields.io/badge/Python-3.11-blue)
![FastAPI](https://img.shields.io/badge/FastAPI-Backend-green)
![React](https://img.shields.io/badge/React-Frontend-blue)
![LangChain](https://img.shields.io/badge/LangChain-RAG-orange)
![ChromaDB](https://img.shields.io/badge/ChromaDB-VectorDB-purple)
![SQLite](https://img.shields.io/badge/SQLite-Database-blue)

## Project Overview

Finora AI is an Agentic Retrieval-Augmented Generation (RAG)
based financial intelligence assistant designed to provide
context-aware financial information using document retrieval,
official web search and financial calculation tools.

The system automatically selects appropriate tools based on
the user's query and maintains conversational context.

## Problem Statement

Financial information is distributed across regulatory documents,
banking websites and financial resources.

Users often struggle to find relevant information, understand
complex financial regulations and perform financial calculations.

Traditional AI chatbots may generate inaccurate or unsupported
financial information.

Finora AI aims to address these challenges through evidence-grounded
retrieval, intelligent query routing and formula-based calculations.

## Key Features

- Agentic RAG architecture
- Intelligent query routing
- Query rewriting and decomposition
- Hybrid search using BM25 and vector similarity
- Cross-encoder reranking
- Multi-query retrieval
- Google Gemini LLM integration
- Tavily official website search
- Evidence validation
- Conversational memory
- PDF citations and web source links
- EMI and SIP calculators
- Simple and compound interest calculators
- Persistent chat history
- Dark and light mode interface
- Responsive React frontend
- REST API integration

## Technology Stack

| Component            | Technology            |
| -------------------- | --------------------- |
| Programming Language | Python, JavaScript    |
| Backend              | FastAPI               |
| Frontend             | React, Vite, CSS      |
| LLM                  | Google Gemini         |
| RAG Framework        | LangChain             |
| Vector Database      | ChromaDB              |
| Embeddings           | Sentence Transformers |
| Keyword Retrieval    | BM25                  |
| Reranking            | Cross-Encoder         |
| Web Search           | Tavily API            |
| Database             | SQLite                |
| PDF Processing       | PyMuPDF               |
| Version Control      | Git, GitHub           |

## System Architecture

```mermaid
flowchart TD
    A[User] --> B[React Frontend]
    B --> C[FastAPI Backend]
    C --> D[Master Agent Orchestrator]
    D --> E[Conversational Memory]
    E --> F[Intelligent Query Router]
    F --> G[Agentic RAG]
    F --> H[Tavily Web Search]
    F --> I[Financial Calculator]
    F --> J[Gemini Fallback]
    F --> O[Out of Scope Response]
    G --> K[Hybrid Search and Reranking]
    K --> L[ChromaDB]
    L --> M[Evidence Validation]
    H --> M
    M --> N[Final Response]
    I --> N
    J --> N
    O --> N
    N --> P[SQLite Chat History]
    P --> B
```

## Financial Domains

- Banking regulations
- Digital payments and UPI
- Loans and credit
- Financial cyber fraud
- RBI guidelines
- General financial knowledge

## Financial Calculators

- Equated Monthly Installment (EMI)
- Systematic Investment Plan (SIP)
- Simple Interest
- Compound Interest

## Project Structure

```text
Finora-AI/
├── backend/
│   ├── agents/
│   ├── rag/
│   ├── config.py
│   ├── database.py
│   └── main.py
├── frontend/
│   └── src/
├── data/
├── chroma_db/
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Installation and Setup

### 1. Clone the repository

```bash
git clone https://github.com/09tejaspatil/Finora-AI.git
cd Finora-AI
```

### 2. Create a virtual environment

```bash
python -m venv venv
```

### 3. Activate the virtual environment

Windows:

```powershell
.\venv\Scripts\Activate.ps1
```

Linux or macOS:

```bash
source venv/bin/activate
```

### 4. Install Python dependencies

```bash
pip install -r requirements.txt
```

### 5. Configure environment variables

Create a .env file using .env.example.

Add your own Google Gemini and Tavily API keys.

Never commit actual API keys to GitHub.

### 6. Prepare the knowledge base

Download the relevant official financial PDF documents.

Place them inside the data directory and build the ChromaDB
index using the project's document ingestion pipeline.

### 7. Start the backend

```bash
python -m uvicorn backend.main:app --reload
```

Backend: http://localhost:8000

Swagger API: http://localhost:8000/docs

### 8. Start the frontend

Open another terminal.

```bash
cd frontend
npm install
npm run dev
```

Frontend: http://localhost:5173

## API Endpoints

| Method | Endpoint                | Description               |
| ------ | ----------------------- | ------------------------- |
| GET    | /api/health             | Backend health check      |
| POST   | /api/chat               | Process financial queries |
| POST   | /api/conversations      | Create conversation       |
| GET    | /api/conversations      | Retrieve conversations    |
| GET    | /api/conversations/{id} | Retrieve chat history     |
| DELETE | /api/conversations/{id} | Delete conversation       |

## Example Queries

- What is zero customer liability?
- What are the RBI guidelines for digital lending?
- How can I report financial cyber fraud?
- Calculate EMI for a 5 lakh loan at 9% for 5 years.
- What if I increase the duration to 10 years?
- What is compound interest?

## Future Enhancements

- Docker containerization
- Cloud deployment
- Automated testing
- RAG performance evaluation
- Response latency optimization
- User authentication
- Multilingual financial assistance

## Disclaimer

Finora AI is an educational financial information assistant.
It does not provide personalized financial or investment advice.
Generated responses may contain errors and should be checked
against official financial sources.

## Author

**Tejas Deore**

B.Tech - Artificial Intelligence and Machine Learning

Developed as an AI engineering and full-stack portfolio project.
