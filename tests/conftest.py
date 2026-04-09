import pytest
from unittest.mock import MagicMock


@pytest.fixture
def mock_es():
    """A MagicMock standing in for an Elasticsearch client."""
    return MagicMock()


@pytest.fixture
def sample_docs():
    return [
        {
            "title": "Getting started with Python",
            "body": "Python is a versatile language used in many domains.",
            "tags": ["python", "backend"],
            "author": "Alice",
            "published_at": "2024-01-15T10:00:00",
            "rating": 4.5,
        },
        {
            "title": "Elasticsearch for beginners",
            "body": "Learn how to index and search documents efficiently.",
            "tags": ["databases", "backend"],
            "author": "Bob",
            "published_at": "2024-03-20T09:30:00",
            "rating": 4.8,
        },
        {
            "title": "Frontend performance tips",
            "body": "Optimize your JavaScript bundle size and load times.",
            "tags": ["javascript", "frontend", "performance"],
            "author": "Carol",
            "published_at": "2024-06-01T14:00:00",
            "rating": 3.9,
        },
    ]
