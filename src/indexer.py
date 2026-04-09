"""
Create the index with a mapping and bulk-load documents into it.
"""

from __future__ import annotations

from elasticsearch import Elasticsearch
from elasticsearch.helpers import bulk

INDEX_MAPPING = {
    "mappings": {
        "properties": {
            "title": {"type": "text", "analyzer": "english"},
            "body": {"type": "text", "analyzer": "english"},
            "tags": {"type": "keyword"},
            "author": {"type": "keyword"},
            "published_at": {"type": "date"},
            "rating": {"type": "float"},
        }
    },
    "settings": {
        "number_of_shards": 1,
        "number_of_replicas": 0,
    },
}


def create_index(es: Elasticsearch, index: str, recreate: bool = False) -> None:
    if es.indices.exists(index=index):
        if not recreate:
            print(f"Index '{index}' already exists. Pass recreate=True to rebuild it.")
            return
        es.indices.delete(index=index)
        print(f"Deleted existing index '{index}'.")

    es.indices.create(index=index, body=INDEX_MAPPING)
    print(f"Created index '{index}'.")


def index_documents(es: Elasticsearch, index: str, docs: list[dict]) -> tuple[int, list]:
    actions = ({"_index": index, "_source": doc} for doc in docs)
    success, errors = bulk(es, actions, raise_on_error=False)
    return success, errors
