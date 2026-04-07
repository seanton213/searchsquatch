"""
Example: aggregations — top tags and average rating across the corpus.
Run: python examples/aggregations.py
"""

import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.client import get_client, get_index
from src.searcher import aggregate_by_tag

console = Console()


if __name__ == "__main__":
    es = get_client()
    index = get_index()

    response = aggregate_by_tag(es, index)
    aggs = response["aggregations"]

    avg = aggs["avg_rating"]["value"]
    console.print(f"\nCorpus average rating: [bold yellow]{avg:.2f}[/bold yellow]\n")

    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Tag")
    table.add_column("Doc Count", justify="right")

    for bucket in aggs["tags"]["buckets"]:
        table.add_row(bucket["key"], str(bucket["doc_count"]))

    console.print(table)
