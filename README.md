# Custom Search Engine and Market Basket Analytics

A Python repository containing two independent command-line workflows:

1. **Semantic webpage search** — scrape a URL, split its text into chunks, generate OpenAI embeddings, store them in Qdrant, and retrieve semantically similar passages.
2. **Market basket analysis** — read ragged grocery transaction CSV data, one-hot encode each transaction, mine frequent itemsets with Apriori, generate association rules, and export reusable CSV/JSON reports.

The semantic-search workflow requires an OpenAI API key and Qdrant. The market-basket workflow is local and does not use OpenAI or Qdrant.

---

## Features

### Semantic search

- Downloads and cleans webpage HTML.
- Splits page text into overlapping chunks.
- Creates embeddings with `text-embedding-3-small`.
- Stores chunk vectors and metadata in Qdrant.
- Searches indexed chunks with cosine similarity.
- Prints title, source URL, score, and matched text.

### Market basket analysis

- Supports ragged CSV rows with different transaction lengths.
- Removes empty fields and duplicate items inside one transaction.
- Uses `TransactionEncoder` to build a boolean one-hot matrix.
- Uses Apriori to identify frequent itemsets.
- Produces top-selling single items.
- Produces multi-item itemsets and frequent pairs.
- Builds association rules ranked by confidence.
- Filters positive-association rules by lift.
- Exports analysis tables to CSV and summary metadata to JSON.
- Includes a small sample dataset and automated tests.

---

## Repository Layout

```text
custom-search-engine/
├── .env.example
├── .github/
│   └── workflows/
│       └── ci.yml
├── .gitignore
├── CHANGELOG.md
├── README.md
├── VALIDATION.md
├── config.py
├── docker-compose.yml
├── embedder.py
├── examples/
│   └── groceries_sample.csv
├── main.py
├── market_basket_analysis.py
├── requirements-dev.txt
├── requirements.txt
├── scraper.py
├── tests/
│   ├── conftest.py
│   └── test_market_basket_analysis.py
└── vector_db.py
```

### File responsibilities

| File | Responsibility |
|---|---|
| `main.py` | Typer CLI for semantic search: `init`, `add`, `search`, and `stats` |
| `config.py` | Loads environment variables and search configuration |
| `scraper.py` | Downloads webpages, removes unwanted HTML, extracts text, and chunks it |
| `embedder.py` | Calls the OpenAI embeddings API for one text or a batch |
| `vector_db.py` | Creates, writes to, queries, and inspects the Qdrant collection |
| `market_basket_analysis.py` | Standalone Apriori and association-rule analysis CLI |
| `examples/groceries_sample.csv` | Small local dataset for a functional smoke test |
| `tests/test_market_basket_analysis.py` | Input-cleaning and configuration-validation tests |
| `docker-compose.yml` | Local Qdrant service definition |
| `CHANGELOG.md` | Summary of repository additions and changes |
| `VALIDATION.md` | Exact compile, test, and smoke-test results |
| `.github/workflows/ci.yml` | GitHub Actions compile and test workflow |

---

# Combined Architecture

