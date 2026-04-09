# searchsquatch

Full-text search service backed by Elasticsearch. Supports multi-field text search, fuzzy/typo-tolerant queries, tag and rating filters, and aggregations over the document corpus.

---

## Stack

| Layer | Tool | Why |
|-------|------|-----|
| Search engine | Elasticsearch 8.13 | Industry-standard distributed search — handles full-text analysis, fuzzy matching, and aggregations out of the box |
| Dashboard | Kibana 8.13 | Paired with ES for ad-hoc query exploration and index inspection without writing code |
| Client | `elasticsearch-py` 8.13 | Official Python client — matches the ES version exactly to avoid API drift |
| Fake data | `faker` | Generates realistic-looking seed documents so the search behavior is meaningful, not trivial |
| Pretty output | `rich` | Makes CLI example output readable at a glance |
| Tests | `pytest` + `pytest-mock` | pytest is the de facto Python test runner; pytest-mock provides clean MagicMock integration without boilerplate |

---

## Running locally

### Prerequisites

- Docker + Docker Compose
- Python 3.11+

### 1. Start Elasticsearch + Kibana

```bash
docker compose up -d
```

Confirm it's healthy (~20 seconds):

```bash
docker compose ps
# or
curl http://localhost:9200/_cluster/health
```

### 2. Set up the Python environment

```bash
python -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env
```

### 3. Seed the index

```bash
python data/seed.py
```

Creates the `searchsquatch` index with a field mapping and loads 200 documents.

### 4. Run example queries

```bash
# Full-text search across title, body, and tags
python examples/basic_search.py "python performance"

# Fuzzy search — tolerates typos
python examples/fuzzy_search.py "pyhton databse"

# Aggregations — top tags and corpus average rating
python examples/aggregations.py
```

**Kibana** is available at [http://localhost:5601](http://localhost:5601) → Dev Tools for a live query console.

---

## Tests

### Unit tests (no ES required)

Mock the Elasticsearch client — fast, runs anywhere:

```bash
pytest tests/unit -v
```

### Integration tests (ES required)

Require a running Elasticsearch instance. Creates and tears down a dedicated test index:

```bash
docker compose up -d   # if not already running
pytest tests/integration -v
```

### All tests

```bash
pytest -v
```

Integration tests are automatically skipped if Elasticsearch is not reachable.

---

## Project structure

```
searchsquatch/
├── docker-compose.yml           # Elasticsearch + Kibana
├── .env.example                 # Config template
├── pytest.ini
├── requirements.txt
├── src/
│   ├── client.py                # ES client factory
│   ├── indexer.py               # Index creation + bulk load
│   └── searcher.py              # Search query patterns
├── data/
│   └── seed.py                  # Faker-based data generator
├── examples/
│   ├── basic_search.py          # Full-text search
│   ├── fuzzy_search.py          # Fuzzy / typo-tolerant search
│   └── aggregations.py          # Aggs: tags + avg rating
└── tests/
    ├── conftest.py              # Shared fixtures
    ├── unit/
    │   ├── test_indexer.py      # Index creation and bulk load logic
    │   └── test_searcher.py     # Query shape assertions
    └── integration/
        └── test_search_flow.py  # End-to-end against live ES
```
