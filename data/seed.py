"""
Generate and load sample documents using Faker.
Run: python data/seed.py
"""

import random
import sys
from pathlib import Path

from faker import Faker

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.client import get_client, get_index
from src.indexer import create_index, index_documents

fake = Faker()

TAGS = [
    "python", "javascript", "rust", "go", "devops",
    "ml", "databases", "security", "frontend", "backend",
    "cloud", "open-source", "career", "testing", "performance",
]


def generate_docs(n: int = 200) -> list[dict]:
    docs = []
    for _ in range(n):
        docs.append(
            {
                "title": fake.sentence(nb_words=random.randint(4, 10)).rstrip("."),
                "body": " ".join(fake.paragraphs(nb=random.randint(2, 5))),
                "tags": random.sample(TAGS, k=random.randint(1, 4)),
                "author": fake.name(),
                "published_at": fake.date_time_between(
                    start_date="-2y", end_date="now"
                ).isoformat(),
                "rating": round(random.uniform(1.0, 5.0), 1),
            }
        )
    return docs


if __name__ == "__main__":
    es = get_client()
    index = get_index()

    create_index(es, index, recreate=True)
    docs = generate_docs(200)
    success, errors = index_documents(es, index, docs)

    print(f"Indexed {success} documents.")
    if errors:
        print(f"Errors: {errors}")
