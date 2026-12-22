# Records and export
<!-- agent-hint
covers: the fields of the records, the external ID dicts and the JSONL export
source: pyromhacking/models.py, pyromhacking/ids.py, pyromhacking/dataset.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: entries.md
-->

## Fields

All four records have these fields.

| Field | Type |
| :--- | :--- |
| `id`, `section`, `url`, `title` | `str` |
| `game`, `game_url`, `system`, `category`, `version` | `str` |
| `release_date`, `last_modified`, `status`, `description` | `str` |
| `authors`, `images` | `list[str]` |
| `rating` | `float` or `None` |
| `downloads` | `int` or `None` |
| `files` | `list[DownloadFile]` with `label` and `url` |
| `credits` | `list[Credit]` with `contributor`, `contribution` and `listed_credit` |

A text field that the page does not have is `""`, but `game` is an exception. `game` then holds the subtitle, or the title for the three other sections. A file `url` is the link as the page writes it, which can be a path without the host. `console` is another name for `system`.

| Record | Added fields |
| :--- | :--- |
| `Hack` | `hack_type`, `genre`, `patching_information` |
| `Translation` | `language`, `genre`, `published_by`, `game_date`, `game_description`, `patching_information` |
| `Utility` | `os`, `language` |
| `Document` | `document_type`, `language` |

Each record has `as_dict`.

## External IDs

`entry_to_extra(entry)` gives a flat `str` to `str` dict with keys that start with `romhacking_`. `hack_to_extra`, `translation_to_extra`, `utility_to_extra` and `document_to_extra` do the same for one type. Join on `romhacking_section` and `romhacking_id` together, because the ids of the sections overlap.

```python
import pyromhacking

print(pyromhacking.entry_url("hacks", "5"))
print(pyromhacking.parse_ref("https://www.romhacking.net/translations/7/"))
extra = pyromhacking.hack_to_extra(pyromhacking.Hack(id="5", title="Sample Hack", system="NES"))
print(extra["romhacking_hacks_id"], extra["romhacking_system"])
```

```text
https://www.romhacking.net/hacks/5/
('translations', '7')
5 NES
```

## Export to JSONL

```bash
pyromhacking-dataset hacks --out hacks.jsonl --limit 10 --delay 2
pyromhacking-dataset all --out romhacking_dataset --limit 5 --max-pages 1 --quiet
```

`all` writes one file for each section into the folder of `--out`. A row is `as_dict` of the record plus `xref`, the external ID dict. From Python, use `dataset.iter_rows(section, limit=None)`, `dataset.export_jsonl(section, path, limit=None)` or `dataset.export_all(folder)`.

An export writes to `<path>.part` and replaces the file when it ends, so a failed export keeps the old file and leaves the `.part` file. It cannot continue a stopped run. Each row costs one request, plus the listing pages. Without `--limit` or `--max-pages` it walks the whole section.

---
[← Search](search.md) · [Home](index.md)