```text
                                  ┌─────────────────────────┐
                                  │      Repository User     │
                                  └────────────┬────────────┘
                                               │
                       ┌───────────────────────┴───────────────────────┐
                       │                                               │
                       ▼                                               ▼
        ┌──────────────────────────────┐              ┌──────────────────────────────┐
        │ Semantic Search CLI          │              │ Market Basket CLI            │
        │ python main.py <command>     │              │ python market_basket_...py   │
        └──────────────┬───────────────┘              └──────────────┬───────────────┘
                       │                                               │
             ┌─────────┴─────────┐                                     ▼
             │                   │                        ┌──────────────────────────┐
             ▼                   ▼                        │ Ragged transaction CSV   │
   ┌──────────────────┐  ┌──────────────────┐             │ one row = one basket     │
   │ Index URL path   │  │ Search query path│             └────────────┬─────────────┘
   └────────┬─────────┘  └────────┬─────────┘                          │
            │                     │                                    ▼
            ▼                     ▼                        ┌──────────────────────────┐
   ┌──────────────────┐  ┌──────────────────┐             │ load_transactions()      │
   │ scraper.py       │  │ embedder.py      │             │ clean / deduplicate      │
   │ HTML → clean text│  │ query → embedding│             └────────────┬─────────────┘
   └────────┬─────────┘  └────────┬─────────┘                          │
            │                     │                                    ▼
            ▼                     │                        ┌──────────────────────────┐
   ┌──────────────────┐           │                        │ TransactionEncoder       │
   │ chunk_text()     │           │                        │ boolean one-hot matrix   │
   │ overlapping text │           │                        └────────────┬─────────────┘
   └────────┬─────────┘           │                                     │
            │                     │                                     ▼
            ▼                     │                        ┌──────────────────────────┐
   ┌──────────────────┐           │                        │ Apriori                  │
   │ batch_embed()    │           │                        │ frequent itemsets        │
   │ chunks → vectors │           │                        └────────────┬─────────────┘
   └────────┬─────────┘           │                                     │
            │                     │                                     ▼
            └──────────┬──────────┘                        ┌──────────────────────────┐
                       ▼                                   │ association_rules()      │
            ┌──────────────────────┐                       │ confidence / lift / etc. │
            │ vector_db.py         │                       └────────────┬─────────────┘
            │ Qdrant client        │                                    │
            └──────────┬───────────┘                                    ▼
                       ▼                                   ┌──────────────────────────┐
            ┌──────────────────────┐                       │ CSV + JSON reports       │
            │ Qdrant collection    │                       │ terminal summary         │
            │ vectors + payloads   │                       └──────────────────────────┘
            └──────────────────────┘
```

The two branches share the Python environment but do not depend on each other at runtime.

---

# Prerequisites

- Python 3.10 or newer
- `pip` and `venv`
- Docker or another Qdrant installation for semantic search
- An OpenAI API key for semantic search
- A transaction CSV for market basket analysis

---

# Installation

## 1. Clone the repository

```bash
git clone <your-github-repository-url>
cd custom-search-engine
```

For a downloaded source archive:

```bash
tar -xzf custom-search-engine-github-ready.tar.gz
cd custom-search-engine
```

## 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
```

Windows PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
```

## 3. Install runtime dependencies

```bash
pip install -r requirements.txt
```

The repository now stores `requirements.txt` as UTF-8. `pywin32` is protected by a Windows platform marker and will not be installed on Linux or macOS.

## 4. Install development dependencies

```bash
pip install -r requirements-dev.txt
```

---

# Semantic Web Search

## Architecture

```text
URL
 │
 ▼
scrape_url()
 │  requests + BeautifulSoup
 ▼
Clean page text
 │
 ▼
chunk_text()
 │  500-character chunks, 50-character overlap
 ▼
Text chunks
 │
 ▼
batch_embed()
 │  OpenAI text-embedding-3-small
 ▼
1536-dimensional vectors
 │
 ▼
VectorDB.upsert()
 │
 ▼
Qdrant collection: documents
 │
 ├── vector
 └── payload
      ├── text
      ├── url
      ├── title
      └── chunk_index
```

Search path:

```text
User query
  │
  ▼
get_embedding(query)
  │
  ▼
Qdrant query_points()
  │
  ▼
Top-K similar chunks
  │
  ▼
Rich terminal output
```

## Configure environment variables

Copy the example file:

```bash
cp .env.example .env
```

Edit `.env`:

```dotenv
OPENAI_API_KEY=replace_with_your_openai_api_key
QDRANT_URL=http://localhost:6333
```

Never commit `.env`. It is ignored by Git.

## Start Qdrant

Using Docker Compose:

```bash
docker compose up -d qdrant
```

Check the service:

```bash
docker compose ps
curl http://localhost:6333/healthz
```

Stop it later with:

```bash
docker compose down
```

## Initialize the vector collection

```bash
python main.py init
```

