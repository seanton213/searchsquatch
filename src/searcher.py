"""
Common search patterns — full-text, fuzzy, filtered, and aggregations.
"""

from __future__ import annotations

from typing import Optional
from elasticsearch import Elasticsearch


def full_text_search(es: Elasticsearch, index: str, query: str, size: int = 10) -> dict:
    return es.search(
        index=index,
        body={
            "query": {
                "multi_match": {
                    "query": query,
                    "fields": ["title^3", "body", "tags^2"],
                }
            },
            "size": size,
        },
    )


def fuzzy_search(es: Elasticsearch, index: str, query: str, fuzziness: str = "AUTO") -> dict:
    return es.search(
        index=index,
        body={
            "query": {
                "multi_match": {
                    "query": query,
                    "fields": ["title^3", "body"],
                    "fuzziness": fuzziness,
                }
            }
        },
    )


def filtered_search(
    es: Elasticsearch,
    index: str,
    query: str,
    tags: Optional[list[str]] = None,
    min_rating: Optional[float] = None,
) -> dict:
    filters = []
    if tags:
        filters.append({"terms": {"tags": tags}})
    if min_rating is not None:
        filters.append({"range": {"rating": {"gte": min_rating}}})

    body: dict = {
        "query": {
            "bool": {
                "must": {"multi_match": {"query": query, "fields": ["title^3", "body"]}},
                "filter": filters,
            }
        }
    }
    return es.search(index=index, body=body)


def aggregate_by_tag(es: Elasticsearch, index: str) -> dict:
    return es.search(
        index=index,
        body={
            "size": 0,
            "aggs": {
                "tags": {"terms": {"field": "tags", "size": 20}},
                "avg_rating": {"avg": {"field": "rating"}},
            },
        },
    )
