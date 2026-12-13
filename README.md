# RepoMind

An AI-powered GitHub codebase intelligence assistant using
Retrieval-Augmented Generation (RAG).

RepoMind enables developers to explore GitHub repositories,
understand application architecture, analyze implementation
details, and ask contextual questions about source code.

## Features

- GitHub repository ingestion using GitPython
- Language-aware source code chunking
- GPU-accelerated Hugging Face embeddings
- Persistent ChromaDB vector storage
- Hybrid retrieval using dense search and BM25
- Reciprocal Rank Fusion
- Cross-encoder reranking
- Conversational query rewriting
- Commit-specific GitHub source citations
- Local open-source LLM inference
- React.js frontend with Aurora Glass theme
- FastAPI REST backend
- RAGAS retrieval evaluation
- LangSmith observability
- Docker-based local deployment
- Automated API testing and GitHub Actions CI

## Technology Stack

### AI and Machine Learning

Python, LangChain, PyTorch, CUDA, Hugging Face,
Sentence Transformers, Qwen, BM25 and RAGAS.

### Backend

FastAPI, Pydantic, GitPython and ChromaDB.

### Frontend

React.js, Vite, Tailwind CSS and Axios.

### DevOps

Docker, Docker Compose, Nginx and GitHub Actions.

## Architecture

```mermaid
flowchart TD
    A[GitHub Repository] --> B[Repository Ingestion]
    B --> C[Code Chunking]
    C --> D[Embeddings]
    D --> E[(ChromaDB)]
    F[React Frontend] --> G[FastAPI]
    G --> H[Query Rewriting]
    H --> I[Hybrid Retrieval]
    E --> I
    I --> J[Rank Fusion]
    J --> K[Cross Encoder Reranking]
    K --> L[Qwen LLM]
    L --> M[Answer with Citations]
    M --> F
```

## Local Development

Requires Python 3.12, Node.js 24 and Git.

### Backend

```powershell
py -3.12 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn backend.app.main:app --port 8000
```

### Frontend

```powershell
cd frontend
npm ci
npm run dev
```

Open http://localhost:5173.

## Docker Deployment

```powershell
Copy-Item .env.example .env
docker compose up --build -d
```

For GPU-enabled deployment:

```powershell
docker compose -f compose.yaml -f compose.gpu.yaml up --build -d
```

Open http://localhost:8080.

## Evaluation

Index the RepoMind repository using the application.

```powershell
python -m evaluation.evaluate_retrieval
python -m evaluation.evaluate_answers
```

The evaluation pipeline measures precision, recall,
mean reciprocal rank, hit rate and response latency.

## API Documentation

Swagger UI is available at:

http://localhost:8000/docs

## Project Status

An AI engineering portfolio application designed for
local, single-user repository analysis.

## Future Work

### Code search and evaluation

- [ ] Use Tree-sitter to split code at function and class boundaries where possible.
- [ ] Compare code-specific embedding models with MiniLM across multiple repositories and languages.
- [ ] Evaluate answer correctness and check whether cited lines support each claim.
- [ ] Explore dependency graphs to answer questions such as “Which callers would a change to this method affect?”

### Performance and access

- [ ] Reuse embeddings for unchanged code across commits while keeping citations tied to the indexed revision.
- [ ] Stream answers to the chat interface and measure time to first token alongside total response time.
- [ ] Support private GitHub repositories with per-user authorization checks before indexing and retrieval.

## Author

Utkarsh Trivedi