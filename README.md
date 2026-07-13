# Custom Search Engine

A small Python command-line semantic search engine that can:

1. scrape a webpage,
2. extract readable text,
3. split the text into smaller chunks,
4. generate OpenAI embedding vectors for those chunks,
5. store the vectors and metadata in Qdrant,
6. run semantic search over the indexed content.

The project is currently a local CLI-based Retrieval/Search foundation. It does **not yet generate final natural-language answers** from search results, although `LLM_MODEL` is already defined in `config.py` and can be used later for a RAG-style answer endpoint.

---

## Repository Layout

```text
custom-search-engine/
├── .gitignore
├── config.py          # Environment/config constants: OpenAI key, Qdrant URL, models, chunk settings
├── scraper.py         # Webpage downloader, HTML cleaner, text extraction, chunking
├── embedder.py        # OpenAI embedding client wrapper
├── vector_db.py       # Qdrant collection, upsert, search, and stats wrapper
├── main.py            # Typer CLI entrypoint: init, add, search, stats
└── requirements.txt   # Python dependencies; currently encoded as UTF-16 LE
```

---

## High-Level Architecture

```text
                         ┌──────────────────────────┐
                         │        User / CLI         │
                         │ python main.py <command>  │
                         └────────────┬─────────────┘
                                      │
                                      ▼
                         ┌──────────────────────────┐
                         │          main.py          │
                         │ Typer command dispatcher  │
                         └──────┬─────────┬─────────┘
                                │         │
            add <url> path ─────┘         └──── search <query> path
                                │                   │
                                ▼                   ▼
                    ┌──────────────────┐   ┌──────────────────┐
                    │    scraper.py     │   │   embedder.py     │
                    │ scrape_url()      │   │ get_embedding()   │
                    │ chunk_text()      │   │ OpenAI Embedding  │
                    └────────┬─────────┘   └────────┬─────────┘
                             │                      │
                             ▼                      ▼
                    ┌──────────────────┐   ┌──────────────────┐
                    │   embedder.py     │   │   vector_db.py    │
                    │ batch_embed()     │   │ search()          │
                    │ OpenAI Embedding  │   │ Qdrant similarity │
                    └────────┬─────────┘   └────────┬─────────┘
                             │                      │
                             ▼                      ▼
                    ┌──────────────────────────────────────────┐
                    │                Qdrant                    │
                    │ Collection: documents                    │
                    │ Vector: 1536-dim cosine similarity       │
                    │ Payload: text, url, title, chunk_index   │
                    └──────────────────────────────────────────┘
```

---

## Runtime Data Flow

### 1. Initialization Flow

Command:

```bash
python main.py init
```

Flow:

```text
main.py:init()
  └── VectorDB()
        └── QdrantClient(url=QDRANT_URL)
  └── create_collection(vector_size=1536)
        └── qdrant.recreate_collection(
              collection_name="documents",
              vectors_config=VectorParams(size=1536, distance=COSINE)
            )
```

Important note: `recreate_collection()` deletes and recreates the collection. Running `init` again can wipe previously indexed vectors.

---

### 2. Indexing / Add URL Flow

Command:

```bash
python main.py add "https://example.com"
```

Flow:

```text
main.py:add(url)
  └── scrape_url(url)
        ├── requests.get(url, headers=User-Agent, timeout=10)
        ├── BeautifulSoup(response.content, "html.parser")
        ├── remove script/style/nav/footer/header elements
        └── return {url, title, text}

  └── chunk_text(doc["text"], chunk_size=500, overlap=50)
        └── split extracted page text into overlapping character chunks

  └── batch_embed(chunks)
        └── OpenAI embeddings.create(input=batch, model="text-embedding-3-small")

  └── build Qdrant PointStruct list
        └── each point contains:
              id: UUID string
              vector: embedding vector
              payload: {
                text: chunk,
                url: original URL,
                title: page title,
                chunk_index: chunk number
              }

  └── VectorDB().upsert(points)
        └── qdrant.upsert(collection_name="documents", points=points)
```

---

### 3. Semantic Search Flow

Command:

