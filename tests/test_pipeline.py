import json

import pytest

from pipeline import extract as extraction
from pipeline.load import load


def test_repeated_license_attributes_with_different_source_ids_are_preserved():
    seen = set()
    extraction.validate_page(
        [
            {"source_row_id": "a", "animalname": "LUNA"},
            {"source_row_id": "b", "animalname": "LUNA"},
        ],
        seen,
    )
    assert seen == {"a", "b"}


@pytest.mark.parametrize("rows", [[{}], [{"source_row_id": "a"}, {"source_row_id": "a"}]])
def test_missing_or_duplicate_source_identifiers_fail(rows):
    with pytest.raises(ValueError):
        extraction.validate_page(rows, set())


def test_checksum_failure_happens_before_any_warehouse_statement(tmp_path):
    (tmp_path / "licenses.jsonl").write_text('{"changed":true}\n')
    (tmp_path / "manifest.json").write_text(json.dumps({"sha256": "bad"}))
    with pytest.raises(ValueError, match="checksum"):
        load(None, tmp_path)


@pytest.mark.parametrize("changed_count,changed_version", [(True, False), (False, True)])
def test_changing_source_never_publishes_a_manifest(
    monkeypatch, tmp_path, changed_count, changed_version
):
    monkeypatch.setattr(extraction, "ROOT", tmp_path)
    monkeypatch.setattr(extraction, "session", lambda: object())
    calls = {"count": 0, "metadata": 0}

    def fake_get(client, url, params=None):
        if url == extraction.METADATA_URL:
            calls["metadata"] += 1
            return {"rowsUpdatedAt": calls["metadata"] if changed_version else 1}
        if "count(*)" in params.get("$select", ""):
            calls["count"] += 1
            return [{"row_count": str(3 if changed_count and calls["count"] == 2 else 2)}]
        return [
            {"source_row_id": "a", "extract_year": "2026"},
            {"source_row_id": "b", "extract_year": "2026"},
        ]

    monkeypatch.setattr(extraction, "get_json", fake_get)
    with pytest.raises(ValueError):
        extraction.extract(2026)
    assert not list(tmp_path.glob("data/raw/*/manifest.json"))


def test_paging_continues_from_source_identifier(monkeypatch, tmp_path):
    monkeypatch.setattr(extraction, "ROOT", tmp_path)
    monkeypatch.setattr(extraction, "session", lambda: object())
    queries = []

    def fake_get(client, url, params=None):
        if url == extraction.METADATA_URL:
            return {"rowsUpdatedAt": 1}
        if "count(*)" in params.get("$select", ""):
            return [{"row_count": "3"}]
        queries.append(params)
        ids = ["a", "b"] if len(queries) == 1 else ["c"]
        return [{"source_row_id": i, "extract_year": "2026"} for i in ids]

    monkeypatch.setattr(extraction, "get_json", fake_get)
    folder = extraction.extract(2026, page_size=2)
    assert ":id > 'b'" in queries[1]["$where"]
    assert json.loads((folder / "manifest.json").read_text())["row_count"] == 3
    assert len((folder / "licenses.jsonl").read_text().splitlines()) == 3
