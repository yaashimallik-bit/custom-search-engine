import typer
from rich.console import Console
from qdrant_client.models import PointStruct
import uuid

from vector_db import VectorDB
from embedder import get_embedding, batch_embed
from scraper import scrape_url, chunk_text
from config import CHUNK_SIZE, CHUNK_OVERLAP, TOP_K, VECTOR_SIZE

app = typer.Typer()
console = Console()

@app.command()
def init():
    console.print("[bold blue]🚀 Initializing search engine...[/bold blue]")
    db = VectorDB()
    db.create_collection(vector_size=VECTOR_SIZE)

@app.command()
def add(url: str):
    console.print(f"[bold blue]📥 Adding: {url}[/bold blue]")
    doc = scrape_url(url)
    if not doc:
        return
    chunks = chunk_text(doc['text'], chunk_size=CHUNK_SIZE, overlap=CHUNK_OVERLAP)
    embeddings = batch_embed(chunks)
    if not embeddings:
        return
    points = []
    for i, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
        points.append(PointStruct(id=str(uuid.uuid4()), vector=embedding, payload={'text': chunk, 'url': doc['url'], 'title': doc['title'], 'chunk_index': i}))
    db = VectorDB()
    db.upsert(points)
    console.print(f"[bold green]✅ Added {len(chunks)} chunks[/bold green]")

@app.command()
def search(query: str, k: int = TOP_K):
    console.print(f"[bold blue]🔍 Searching: '{query}'[/bold blue]")
    query_embedding = get_embedding(query)
    if not query_embedding:
        return
    db = VectorDB()
    results = db.search(query_embedding, limit=k)
    if not results:
        console.print("[yellow]No results found[/yellow]")
        return
    
    for i, result in enumerate(results, 1):
        # This checks if the result is a dictionary or an object
        if isinstance(result, dict):
            score = result.get('score', 0)
            payload = result.get('payload', {})
        else:
            score = getattr(result, 'score', 0)
            payload = getattr(result, 'payload', {})
        
        console.print(f"[cyan]Result {i}[/cyan] (Score: {score:.4f})")
        console.print(f"Title: {payload.get('title', 'N/A')}")
        console.print(f"URL: {payload.get('url', 'N/A')}")
        console.print(f"Text: {payload.get('text', 'N/A')[:200]}...")
        console.print("-" * 20)


@app.command()
def stats():
    console.print("[bold blue]📊 Database Statistics[/bold blue]")
    db = VectorDB()
    info = db.get_stats()
    if info:
        console.print(f"Collection: {info['name']}")
        console.print(f"Documents: {info['points']}")
        console.print(f"Vector Size: {info['vector_size']}")

if __name__ == "__main__":
    app()