```bash
python main.py search "your search query" --k 5
```

Flow:

```text
main.py:search(query, k)
  └── get_embedding(query)
        └── OpenAI embeddings.create(input=[query], model="text-embedding-3-small")

  └── VectorDB().search(query_embedding, limit=k)
        └── qdrant.query_points(collection_name="documents", query=query_embedding, limit=k)

  └── print result cards
        ├── score
        ├── title
        ├── URL
        └── first 200 characters of matching chunk text
```

---

## Source Code Walkthrough

## `config.py`

Purpose: central configuration file.

```python
import os
from dotenv import load_dotenv
load_dotenv()
```

Loads variables from a local `.env` file into the Python process.

```python
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
QDRANT_URL = os.getenv("QDRANT_URL", "http://localhost:6333")
```

Reads the OpenAI API key and Qdrant URL. If `QDRANT_URL` is missing, the app assumes Qdrant is running locally on port `6333`.

```python
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K = 5
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o-mini"
COLLECTION_NAME = "documents"
VECTOR_SIZE = 1536
```

Defines chunking, default result count, embedding model, future LLM model, Qdrant collection name, and vector dimension.

Important implementation details:

- `text-embedding-3-small` produces 1536-dimensional vectors, so `VECTOR_SIZE = 1536` matches the selected embedding model.
- `LLM_MODEL` is not currently used by the code. It is ready for future RAG answer generation.
- `print("✅ Config loaded successfully!")` runs every time any module imports `config.py`. This is useful for early testing but noisy for production.

Recommended improvement:

```python
if __name__ == "__main__":
    print("✅ Config loaded successfully!")
```

or move logging to the CLI layer.

---

## `scraper.py`

Purpose: fetch a URL and convert HTML into plain text chunks.

### `scrape_url(url)`

```python
headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}
response = requests.get(url, headers=headers, timeout=10)
response.raise_for_status()
```

Downloads the page using a browser-like user agent. `raise_for_status()` turns HTTP errors such as 404 or 500 into exceptions.

```python
soup = BeautifulSoup(response.content, 'html.parser')
```

Parses the HTML document.

```python
for element in soup(["script", "style", "nav", "footer", "header"]):
    element.decompose()
```

Removes page sections that usually contain scripts, styles, menus, headers, and footers.

```python
text = soup.get_text(separator=' ', strip=True)
title = soup.title.string if soup.title else "No Title"
```

Extracts clean visible text and page title.

Return value:

```python
{
    "url": url,
    "title": title,
    "text": text
}
```

### `chunk_text(text, chunk_size=500, overlap=50)`

Splits the text into overlapping character-based chunks.

Current algorithm:

```python
for i in range(0, len(text), chunk_size - overlap):
    chunk = text[i:i + chunk_size]
```

With `chunk_size=500` and `overlap=50`, chunks start every 450 characters. This preserves some repeated context between neighboring chunks.

Important detail: the function creates `words = text.split()` but does not use it. The chunking is currently character-based, not word-based.

Recommended improvement:

- switch to word-based or token-based chunking,
- avoid cutting words in half,
- optionally store chunk length and chunk start offset in metadata.

---

## `embedder.py`

Purpose: convert text into embedding vectors using the OpenAI API.

```python
client = OpenAI(api_key=OPENAI_API_KEY)
```

Creates the OpenAI client once at import time.

### `get_embedding(text)`

Used for one query string or a single text chunk.

```python
text = text.replace("\n", " ")
response = client.embeddings.create(
    input=[text],
    model=EMBEDDING_MODEL
)
return response.data[0].embedding
```

Returns one embedding vector.

### `batch_embed(texts, batch_size=100)`

Used while indexing a document. It sends chunks in batches to reduce API call overhead.

```python
for i in range(0, len(texts), batch_size):
    batch = texts[i:i+batch_size]
    response = client.embeddings.create(input=batch, model=EMBEDDING_MODEL)
    embeddings.extend([r.embedding for r in response.data])
```

Returns a list of vectors matching the input chunk list order.

Important implementation details:

- If a batch fails, the function returns `None`, and the caller stops indexing that URL.
- There is no retry/backoff logic yet.
- `batch_embed()` does not normalize newlines in each chunk, while `get_embedding()` does.
- It assumes `OPENAI_API_KEY` is present. A missing API key will fail at runtime.

Recommended improvement:

- validate `OPENAI_API_KEY` during CLI startup,
- add retry handling for transient API failures,
- filter empty chunks before sending,
- log failed batch ranges.

---

## `vector_db.py`

Purpose: wrapper around Qdrant operations.

### `VectorDB.__init__()`

```python
self.client = QdrantClient(url=QDRANT_URL)
self.collection = COLLECTION_NAME
```

Connects to Qdrant and stores the target collection name.

### `create_collection(vector_size=1536)`

```python
self.client.recreate_collection(
    collection_name=self.collection,
    vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE)
)
```

Creates the `documents` collection with cosine similarity.

Important note: this is destructive because it uses `recreate_collection()`.

### `upsert(points)`

```python
self.client.upsert(collection_name=self.collection, points=points)
```

Adds or updates vector points in Qdrant.

Each point inserted by `main.py add` has this structure:

```python
PointStruct(
    id="uuid-string",
    vector=[...1536 floats...],
    payload={
        "text": "chunk text",
        "url": "source URL",
        "title": "page title",
        "chunk_index": 0
    }
)
```

### `search(vector, limit=5)`

```python
response = self.client.query_points(
    collection_name=self.collection,
    query=vector,
    limit=limit
)
return response.points
```

Queries Qdrant with a query embedding and returns the closest matching points.

### `get_stats()`

```python
info = self.client.get_collection(self.collection)
return {
    "name": self.collection,
    "points": info.points_count,
    "vector_size": info.config.params.vectors.size
}
```

Reads collection metadata and returns basic statistics.

Recommended improvement:

- use non-destructive collection creation by default,
- support local embedded Qdrant storage for single-machine testing,
- add health checks before `upsert()` and `search()`,
- add payload filters by URL/title/domain.

---

## `main.py`

Purpose: CLI entrypoint using Typer and Rich.

```python
app = typer.Typer()
console = Console()
```

Creates the CLI app and styled terminal console.

### `init` command

```python
@app.command()
def init():
    db = VectorDB()
    db.create_collection(vector_size=1536)
```

Creates or recreates the Qdrant collection.

### `add` command

```python
@app.command()
def add(url: str):
```

Indexes one webpage.

Steps:

1. scrape URL,
2. chunk text,
3. embed chunks,
4. build Qdrant points,
5. upsert points.

Key data creation:

```python
PointStruct(
    id=str(uuid.uuid4()),
    vector=embedding,
    payload={
        'text': chunk,
        'url': doc['url'],
        'title': doc['title'],
        'chunk_index': i
    }
)
```

### `search` command

```python
@app.command()
def search(query: str, k: int = TOP_K):
```

Searches indexed chunks by semantic similarity.

Output fields:

- result number,
- similarity score,
- page title,
- page URL,
- first 200 characters of matching chunk.

### `stats` command

```python
@app.command()
def stats():
    info = db.get_stats()
```

Displays collection name, number of points, and vector size.

---

## Installation

## Prerequisites

- Python 3.10+
- Docker, if running Qdrant locally
- OpenAI API key

## 1. Clone or enter the project

```bash
cd custom-search-engine
```

## 2. Create virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

## 3. Fix `requirements.txt` encoding if needed

The uploaded `requirements.txt` is UTF-16 little-endian. On Linux, convert it to UTF-8 before installing:

```bash
python3 - <<'PY'
from pathlib import Path
p = Path("requirements.txt")
text = p.read_text(encoding="utf-16")
p.write_text(text, encoding="utf-8")
print("Converted requirements.txt to UTF-8")
PY
```

## 4. Install dependencies

```bash
pip install -r requirements.txt
```

Linux note: `pywin32==312` is Windows-only. If installation fails on Linux, remove it from `requirements.txt` or guard it with a platform marker:

```text
pywin32==312; sys_platform == "win32"
```

