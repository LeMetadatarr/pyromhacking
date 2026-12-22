# pyromhacking
<!-- agent-hint
covers: what pyromhacking is, how to install it and one first run
source: pyromhacking/__init__.py, pyromhacking/transport.py, pyproject.toml
generated: no
verify: python ../.github/scripts/check_examples.py
see: docs/index.md
-->

pyromhacking is a Python client for [romhacking.net](https://www.romhacking.net). It reads the pages of ROM hacks, fan translations, utilities and documents, and returns typed records. It searches and lists each of these four sections, and writes JSONL files. The site has no API, so the client reads HTML, and a change of the site can break it.

It does not download or apply patches, submit entries, or read the forum or the game pages.

You are responsible for the terms of [romhacking.net](https://www.romhacking.net).

## Install

You need Python 3.11 or later. pyromhacking is not on PyPI, so install from a clone.

```bash
git clone https://github.com/LeMetadatarr/pyromhacking
cd pyromhacking
uv venv
source .venv/bin/activate
uv pip install --prerelease=allow .
```

The site has a Cloudflare bot check. Run a [FlareSolverr](https://github.com/FlareSolverr/FlareSolverr) server and give its address:

```bash
export PYROMHACKING_FLARESOLVERR_URL=http://localhost:8191
```

## Quickstart

This example runs offline: it gives the client a made-up page in place of the site.

```python
import pyromhacking
from pyromhacking import transport

PAGE = """<div class="newsitem">
<div class="topbar"><h2>Sample Hack</h2><div class="date">Hack of Sample Game</div></div>
<table class="entryinfo">
<tr><th>Released By</th><td>Ann, Bob</td></tr>
<tr><th>Platform</th><td>NES</td></tr>
<tr><th>Patch Version</th><td>1.0</td></tr>
<tr><th>Downloads</th><td>1,234</td></tr>
</table></div>"""

transport.get_html = lambda path, params=None: PAGE

hack = pyromhacking.get_hack("1")
print(hack.title, "|", hack.game, "|", hack.system, "|", hack.version)
print(hack.authors, hack.downloads)
```

```text
Sample Hack | Sample Game | NES | 1.0
['Ann', 'Bob'] 1234
```

## Documentation

| Page | What you get there |
| :--- | :--- |
| [Documentation index](docs/index.md) | The reading order |
| [Fetch and list entries](docs/entries.md) | One entry, listing pages, errors, delay and proxy |
| [Search](docs/search.md) | Filters, result pages and result fields |
| [Records and export](docs/dataset.md) | Fields, external IDs, JSONL export |

## License

The code is Apache-2.0. The authors of the entries on romhacking.net keep the rights to their text and files.