> **Warning:** the current implementation calls Qdrant `recreate_collection()`. Running `init` again deletes and recreates the `documents` collection, removing previously indexed points.

## Add a webpage

```bash
python main.py add "https://example.com"
```

The command:

1. downloads the page,
2. strips scripts, styles, navigation, headers, and footers,
3. extracts visible text,
4. splits text into overlapping chunks,
5. creates embeddings in batches,
6. inserts vector points into Qdrant.

## Search indexed content

```bash
python main.py search "What is this page about?" --k 5
```

Each result prints:

- similarity score,
- page title,
- source URL,
- first 200 characters of the matched chunk.

## Show collection statistics

```bash
python main.py stats
```

---

# Semantic Search Source Walkthrough

## `config.py`

Loads `.env` and defines:

```python
OPENAI_API_KEY
QDRANT_URL
CHUNK_SIZE = 500
CHUNK_OVERLAP = 50
TOP_K = 5
EMBEDDING_MODEL = "text-embedding-3-small"
LLM_MODEL = "gpt-4o-mini"
COLLECTION_NAME = "documents"
VECTOR_SIZE = 1536
```

`LLM_MODEL` is currently reserved for a future Retrieval-Augmented Generation answer stage. The current application retrieves chunks but does not synthesize an answer.

## `scraper.py`

### `scrape_url(url)`

- Sends a browser-like user agent.
- Applies a ten-second request timeout.
- raises an exception for HTTP error responses.
- Parses HTML with BeautifulSoup.
- removes `script`, `style`, `nav`, `footer`, and `header` elements.
- Returns URL, title, and extracted visible text.

### `chunk_text(text, chunk_size, overlap)`

The current implementation is character-based:

```text
chunk size = 500 characters
overlap    = 50 characters
step       = 450 characters
```

Character chunking is simple but may split a word or sentence. Token-aware or sentence-aware chunking is a recommended future improvement.

## `embedder.py`

### `get_embedding(text)`

Creates one embedding for a search query.

### `batch_embed(texts, batch_size=100)`

Creates embeddings for indexed chunks in batches. The output order matches the input order, allowing the caller to pair each chunk with its vector.

## `vector_db.py`

### `create_collection(vector_size)`

Creates a cosine-similarity Qdrant collection. It currently recreates the collection and is therefore destructive.

### `upsert(points)`

Writes `PointStruct` objects containing UUID identifiers, vectors, and payload metadata.

### `search(vector, limit)`

Uses Qdrant `query_points()` to retrieve nearest vectors.

### `get_stats()`

Returns collection name, point count, and vector size.

## `main.py`

Typer commands:

```text
init    Create/recreate the Qdrant collection
add     Scrape and index one URL
search  Run vector similarity search
stats   Print collection metadata
```

---

# Market Basket Analysis

The uploaded notebook-style analysis was converted into the standalone file:

```text
market_basket_analysis.py
```

The new implementation keeps the original analytical goals while adding:

- functions that can be imported by other Python modules,
- argument validation,
- file and encoding validation,
- empty-row and empty-field cleanup,
- duplicate removal inside each transaction,
- deterministic sorting,
- terminal tables,
- CSV/JSON exports,
- non-zero error exit codes,
- unit tests.

The full 9,835-transaction groceries dataset referenced by the original notes is not included in this repository. Supply your own `groceries.csv`, or run the bundled small example.

## Market basket architecture

