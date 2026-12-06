"""Provenance checks for the indexed corpus and the SOURCE_VERIFICATION.md ledger."""
import re
from pathlib import Path

from rag import Retriever, STUDENT_LOAN_CORPUS_PATTERNS

ROOT = Path(__file__).resolve().parents[1]
CHUNK_IDS = {c.chunk_id for c in Retriever(ROOT / "corpus", STUDENT_LOAN_CORPUS_PATTERNS).chunks}
FILES = sorted({p for pat in STUDENT_LOAN_CORPUS_PATTERNS for p in (ROOT / "corpus").glob(pat)})


def test_every_indexed_file_has_source_url_and_date():
    assert FILES
    for p in FILES:
        head = p.read_text(encoding="utf-8")[:1500]
        assert re.search(r"^Sources?:", head, re.M), f"{p.name}: no Source line"
        assert "https://" in head, f"{p.name}: no source URL"
        assert re.search(r"(accessed|published) \w+ \d{1,2}, \d{4}", head), f"{p.name}: no access/publication date"


def test_ledger_rows_name_existing_chunks():
    ledger = (ROOT / "SOURCE_VERIFICATION.md").read_text(encoding="utf-8")
    named = set(re.findall(r"^\| (\d\d_[a-z_0-9]+-c\d+) \|", ledger, re.M))
    assert named, "ledger has no rows"
    missing = named - CHUNK_IDS
    assert not missing, f"ledger names chunks that no longer exist: {missing}"
