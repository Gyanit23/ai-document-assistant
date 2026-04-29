# AI Document Assistant (RAG Chatbot)

A Retrieval-Augmented Generation (RAG) chatbot that lets you upload documents and chat with them using AI.

## Features

- Upload PDF, DOCX, and TXT documents
- Automatic text chunking and vector embedding
- Semantic search over your documents
- Conversational AI with source citations
- Clean, responsive UI

## Tech Stack

- **Backend**: Python, FastAPI, LangChain, ChromaDB, OpenAI
- **Frontend**: React, TypeScript, Tailwind CSS, Vite

## Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- OpenAI API key

### Backend

```bash
cd backend
python -m venv venv
# Windows
venv\Scripts\activate
# macOS/Linux
source venv/bin/activate

pip install -r requirements.txt
cp .env.example .env
# Edit .env and add your OPENAI_API_KEY
uvicorn main:app --reload
```

### Frontend

```bash
cd frontend
npm install
npm run dev
```

Open http://localhost:5173 in your browser.

## Usage

1. Upload one or more documents using the upload panel
2. Wait for processing (chunking + embedding)
3. Ask questions about your documents in the chat
4. The assistant will answer with relevant context and cite sources

## Project Structure

```
├── backend/
│   ├── main.py              # FastAPI app entry point
│   ├── routers/
│   │   ├── documents.py     # Document upload & management
│   │   └── chat.py          # Chat & RAG endpoints
│   ├── services/
│   │   ├── document_processor.py  # Chunking & embedding
│   │   ├── vector_store.py        # ChromaDB operations
│   │   └── rag_chain.py           # LangChain RAG pipeline
│   ├── models/
│   │   └── schemas.py       # Pydantic models
│   ├── requirements.txt
│   └── .env.example
└── frontend/
    ├── src/
    │   ├── components/
    │   │   ├── ChatWindow.tsx
    │   │   ├── MessageBubble.tsx
    │   │   ├── DocumentUpload.tsx
    │   │   └── DocumentList.tsx
    │   ├── hooks/
    │   │   └── useChat.ts
    │   ├── api/
    │   │   └── client.ts
    │   ├── types/
    │   │   └── index.ts
    │   ├── App.tsx
    │   └── main.tsx
    ├── package.json
    └── vite.config.ts
```
