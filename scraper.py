import requests
from bs4 import BeautifulSoup

def scrape_url(url):
    """Downloads a webpage and extracts the clean text"""
    try:
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Remove unwanted elements like scripts and styles
        for element in soup(["script", "style", "nav", "footer", "header"]):
            element.decompose()
            
        text = soup.get_text(separator=' ', strip=True)
        title = soup.title.string if soup.title else "No Title"
        
        return {
            'url': url,
            'title': title,
            'text': text
        }
    except Exception as e:
        print(f"❌ Error scraping {url}: {e}")
        return None

def chunk_text(text, chunk_size=500, overlap=50):
    """Breaks long text into smaller pieces so the AI can read it easily"""
    chunks = []
    words = text.split()
    
    # Simple chunking by character count
    for i in range(0, len(text), chunk_size - overlap):
        chunk = text[i:i + chunk_size]
        if len(chunk.strip()) > 10: # Only keep chunks with actual content
            chunks.append(chunk)
            
    return chunks