```text
                         ┌────────────────────────────┐
                         │      Transaction CSV       │
                         │ row = one shopping basket  │
                         └──────────────┬─────────────┘
                                        │
                                        ▼
                         ┌────────────────────────────┐
                         │ load_transactions()        │
                         │ - parse ragged rows        │
                         │ - trim fields              │
                         │ - remove blanks            │
                         │ - deduplicate per basket   │
                         └──────────────┬─────────────┘
                                        │
                                        ▼
                         ┌────────────────────────────┐
                         │ TransactionEncoder         │
                         │ list of baskets → boolean  │
                         │ transaction/item matrix    │
                         └──────────────┬─────────────┘
                                        │
                                        ▼
                         ┌────────────────────────────┐
                         │ Apriori                    │
                         │ minimum support threshold  │
                         └──────────────┬─────────────┘
                                        │
                                        ▼
                         ┌────────────────────────────┐
                         │ Frequent itemsets          │
                         │ support + itemset + length │
                         └──────────────┬─────────────┘
                                        │
             ┌──────────────────────────┼──────────────────────────┐
             │                          │                          │
             ▼                          ▼                          ▼
  ┌──────────────────────┐  ┌──────────────────────┐  ┌────────────────────────┐
  │ Top single items     │  │ Frequent pairs and  │  │ association_rules()    │
  │ ranked by support    │  │ multi-item sets     │  │ confidence/lift/etc.   │
  └──────────┬───────────┘  └──────────┬───────────┘  └────────────┬───────────┘
             │                          │                           │
             └──────────────────────────┴──────────────┬────────────┘
                                                       ▼
                                        ┌────────────────────────────┐
                                        │ Rich terminal report       │
                                        │ CSV tables + summary.json  │
                                        └────────────────────────────┘
```

## Transaction CSV format

Each row is one transaction and each column value is an item:

```csv
whole milk,other vegetables,yogurt
rolls/buns,soda
whole milk,butter,domestic eggs
```

Rows may have different lengths. Blank fields are ignored:

```csv
whole milk,yogurt,,
soda
other vegetables,root vegetables,whole milk
```

A quantity-style dataset is not accepted directly. For example, this structure:

```csv
transaction_id,item,quantity
1001,whole milk,2
1001,yogurt,1
```

must first be grouped so that each transaction becomes one row.

## Run the sample analysis

```bash
python market_basket_analysis.py examples/groceries_sample.csv \
  --min-support 0.20 \
  --multi-item-support 0.20 \
  --output-dir outputs/sample_market_basket
```

The sample is intentionally small, so its support threshold is raised to 20 percent.

## Run the original groceries-style analysis

```bash
python market_basket_analysis.py groceries.csv \
  --min-support 0.02 \
  --multi-item-support 0.05 \
  --min-lift 1.0 \
  --top-items 5 \
  --top-rules 10 \
  --output-dir outputs/groceries
```

This reproduces the main questions in the supplied analysis:

1. number of transactions and unique items,
2. top-selling items with minimum support of 2 percent,
3. multi-item frequent itemsets with support of at least 5 percent,
4. frequent pairs with support of at least 2 percent,
5. top ten rules sorted by confidence,
6. rules with minimum support of 2 percent and lift greater than 1.

## Command reference

```text
usage: market_basket_analysis.py [-h]
                                 [--min-support FLOAT]
                                 [--multi-item-support FLOAT]
                                 [--min-lift FLOAT]
                                 [--top-items INTEGER]
                                 [--top-rules INTEGER]
                                 [--output-dir PATH]
                                 [--encoding ENCODING]
                                 [--delimiter CHARACTER]
                                 [--export-matrix]
                                 csv_path
```

### Options

| Option | Default | Purpose |
|---|---:|---|
| `csv_path` | required | Ragged transaction CSV |
| `--min-support` | `0.02` | Apriori and association-rule support threshold |
| `--multi-item-support` | `0.05` | Threshold for the multi-item report |
| `--min-lift` | `1.0` | Keep rules with lift strictly greater than this value |
| `--top-items` | `5` | Number of single-item rows printed |
| `--top-rules` | `10` | Number of confidence-ranked rules printed |
| `--output-dir` | `outputs/market_basket` | Result directory |
| `--encoding` | `utf-8-sig` | Input file encoding |
| `--delimiter` | `,` | One-character field delimiter |
| `--export-matrix` | disabled | Export the potentially large one-hot matrix |

Semicolon-separated input example:

```bash
python market_basket_analysis.py transactions.csv --delimiter ';'
```

Latin-1 encoded input example:

```bash
python market_basket_analysis.py transactions.csv --encoding latin-1
```

