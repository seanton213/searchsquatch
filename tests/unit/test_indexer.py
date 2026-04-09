"""
Unit tests for src/indexer.py — all ES calls are mocked.
"""

from unittest.mock import MagicMock, patch, call
import pytest

from src.indexer import create_index, index_documents, INDEX_MAPPING


class TestCreateIndex:
    def test_creates_index_when_not_exists(self, mock_es):
        mock_es.indices.exists.return_value = False

        create_index(mock_es, "test-index")

        mock_es.indices.create.assert_called_once_with(
            index="test-index", body=INDEX_MAPPING
        )

    def test_skips_creation_when_index_exists_and_no_recreate(self, mock_es, capsys):
        mock_es.indices.exists.return_value = True

        create_index(mock_es, "test-index", recreate=False)

        mock_es.indices.delete.assert_not_called()
        mock_es.indices.create.assert_not_called()
        assert "already exists" in capsys.readouterr().out

    def test_recreates_index_when_flag_set(self, mock_es):
        mock_es.indices.exists.return_value = True

        create_index(mock_es, "test-index", recreate=True)

        mock_es.indices.delete.assert_called_once_with(index="test-index")
        mock_es.indices.create.assert_called_once_with(
            index="test-index", body=INDEX_MAPPING
        )

    def test_index_mapping_has_required_fields(self):
        props = INDEX_MAPPING["mappings"]["properties"]
        assert "title" in props
        assert "body" in props
        assert "tags" in props
        assert "rating" in props
        assert "published_at" in props

    def test_index_mapping_field_types(self):
        props = INDEX_MAPPING["mappings"]["properties"]
        assert props["title"]["type"] == "text"
        assert props["tags"]["type"] == "keyword"
        assert props["rating"]["type"] == "float"
        assert props["published_at"]["type"] == "date"


class TestIndexDocuments:
    def test_returns_success_count(self, mock_es, sample_docs):
        with patch("src.indexer.bulk", return_value=(3, [])) as mock_bulk:
            success, errors = index_documents(mock_es, "test-index", sample_docs)

        assert success == 3
        assert errors == []

    def test_passes_correct_index_to_bulk(self, mock_es, sample_docs):
        with patch("src.indexer.bulk", return_value=(3, [])) as mock_bulk:
            index_documents(mock_es, "my-index", sample_docs)

        args, kwargs = mock_bulk.call_args
        # first arg is the es client, second is the actions generator
        assert args[0] is mock_es
        actions = list(args[1])
        assert all(a["_index"] == "my-index" for a in actions)

    def test_each_action_wraps_source_doc(self, mock_es, sample_docs):
        with patch("src.indexer.bulk", return_value=(3, [])) as mock_bulk:
            index_documents(mock_es, "test-index", sample_docs)

        actions = list(mock_bulk.call_args[0][1])
        sources = [a["_source"] for a in actions]
        assert sources == sample_docs

    def test_returns_errors_from_bulk(self, mock_es, sample_docs):
        errors = [{"index": {"error": "shard failure"}}]
        with patch("src.indexer.bulk", return_value=(2, errors)):
            success, returned_errors = index_documents(mock_es, "test-index", sample_docs)

        assert success == 2
        assert returned_errors == errors
