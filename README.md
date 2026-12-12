# CodeAtlas

Ask questions about a codebase in plain English. CodeAtlas indexes a repository into a vector database, retrieves the code most relevant to your question, and has Gemini answer using only that code.

It is built for getting oriented in an unfamiliar project: "Where is this handled?", "How does this part work?"

## Architecture

```mermaid
flowchart TB
    subgraph Indexing
        direction LR
        A[GitHub URL or local path] --> B[Scanner<br/>source files only]
        B --> C[Chunker<br/>50-line chunks]
        C --> D[Gemini embeddings]
    end
    subgraph Answering
        direction LR
        Q[POST /ask] --> E[Embed question]
        E --> S[Search<br/>filtered by repository]
        S --> X[Context builder]
        X --> L[Gemini LLM]
        L --> R[Answer]
    end
    D --> V[(Qdrant)]
    V --> S
```

| Module | Role |
|---|---|
| `scanner/` | Finds source files and detects their language |
| `chunking/` | Splits files into chunks |
| `embeddings/` | Embedding provider interface (Gemini by default, OpenAI implementation included) |
| `vectorstore/` | Vector store interface and Qdrant implementation |
| `search/`, `context/` | Retrieves chunks and formats them for the prompt |
| `llm/` | LLM provider interface and Gemini implementation |
| `api/` | FastAPI routes |

## Setup

You need Python 3.12+, [uv](https://docs.astral.sh/uv/), Docker, Git and a [Gemini API key](https://aistudio.google.com/apikey).

```bash
git clone https://github.com/SonSah-dev/CodeAtlas.git
cd CodeAtlas
uv sync
echo "GEMINI_API_KEY=your-key-here" > .env
docker compose up -d        # starts Qdrant on localhost:6333
```

## Usage

**1. Index a repository**

```bash
# From GitHub. The repository ID is the repository name.
uv run python -m codeatlas.indexing.cli https://github.com/SonSah-dev/CodeAtlas

# Or from a local folder, with an ID you choose
uv run python -m codeatlas.indexing.cli ./path/to/project my-project
```

**2. Start the API**

```bash
uv run uvicorn codeatlas.main:app
```

Interactive API docs are at http://localhost:8000/docs.

**3. Ask a question**

```bash
curl -X POST http://localhost:8000/ask \
  -H "Content-Type: application/json" \
  -d '{"question": "How are point IDs generated in the vector store?", "repository_id": "CodeAtlas"}'
```

`limit` (default 5) sets how many chunks are retrieved.

Example response (illustrative, written from the source code):

```json
{
  "answer": "Point IDs are deterministic. In `QdrantVectorStore.upsert`, each chunk gets a key made of `repository_id:file_path:chunk_index`, which is hashed with `uuid5` under a fixed namespace. Indexing the same chunk position again produces the same ID, so Qdrant overwrites the point instead of creating a duplicate. Note that chunks which no longer exist, for example from a deleted file, are not removed by this step."
}
```

## Tests

```bash
docker compose up -d
uv run pytest
```

Some tests currently need a running Qdrant and a valid `GEMINI_API_KEY`.

## Limitations

- Files are split every 50 lines, so a function can be cut across two chunks.
- Re-indexing does not remove chunks of code that was deleted or shortened.
- Repositories with the same name get the same ID.
- Chunks are embedded one request at a time, so large repositories index slowly.
- Answer quality has not been formally evaluated.
