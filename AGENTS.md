# AGENTS

Guidance for agents working on `pyromhacking`.

## What this is

A typed scraper client for romhacking.net (RHDN). Four sections (`hacks`,
`translations`, `utilities`, `documents`) share one detail and one listing
skeleton, so a single parser and a single listing module cover all four.

## Layout

| Path | Role |
| --- | --- |
| `pyromhacking/__init__.py` | public API surface (`__all__`) |
| `pyromhacking/transport.py` | `unblock_requests.CloudflareSession` via FlareSolverr |
| `pyromhacking/_clean.py` | string-cleaning + id/number extraction helpers |
| `pyromhacking/_parse.py` | BeautifulSoup parsing of detail + listing pages |
| `pyromhacking/models.py` | typed dataclasses (`Hack`, `Translation`, ...) |
| `pyromhacking/hacks.py` | listing enumeration + detail fetch (entity module) |
| `pyromhacking/ids.py` | flat external-ID dict converters; anchor + ref parsing |
| `pyromhacking/dataset.py` | HF JSONL builders (4 configs, `export_jsonl`) |
| `docs/` | per-topic documentation |
| `examples/` | runnable scripts |
| `tests/` | offline fixture tests + a live smoke test (`-m live`) |

## Rules

- All HTTP goes through `transport.get_html`.
- The sidebar of the site uses the same `newsitem` and `topbar` classes as an entry, so the parser takes the `newsitem` around the `entryinfo` table.
- A new field goes on the model, its `as_dict`, the `*_to_extra` converter in `ids.py` and `docs/dataset.md`.
- Never edit `pyromhacking/version.py` or `CHANGELOG.md`. The release workflows write them.

## Tests

```bash
pytest -m "not live"
```

Tests marked `live` use the network and need `PYROMHACKING_FLARESOLVERR_URL`. The offline pages are in `tests/fixtures/`.

The examples of the README and `docs/` are checked by the shared checker in [LeMetadatarr/.github](https://github.com/LeMetadatarr/.github). CI calls it in `.github/workflows/docs.yml`.
