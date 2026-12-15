# /// script
# requires-python = ">=3.10"
# dependencies = ["pageindex[claude]==0.8.12"]
# ///

"""Ask questions about a long PDF with PageIndex, through the Claude subscription.

    pdfask ask <pdf> "<question>"   index the PDF if needed, then answer
    pdfask index <pdf>              index only
    pdfask list                     show the indexed PDFs
"""
import hashlib
import os
import sys
from collections.abc import Iterator
from pathlib import Path

from pageindex import PageIndexClient

STORE = Path(os.environ.get("PDFASK_STORE", "~/.local/share/pageindex")).expanduser()

client = PageIndexClient(
    index={"model": "claude-code/haiku", "storage_path": str(STORE)},
    chat="claude-code/opus",
)


def documents() -> Iterator[dict]:
    limit = 50
    offset = 0
    while True:
        page = client.list_documents(limit=limit, offset=offset)
        yield from page["documents"]
        offset += limit
        if offset >= page["total"]:
            return


def doc_id_for(pdf: Path) -> str:
    sha256 = hashlib.sha256()
    with pdf.open("rb") as file:
        for chunk in iter(lambda: file.read(1024 * 1024), b""):
            sha256.update(chunk)
    digest = sha256.hexdigest()

    legacy_id = None
    for doc in documents():
        stored_hash = (doc.get("metadata") or {}).get("sha256")
        if stored_hash == digest:
            return doc["id"]
        if stored_hash is None and doc["name"] == pdf.name and legacy_id is None:
            legacy_id = doc["id"]
    if legacy_id is not None:
        return legacy_id

    print(f"Indexing {pdf.name} (first time only)...", file=sys.stderr)
    doc_id = client.submit_document(str(pdf), metadata={"sha256": digest})["doc_id"]
    print(f"Indexed: {doc_id}", file=sys.stderr)
    return doc_id


def main(argv: list[str]) -> int:
    cmd = argv[0] if argv else ""
    if cmd == "list":
        for d in documents():
            print(f"{d['name']}  ({d.get('pageNum')} pages)  {d['id']}")
        return 0
    if cmd in ("index", "ask") and len(argv) >= 2:
        pdf = Path(argv[1]).expanduser()
        if not pdf.is_file():
            print(f"Error: file not found: {pdf}", file=sys.stderr)
            return 1
        doc_id = doc_id_for(pdf)
        if cmd == "ask" and len(argv) >= 3:
            print(client.chat(" ".join(argv[2:]), doc_id=doc_id, show_process=False,
                              citations="markdown"))
            return 0
        if cmd == "index":
            return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