## Generated outputs

A normal run writes:

```text
outputs/market_basket/
├── association_rules.csv
├── frequent_itemsets.csv
├── frequent_multi_itemsets.csv
├── frequent_pairs.csv
├── positive_lift_rules.csv
├── summary.json
├── top_rules_by_confidence.csv
└── top_selling_items.csv
```

With `--export-matrix`, it also writes:

```text
transaction_matrix.csv
```

The matrix can be large: rows equal transactions and columns equal unique items. It is therefore disabled by default.

## Metric definitions

Let:

- `A` be the antecedent itemset,
- `B` be the consequent itemset,
- `N` be total transactions.

### Support

How frequently an itemset occurs:

```text
support(A) = transactions containing A / N
```

For a rule:

```text
support(A → B) = support(A ∪ B)
```

A support of `0.02` means the combined itemset appears in 2 percent of transactions.

### Confidence

How often the consequent appears when the antecedent appears:

```text
confidence(A → B) = support(A ∪ B) / support(A)
```

A confidence of `0.51` means that 51 percent of transactions containing `A` also contain `B`.

### Lift

How much more frequently `A` and `B` occur together than expected under independence:

```text
lift(A → B) = confidence(A → B) / support(B)
```

Interpretation:

```text
lift > 1    positive association
lift = 1    approximately independent
lift < 1    negative association
```

Lift does not prove causation. It describes co-occurrence in the analyzed transactions.

### Leverage

Difference between observed co-occurrence and expected co-occurrence under independence:

```text
leverage(A → B) = support(A ∪ B) - support(A) × support(B)
```

### Conviction

Compares the observed frequency of an incorrect rule to the expected frequency if antecedent and consequent were independent:

```text
conviction(A → B) = (1 - support(B)) / (1 - confidence(A → B))
```

---

# Market Basket Source Walkthrough

## `AnalysisConfig`

Stores support, lift, and report-limit settings. `validate()` prevents invalid thresholds such as negative support or zero top-result counts.

## `load_transactions()`

```text
CSV file
  └── csv.reader()
        ├── strip surrounding whitespace
        ├── discard empty values
        ├── discard empty rows
        └── remove duplicate item names in one basket
```

The function raises a clear exception for:

- missing files,
- invalid delimiters,
- empty datasets,
- encoding failures.

## `encode_transactions()`

`TransactionEncoder` learns all unique item names and returns a boolean matrix:

```text
             bread   butter   milk   yogurt
transaction 1 True    False    True   False
transaction 2 False   True     True   True
```

Boolean values are retained rather than converted to integers because the mining algorithm accepts boolean one-hot data directly.

## `mine_frequent_itemsets()`

Calls Apriori with `use_colnames=True`, then adds:

```text
length = number of items in the itemset
```

Results are sorted by support descending and length ascending.

## `generate_association_rules()`

Uses frequent itemsets to calculate:

- antecedent support,
- consequent support,
- support,
- confidence,
- lift,
- leverage,
- conviction,
- additional metrics supplied by the installed `mlxtend` version.

Rules are sorted by confidence, then lift, then support.

## `analyze_transactions()`

Coordinates the complete pipeline and returns an `AnalysisResults` dataclass containing all in-memory tables and summary values.

This makes the module usable from another Python program:

```python
from pathlib import Path

from market_basket_analysis import (
    AnalysisConfig,
    analyze_transactions,
    load_transactions,
)

transactions = load_transactions(Path("groceries.csv"))
results = analyze_transactions(
    transactions,
    AnalysisConfig(min_support=0.02, multi_item_support=0.05),
)

print(results.summary)
print(results.top_rules_by_confidence.head(10))
```

## `export_results()`

Converts set-valued columns such as `itemsets`, `antecedents`, and `consequents` into deterministic pipe-separated text before writing CSV files.

Example:

```text
whole milk | yogurt
```

## `print_report()`

Prints Rich tables for top items, multi-item sets, pairs, and rules.

## `main()`

Parses arguments, runs analysis, writes outputs, and returns:

