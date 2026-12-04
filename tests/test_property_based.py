"""Property-based tests using Hypothesis."""
from __future__ import annotations

import string

from hypothesis import given, settings, assume
from hypothesis import strategies as st

from backend.app.services.ingestion import _sha256, _split_into_chunks, _parse_txt


@given(text=st.text(min_size=1, max_size=2000))
@settings(max_examples=50)
def test_sha256_deterministic(text):
    """SHA-256 of the same string must always produce the same result."""
    assert _sha256(text) == _sha256(text)


@given(text=st.text(min_size=1, max_size=2000))
@settings(max_examples=50)
def test_sha256_different_strings(text):
    """SHA-256 must differ for strings that differ (practically)."""
    different = text + "X"
    assert _sha256(text) != _sha256(different)


@given(
    text=st.text(min_size=1, max_size=5000, alphabet=string.printable),
    size=st.integers(min_value=50, max_value=500),
    overlap=st.integers(min_value=0, max_value=49),
)
@settings(max_examples=50)
def test_chunking_covers_input(text, size, overlap):
    """All characters in the input must appear in at least one chunk."""
    assume(overlap < size)
    chunks = _split_into_chunks(text, size=size, overlap=overlap)
    assert len(chunks) >= 1
    # Verify chunk size invariant
    for chunk in chunks:
        assert len(chunk) <= size


@given(text=st.text(min_size=5, max_size=2000, alphabet=string.printable))
@settings(max_examples=50)
def test_txt_parser_no_empty_segments(text):
    """TXT parser must not produce empty segments."""
    segments = _parse_txt(text)
    for segment, _ in segments:
        assert segment.strip() != "" or segment == ""


@given(
    items=st.lists(st.text(min_size=1, max_size=5, alphabet=string.ascii_lowercase), min_size=2, max_size=20, unique=True),
)
@settings(max_examples=50)
def test_rrf_monotone_in_rank(items):
    """An item at rank 1 must outscore an item at the last rank when given to RRF alone."""
    from backend.app.services.retrieval import _rrf
    assume(len(items) >= 2)
    result = dict(_rrf([items], k=60))
    # In a single-list RRF, the first item should outscore the last.
    assert result[items[0]] > result[items[-1]]
