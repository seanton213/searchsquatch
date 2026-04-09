"""
Unit tests for src/searcher.py — verifies query shapes sent to ES.
"""

import pytest
from src.searcher import (
    full_text_search,
    fuzzy_search,
    filtered_search,
    aggregate_by_tag,
)


class TestFullTextSearch:
    def test_uses_multi_match(self, mock_es):
        full_text_search(mock_es, "my-index", "python")

        body = mock_es.search.call_args[1]["body"]
        assert "multi_match" in body["query"]

    def test_searches_title_body_and_tags(self, mock_es):
        full_text_search(mock_es, "my-index", "python")

        fields = mock_es.search.call_args[1]["body"]["query"]["multi_match"]["fields"]
        field_names = [f.split("^")[0] for f in fields]
        assert "title" in field_names
        assert "body" in field_names
        assert "tags" in field_names

    def test_title_has_higher_boost_than_body(self, mock_es):
        full_text_search(mock_es, "my-index", "python")

        fields = mock_es.search.call_args[1]["body"]["query"]["multi_match"]["fields"]
        field_map = {}
        for f in fields:
            if "^" in f:
                name, boost = f.split("^")
                field_map[name] = float(boost)
            else:
                field_map[f] = 1.0

        assert field_map.get("title", 1.0) > field_map.get("body", 1.0)

    def test_default_size_is_10(self, mock_es):
        full_text_search(mock_es, "my-index", "python")

        body = mock_es.search.call_args[1]["body"]
        assert body["size"] == 10

    def test_custom_size(self, mock_es):
        full_text_search(mock_es, "my-index", "python", size=25)

        body = mock_es.search.call_args[1]["body"]
        assert body["size"] == 25

    def test_passes_query_string(self, mock_es):
        full_text_search(mock_es, "my-index", "rust concurrency")

        query = mock_es.search.call_args[1]["body"]["query"]["multi_match"]["query"]
        assert query == "rust concurrency"


class TestFuzzySearch:
    def test_uses_fuzziness_auto_by_default(self, mock_es):
        fuzzy_search(mock_es, "my-index", "pyhton")

        mm = mock_es.search.call_args[1]["body"]["query"]["multi_match"]
        assert mm["fuzziness"] == "AUTO"

    def test_custom_fuzziness(self, mock_es):
        fuzzy_search(mock_es, "my-index", "pyhton", fuzziness="1")

        mm = mock_es.search.call_args[1]["body"]["query"]["multi_match"]
        assert mm["fuzziness"] == "1"

    def test_passes_query(self, mock_es):
        fuzzy_search(mock_es, "my-index", "databse")

        mm = mock_es.search.call_args[1]["body"]["query"]["multi_match"]
        assert mm["query"] == "databse"


class TestFilteredSearch:
    def test_no_filters_produces_bool_must_only(self, mock_es):
        filtered_search(mock_es, "my-index", "python")

        bool_q = mock_es.search.call_args[1]["body"]["query"]["bool"]
        assert bool_q["filter"] == []

    def test_tag_filter_added(self, mock_es):
        filtered_search(mock_es, "my-index", "python", tags=["backend"])

        filters = mock_es.search.call_args[1]["body"]["query"]["bool"]["filter"]
        terms_filters = [f for f in filters if "terms" in f]
        assert any(f["terms"]["tags"] == ["backend"] for f in terms_filters)

    def test_min_rating_filter_added(self, mock_es):
        filtered_search(mock_es, "my-index", "python", min_rating=4.0)

        filters = mock_es.search.call_args[1]["body"]["query"]["bool"]["filter"]
        range_filters = [f for f in filters if "range" in f]
        assert any(f["range"]["rating"]["gte"] == 4.0 for f in range_filters)

    def test_both_filters_combined(self, mock_es):
        filtered_search(mock_es, "my-index", "go", tags=["backend"], min_rating=3.5)

        filters = mock_es.search.call_args[1]["body"]["query"]["bool"]["filter"]
        assert len(filters) == 2


class TestAggregateByTag:
    def test_size_is_zero(self, mock_es):
        aggregate_by_tag(mock_es, "my-index")

        body = mock_es.search.call_args[1]["body"]
        assert body["size"] == 0

    def test_has_tags_terms_agg(self, mock_es):
        aggregate_by_tag(mock_es, "my-index")

        aggs = mock_es.search.call_args[1]["body"]["aggs"]
        assert "tags" in aggs
        assert "terms" in aggs["tags"]

    def test_has_avg_rating_agg(self, mock_es):
        aggregate_by_tag(mock_es, "my-index")

        aggs = mock_es.search.call_args[1]["body"]["aggs"]
        assert "avg_rating" in aggs
        assert aggs["avg_rating"]["avg"]["field"] == "rating"
