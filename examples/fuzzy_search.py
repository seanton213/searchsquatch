"""
Example: fuzzy search — tolerates typos.
Run: python examples/fuzzy_search.py "pyhton databse"
"""

import sys
from pathlib import Path

from rich.console import Console

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.client import get_client, get_index
from src.searcher import fuzzy_search

console = Console()


if __name__ == "__main__":
    query = " ".join(sys.argv[1:]) or "pyhton"
    es = get_client()
    index = get_index()

    console.print(f"Fuzzy searching for: [bold]{query}[/bold]")
    response = fuzzy_search(es, index, query)
    hits = response["hits"]["hits"]
    total = response["hits"]["total"]["value"]

    console.print(f"\n[bold green]{total} hit(s)[/bold green]")
    for hit in hits[:5]:
        src = hit["_source"]
        console.print(
            f"  [cyan]{hit['_score']:.2f}[/cyan]  {src['title']}  "
            f"[dim]{', '.join(src.get('tags', []))}[/dim]"
        )
