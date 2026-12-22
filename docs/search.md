# Search
<!-- agent-hint
covers: the search calls, their filters and results
source: pyromhacking/hacks.py, pyromhacking/_parse.py, pyromhacking/models.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: entries.md, dataset.md
-->

`search_entries(section, title="", author="", game="", platform=0, category=0, startpage=1)` searches one section. `search_hacks`, `search_translations`, `search_utilities` and `search_documents` take the title first and the same filters. You can use the filters together. `platform` and `category` are the numbers that the lists on the site use, and 0 means all.

## Result page

A call returns one page with `results`, `total`, `page_from` and `page_to`. You can loop over it and take its length. To read all matches, raise `startpage` until `page_to` reaches `total`, and stop when a page is empty.

```python
import pyromhacking
from pyromhacking import transport

PAGE = """<table><caption>Results (1 to 1) of 1 Results</caption>
<tr><th>Title</th><th>Released By</th><th>Platform</th><th>Downloads</th></tr>
<tr><td><a href="/hacks/5/">Sample Hack</a></td><td>Ann</td><td>NES</td><td>1,234</td></tr></table>"""
transport.get_html = lambda path, params=None: PAGE

page = pyromhacking.search_hacks("sample", platform=1)
print(page.total, page.page_from, page.page_to)
for result in page:
    print(result.id, result.title, result.platform, result.downloads)
```

```text
1 1 1
5 Sample Hack NES 1234
```

## Result fields

Each `SearchResult` has `id`, `section`, `url`, `title`, `released_by`, `game`, `genre`, `platform`, `category`, `status`, `language`, `downloads` and `date`. A field is empty when the table of that section has no such column. `downloads` is an `int` or `None`. For all the data of an entry, call `get_entry(result.section, result.id)`.

No match gives `total` 0 and an empty `results`. A page without a results table gives the same, so an empty result does not prove that there is no match. An HTTP error raises `requests.HTTPError`, and a bot challenge page raises `RuntimeError`.

---
[← Fetch and list entries](entries.md) · [Home](index.md) · [Next →](dataset.md)
