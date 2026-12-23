# Fetch and list entries
<!-- agent-hint
covers: the calls that fetch and list entries, their errors and the transport settings
source: pyromhacking/hacks.py, pyromhacking/transport.py, pyromhacking/__init__.py
generated: no
verify: python ../.github/scripts/check_examples.py
see: search.md
-->

The four sections are `hacks`, `translations`, `utilities` and `documents`. Each has its own ids: hack 1 and translation 1 are different entries.

## One entry

| Call | Returns |
| :--- | :--- |
| `get_hack(id)` | `Hack` |
| `get_translation(id)` | `Translation` |
| `get_utility(id)` | `Utility` |
| `get_document(id)` | `Document` |
| `get_entry(section, id)` | The record of that section |

## Listing pages

| Call | Returns |
| :--- | :--- |
| `list_ids(section, startpage=1)` | The ids on one listing page |
| `list_hacks()`, `list_translations()`, `list_utilities()`, `list_documents()` | The same, for one section |
| `iter_ids(section, start=1, max_pages=None)` | Ids over consecutive pages |
| `iter_entries(section, start=1, max_pages=None)` | One record for each of these ids |
| `crawl(sections=None, seen=None, max_entries=0)` | One `dict` for each entry, by default of hacks and translations |

`iter_ids` skips an id that it already gave. It stops at the last page that the site names, or at a page with no new id. When a page has no new id but says that more pages follow, it raises `UnexpectedPageError`. It also raises it when the walk ends with fewer ids than the site states. Set `max_pages`: without it, the walk covers the whole section. `iter_entries` skips an id whose page says that the entry does not exist. Each record costs one more request.

`crawl` gives each entry once. Its `seen` set holds `"<section>/<id>"` keys, so a later call with the same set skips those entries. It does not request their pages.

```python
import pyromhacking
from pyromhacking import transport

caption = "<table><caption>Results ({} to {}) of 3 Results</caption></table>"
pages = {1: caption.format(1, 2) + '<a href="/hacks/1/">a</a><a href="/hacks/2/">b</a>',
         2: caption.format(3, 3) + '<a href="/hacks/3/">c</a>'}
transport.get_html = lambda path, params=None: pages[int(path.rsplit("=", 1)[1])]

print(list(pyromhacking.iter_ids("hacks")))
```

```text
['1', '2', '3']
```

## Errors

| Case | What you get |
| :--- | :--- |
| The page says that the entry does not exist | `pyromhacking.NotFoundError` |
| HTTP error, 404 included, without FlareSolverr | `requests.HTTPError` |
| A bot challenge page, without FlareSolverr | `RuntimeError` |
| With FlareSolverr, a 404, 503 or challenge page | `pyromhacking.UnexpectedPageError` |
| FlareSolverr fails to solve the request | `RuntimeError`, or `requests.HTTPError` when the server answers with an HTTP error |
| No connection | `requests.ConnectionError` |
| A page from which the data cannot be read | `pyromhacking.UnexpectedPageError`, a `RuntimeError` |
| A section name that is not one of the four | `ValueError` |

An entry page without an entry table or a title raises `UnexpectedPageError`. A listing page with no entry links gives `[]` only when the page says that it has no results, and raises if not.

```python
import pyromhacking
from pyromhacking import transport

transport.get_html = lambda path, params=None: '<div class="topbar"><h2>Error Encountered!</h2></div>'

try:
    pyromhacking.get_hack("999999")
except pyromhacking.NotFoundError as error:
    print(error)
```

```text
hacks/999999 does not exist
```

## Delay, timeout and proxy

The client waits 2 seconds between requests. `pyromhacking.set_delay(seconds)` changes the delay for the whole process.

A direct request has a timeout of 60 seconds. A `timeout` that you set on the session replaces it. The session timeout does not apply with FlareSolverr. Then `PYROMHACKING_FLARESOLVERR_TIMEOUT` sets the time to solve a request, in milliseconds, default 60000. All requests use one session, a `requests.Session` subclass from `unblock_requests`. `transport.get_session()` returns it: set `timeout` or `proxies` there. The session also reads `HTTP_PROXY` and `HTTPS_PROXY`. `pyromhacking.reset_session()` drops it, so that the next call reads the environment again.

## Solver and archive

`PYROMHACKING_FLARESOLVERR_URL` gives the address of a FlareSolverr server. Without it the client sends direct requests, which a bot check can refuse. Other `unblock_requests` settings use the prefix `PYROMHACKING_`.

When a live request fails, the session can answer from a copy in the Wayback Machine. You get no sign of this, and the data can be old.

---
[Home](index.md) · [Next →](search.md)
