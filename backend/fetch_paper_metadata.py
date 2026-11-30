"""Refresh local paper titles from OpenAlex for the current citation dataset."""

import csv
import json
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import urlopen

DATA_DIR = Path(__file__).resolve().parent / "data"


def fetch_missing_title(paper_id):
    # Merged OpenAlex works may return a different ID in batch results.
    short_id = paper_id.rsplit("/", 1)[-1]
    try:
        with urlopen(
            f"https://api.openalex.org/works/{short_id}?select=id,display_name", timeout=30
        ) as response:
            return paper_id, json.load(response).get("display_name")
    except (OSError, ValueError):
        return paper_id, None


def main():
    with (DATA_DIR / "paper_citation_links_within_fsu.csv").open(
        newline="", encoding="utf-8"
    ) as file:
        paper_ids = sorted({value for row in csv.DictReader(file) for value in (row["source"], row["target"])})

    metadata_path = DATA_DIR / "paper_metadata.json"
    metadata = json.loads(metadata_path.read_text(encoding="utf-8")) if metadata_path.exists() else {}
    for start in range(0, len(paper_ids), 100):
        batch = paper_ids[start:start + 100]
        query = urlencode({
            "filter": "openalex_id:" + "|".join(paper_id.rsplit("/", 1)[-1] for paper_id in batch),
            "select": "id,display_name",
            "per-page": 100,
        })
        for attempt in range(3):
            try:
                with urlopen(f"https://api.openalex.org/works?{query}", timeout=60) as response:
                    works = json.load(response)["results"]
                break
            except (OSError, ValueError):
                if attempt == 2:
                    raise
                time.sleep(2 ** attempt)

        metadata.update({work["id"]: work["display_name"] for work in works})
        # Save progress so a failed refresh preserves the titles already fetched.
        temporary_path = metadata_path.with_suffix(".tmp")
        temporary_path.write_text(
            json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
        temporary_path.replace(metadata_path)
        print(f"Processed {min(start + 100, len(paper_ids))}/{len(paper_ids)} papers", flush=True)

    unresolved = [paper_id for paper_id in paper_ids if not metadata.get(paper_id)]
    with ThreadPoolExecutor(max_workers=4) as executor:
        for paper_id, title in executor.map(fetch_missing_title, unresolved):
            if title:
                metadata[paper_id] = title
    metadata_path.write_text(
        json.dumps(metadata, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    missing = sum(not metadata.get(paper_id) for paper_id in paper_ids)
    print(f"Saved titles to {metadata_path}; {missing} papers without titles.")


if __name__ == "__main__":
    main()
