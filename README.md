# searchsquatch

> Big, hairy, hard to pin down — but undeniably real when you find what you're looking for.

An exemplar Elasticsearch project showing index creation, bulk ingestion, full-text search, fuzzy search, filtered queries, and aggregations. Runs entirely locally for free via Docker.

## Stack

| Layer | Tool |
|-------|------|
| Search engine | Elasticsearch 8.13 (single-node, security off) |
| Dashboard | Kibana 8.13 |
| Client | `elasticsearch-py` 8.13 |
| Fake data | `faker` |
| Pretty output | `rich` |

---

## Quickstart

### 1. Start Elasticsearch + Kibana

```bash
docker compose up -d
```

Wait ~20 seconds for Elasticsearch to become healthy (`docker compose ps` to confirm).

### 2. Set up Python environment

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
```

### 3. Seed the index

```bash
python data/seed.py
```

This creates the `searchsquatch` index with a custom mapping and loads 200 fake documents.

---

## Examples

**Full-text search**
```bash
python examples/basic_search.py "python performance"
```

**Fuzzy search** (typo-tolerant)
```bash
python examples/fuzzy_search.py "pyhton databse"
```

**Aggregations** (top tags, average rating)
```bash
python examples/aggregations.py
```

---

## Kibana

Visit [http://localhost:5601](http://localhost:5601) → Dev Tools for a live query console.

---

## Project structure

```
searchsquatch/
├── docker-compose.yml       # Elasticsearch + Kibana
├── .env.example             # Config template
├── requirements.txt
├── src/
│   ├── client.py            # ES client factory
│   ├── indexer.py           # Index creation + bulk load
│   └── searcher.py          # Search query patterns
├── data/
│   └── seed.py              # Faker-based data generator
└── examples/
    ├── basic_search.py      # Full-text search
    ├── fuzzy_search.py      # Fuzzy / typo-tolerant search
    └── aggregations.py      # Aggs: tags + avg rating
```