```text
0  success
1  unexpected runtime error
2  input, dependency, encoding, or validation error
```

---

# Validation

## Compile all Python files

```bash
python -m compileall -q .
```

## Run unit tests

```bash
pytest -q
```

## Run market basket smoke test

```bash
python market_basket_analysis.py examples/groceries_sample.csv \
  --min-support 0.20 \
  --multi-item-support 0.20 \
  --output-dir outputs/smoke
```

Verify outputs:

```bash
find outputs/smoke -maxdepth 1 -type f -printf '%f\n' | sort
cat outputs/smoke/summary.json
```

## GitHub Actions

The workflow in `.github/workflows/ci.yml` runs on pushes and pull requests. It:

1. checks out the repository,
2. installs Python 3.11,
3. installs runtime and test dependencies,
4. compiles Python source,
5. runs `pytest`.

---

# Security and Operational Notes

## Secrets

- Keep `OPENAI_API_KEY` only in `.env`, a secret manager, or the runtime environment.
- Never commit `.env`.
- Rotate any credential that was accidentally committed.

## Web scraping

Before indexing a website:

- confirm that automated access is permitted,
- respect robots directives and site terms,
- avoid high request rates,
- do not index sensitive or copyrighted material without authorization.

## Qdrant exposure

The sample Compose file publishes Qdrant ports on the host. For shared or production systems:

- bind to a trusted network,
- enable authentication and TLS,
- restrict firewall access,
- back up persistent storage.

## Dataset privacy

Transaction data may reveal customer behavior. Remove personal identifiers before analysis and apply the organization's retention and access-control requirements.

---

# Current Limitations

## Semantic search

- Requires OpenAI embeddings.
- Indexes one URL per command.
- Does not crawl links.
- Uses character-based chunks.
- Does not deduplicate repeated URL indexing.
- `init` is destructive.
- Does not yet generate an LLM answer from retrieved passages.
- Uses print-and-return error handling rather than structured application errors.

## Market basket analysis

- Assumes binary presence/absence, not purchased quantity.
- Apriori can become expensive at very low support thresholds or with many unique items.
- Does not infer transaction identifiers from normalized row-per-item tables.
- Does not produce charts.
- Association does not imply causation.
- The complete public groceries dataset is not bundled.

---

# Recommended Enhancements

## Semantic search

1. Replace destructive initialization with create-if-missing behavior.
2. Generate stable point IDs from URL and chunk index to prevent duplicates.
3. Add retries and exponential backoff for API calls.
4. Add sentence-aware or token-aware chunking.
5. Add source-domain and URL payload filters.
6. Add a local embedding backend.
7. Add an `ask` command that performs retrieval and grounded answer generation.
8. Add unit tests with mocked OpenAI and Qdrant clients.

## Market basket analysis

1. Add FP-Growth as an alternative for larger datasets.
2. Add a converter for transaction-ID/item/quantity tables.
3. Add item-frequency and rule-distribution charts.
4. Add maximum itemset length and maximum rule count options.
5. Add sparse transaction matrices for very wide datasets.
6. Add rule filtering by confidence, leverage, conviction, and antecedent size.
7. Add HTML or Markdown report generation.

---

# Publish to GitHub

After extracting the prepared source archive:

```bash
cd custom-search-engine
git init
git add .
git commit -m "feat: add semantic search and market basket analytics"
```

Create an empty repository in your GitHub account, then connect and push it:

```bash
git branch -M main
git remote add origin git@github.com:<account>/<repository>.git
git push -u origin main
```

HTTPS alternative:

```bash
git remote add origin https://github.com/<account>/<repository>.git
git push -u origin main
```

---

# Attribution

`market_basket_analysis.py` was adapted from the user-supplied notebook-style text titled **“Market Basket Analysis - Groceries Dataset”**, attributed in that material to **Khushee Kapoor**, last updated **20 December 2021**. The supplied prose and captured notebook outputs were refactored into an executable, reusable, and testable Python module.

No dataset is redistributed by this repository.