## 5. Start Qdrant locally

```bash
docker run -p 6333:6333 -p 6334:6334 \
  -v "$(pwd)/qdrant_storage:/qdrant/storage:z" \
  qdrant/qdrant
```

## 6. Create `.env`

```bash
cat > .env <<'EOF_ENV'
OPENAI_API_KEY=your_openai_api_key_here
QDRANT_URL=http://localhost:6333
EOF_ENV
```

---

## Usage

## Initialize Qdrant collection

```bash
python main.py init
```

Expected output:

```text
🚀 Initializing search engine...
✅ Collection 'documents' created!
```

## Add a webpage

```bash
python main.py add "https://example.com"
```

Expected output:

```text
📥 Adding: https://example.com
✅ Added <N> chunks
```

## Search indexed content

```bash
python main.py search "what is this page about?" --k 5
```

Expected output shape:

```text
🔍 Searching: 'what is this page about?'
Result 1 (Score: 0.8123)
Title: Example Domain
URL: https://example.com
Text: Example Domain This domain is for use in illustrative examples...
--------------------
```

## Show database statistics

```bash
python main.py stats
```

Expected output:

```text
📊 Database Statistics
Collection: documents
Documents: <point_count>
Vector Size: 1536
```

---

## Configuration Reference

| Setting           | Location             | Default                  | Meaning                                   |
|-------------------|---------------------:|-------------------------:|-------------------------------------------|
| `OPENAI_API_KEY`  | `.env`               | none                     | Required for embedding generation         |
| `QDRANT_URL`      | `.env` / `config.py` | `http://localhost:6333`  | Qdrant server endpoint                    |
| `CHUNK_SIZE`      | `config.py`          | `500`                    | Character length of each text chunk       |
| `CHUNK_OVERLAP`   | `config.py`          | `50`                     | Character overlap between adjacent chunks |
| `TOP_K`           | `config.py`          | `5`                      | Default number of search results          |
| `EMBEDDING_MODEL` | `config.py`          | `text-embedding-3-small` | OpenAI embedding model                    |
| `VECTOR_SIZE`     | `config.py`          | `1536`                   | Qdrant vector dimension                   |
| `COLLECTION_NAME` | `config.py`          | `documents`              | Qdrant collection name                    |
| `LLM_MODEL`       | `config.py`          | `gpt-4o-mini`            | Defined but not currently used            |

---

## End-to-End Example

```bash
cd custom-search-engine
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip

python3 - <<'PY'
from pathlib import Path
p = Path("requirements.txt")
try:
    text = p.read_text(encoding="utf-16")
    p.write_text(text, encoding="utf-8")
    print("Converted requirements.txt to UTF-8")
except UnicodeError:
    print("requirements.txt already appears to be UTF-8")
PY

pip install -r requirements.txt

cat > .env <<'EOF_ENV'
OPENAI_API_KEY=your_openai_api_key_here
QDRANT_URL=http://localhost:6333
EOF_ENV

docker run -d --name qdrant-custom-search \
  -p 6333:6333 -p 6334:6334 \
  -v "$(pwd)/qdrant_storage:/qdrant/storage:z" \
  qdrant/qdrant

python main.py init
python main.py add "https://example.com"
python main.py search "example domain" --k 3
python main.py stats
```

---

## Current Limitations

1. **No answer generation yet**  
   The app returns matching chunks but does not synthesize an answer using an LLM.

2. **`init` is destructive**  
   `VectorDB.create_collection()` uses `recreate_collection()`, which can erase existing indexed data.

3. **Character-based chunking**  
   `chunk_text()` may split words or sentences in the middle.

4. **No deduplication**  
   Adding the same URL multiple times inserts duplicate chunks with new UUIDs.

5. **No crawler depth**  
   The app only indexes a single URL at a time. It does not follow internal links.

6. **No robots.txt or rate-limit handling**  
   Production scraping should respect robots.txt, site terms, crawl delay, and rate limits.

7. **No local embedding fallback**  
   The current implementation depends on OpenAI embeddings.

8. **Minimal error reporting**  
   Functions print error strings and return `None`/`False`, but do not provide structured error codes.

