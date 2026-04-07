"""
Example: basic full-text search with pretty output.
Run: python examples/basic_search.py "python performance"
"""

import sys
from pathlib import Path

from rich.console import Console
from rich.table import Table

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.client import get_client, get_index
from src.searcher import full_text_search

console = Console()


def display_hits(response: dict) -> None:
    hits = response["hits"]["hits"]
    total = response["hits"]["total"]["value"]

    console.print(f"\n[bold green]{total} hit(s) found[/bold green]\n")

    table = Table(show_header=True, header_style="bold cyan")
    table.add_column("Score", style="dim", width=6)
    table.add_column("Title")
    table.add_column("Tags")
    table.add_column("Rating", width=6)

    for hit in hits:
        src = hit["_source"]
        table.add_row(
            f"{hit['_score']:.2f}",
            src.get("title", ""),
            ", ".join(src.get("tags", [])),
            str(src.get("rating", "")),
        )

    console.print(table)


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or "python"
    es = get_client()
    index = get_index()

    console.print(f"Searching for: [bold]{query}[/bold]")
    response = full_text_search(es, index, query)
    display_hits(response)
