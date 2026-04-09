"""
Integration tests — require a live Elasticsearch instance.

Run with:
    docker compose up -d
    pytest tests/integration -v

Skipped automatically if ES is unreachable.
"""

import time
import pytest
from elasticsearch import Elasticsearch, ConnectionError as ESConnectionError

from src.indexer import create_index, index_documents
from src.searcher import (
    full_text_search,
    fuzzy_search,
    filtered_search,
    aggregate_by_tag,
)

ES_HOST = "http://localhost:9200"
TEST_INDEX = "searchsquatch-test"


def es_is_available() -> bool:
    try:
        client = Elasticsearch(ES_HOST)
        return client.ping()
    except Exception:
        return False


pytestmark = pytest.mark.skipif(
    not es_is_available(),
    reason="Elasticsearch not reachable at localhost:9200 — run 'docker compose up -d' first",
)


@pytest.fixture(scope="module")
def es():
    return Elasticsearch(ES_HOST)


@pytest.fixture(scope="module", autouse=True)
def seeded_index(es, sample_docs):
    create_index(es, TEST_INDEX, recreate=True)
    index_documents(es, TEST_INDEX, sample_docs)
    # give ES a moment to make the docs searchable
    es.indices.refresh(index=TEST_INDEX)
    yield
    es.indices.delete(index=TEST_INDEX, ignore_unavailable=True)


class TestFullTextSearchIntegration:
    def test_finds_python_doc(self, es):
        response = full_text_search(es, TEST_INDEX, "Python")
        titles = [h["_source"]["title"] for h in response["hits"]["hits"]]
        assert any("Python" in t for t in titles)

    def test_returns_scores(self, es):
        response = full_text_search(es, TEST_INDEX, "backend")
        for hit in response["hits"]["hits"]:
            assert hit["_score"] > 0

    def test_respects_size_limit(self, es):
        response = full_text_search(es, TEST_INDEX, "the", size=1)
        assert len(response["hits"]["hits"]) <= 1


class TestFuzzySearchIntegration:
    def test_finds_doc_despite_typo(self, es):
        # "Elasticsarch" instead of "Elasticsearch"
        response = fuzzy_search(es, TEST_INDEX, "Elasticsarch")
        total = response["hits"]["total"]["value"]
        assert total > 0


class TestFilteredSearchIntegration:
    def test_tag_filter_limits_results(self, es):
        response = filtered_search(es, TEST_INDEX, "the", tags=["frontend"])
        for hit in response["hits"]["hits"]:
            assert "frontend" in hit["_source"]["tags"]

    def test_min_rating_filter(self, es):
        response = filtered_search(es, TEST_INDEX, "the", min_rating=4.5)
        for hit in response["hits"]["hits"]:
            assert hit["_source"]["rating"] >= 4.5


class TestAggregationsIntegration:
    def test_returns_tag_buckets(self, es):
        response = aggregate_by_tag(es, TEST_INDEX)
        buckets = response["aggregations"]["tags"]["buckets"]
        assert len(buckets) > 0

    def test_avg_rating_is_numeric(self, es):
        response = aggregate_by_tag(es, TEST_INDEX)
        avg = response["aggregations"]["avg_rating"]["value"]
        assert isinstance(avg, float)
        assert 1.0 <= avg <= 5.0