9. **No tests yet**  
   The repository currently has no unit or integration tests.

10. **Potential Linux dependency issue**  
   `pywin32==312` is included in requirements but is Windows-specific.

---

## Recommended Next Improvements

## 1. Add non-destructive collection creation

Instead of always recreating the collection, check if it exists first.

```python
def create_collection_if_missing(self, vector_size=1536):
    collections = self.client.get_collections().collections
    names = {c.name for c in collections}
    if self.collection in names:
        print(f"Collection '{self.collection}' already exists")
        return True
    self.client.create_collection(
        collection_name=self.collection,
        vectors_config=VectorParams(size=vector_size, distance=Distance.COSINE)
    )
    return True
```

## 2. Add URL deduplication

Store a stable ID derived from URL and chunk index:

```python
import hashlib
point_id = hashlib.sha256(f"{url}:{chunk_index}".encode()).hexdigest()
```

This makes repeated indexing update the same point instead of creating duplicates.

## 3. Add RAG answer generation

New flow:

```text
User question
  └── embed question
  └── retrieve top K chunks from Qdrant
  └── build context prompt
  └── call LLM_MODEL
  └── answer with source URLs
```

Potential command:

```bash
python main.py ask "What does this documentation say about installation?"
```

## 4. Add tests

Suggested test layout:

```text
tests/
├── test_chunk_text.py
├── test_scraper.py
├── test_vector_db.py
└── test_cli.py
```

Example chunking checks:

- chunk count is greater than zero for long input,
- overlap is applied,
- very short text is handled cleanly,
- empty text returns no chunks.

## 5. Add better project packaging

Recommended future layout:

```text
custom-search-engine/
├── custom_search_engine/
│   ├── __init__.py
│   ├── config.py
│   ├── scraper.py
│   ├── embedder.py
│   ├── vector_db.py
│   └── cli.py
├── tests/
├── README.md
├── requirements.txt
├── pyproject.toml
└── .env.example
```

---

## Troubleshooting

## `UnicodeDecodeError` or strange characters in `requirements.txt`

Convert from UTF-16 to UTF-8:

```bash
python3 - <<'PY'
from pathlib import Path
p = Path("requirements.txt")
text = p.read_text(encoding="utf-16")
p.write_text(text, encoding="utf-8")
PY
```

## `OpenAIError` or authentication failure

Check `.env`:

```bash
cat .env
```

It must contain:

```text
OPENAI_API_KEY=your_openai_api_key_here
```

Then verify it loads:

```bash
python - <<'PY'
from config import OPENAI_API_KEY
print("key loaded:", bool(OPENAI_API_KEY))
PY
```

## Qdrant connection failure

Check Qdrant container:

```bash
docker ps | grep qdrant
curl http://localhost:6333/healthz
```

Restart Qdrant:

```bash
docker start qdrant-custom-search
```

or run it again:

```bash
docker run -d --name qdrant-custom-search \
  -p 6333:6333 -p 6334:6334 \
  qdrant/qdrant
```

## Search returns no results

Check:

1. Did you run `python main.py init`?
2. Did `python main.py add <url>` finish with `Added N chunks`?
3. Does `python main.py stats` show points greater than zero?
4. Is `OPENAI_API_KEY` valid?
5. Is Qdrant running at the configured URL?

---

## Security and Operational Notes

- Do not commit `.env` or API keys.
- `.gitignore` already excludes `.env`, `data/`, and `qdrant_storage/`.
- Be careful when scraping external sites; respect terms of service and robots.txt.
- Do not index private or sensitive pages unless you control the data and storage.
- Qdrant is exposed on local ports `6333` and `6334`; restrict access in shared environments.

---

## Summary

This project is a clean starting point for a semantic search engine:

```text
URL → Scraper → Text Chunks → OpenAI Embeddings → Qdrant Vector DB → Semantic Search Results
```

The current implementation is suitable for a local proof of concept. The next major upgrade should be to add safer collection creation, better chunking, tests, deduplication, and an `ask` command that generates grounded answers from retrieved chunks.
