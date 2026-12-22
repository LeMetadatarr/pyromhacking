---
name: pyromhacking
description: Search romhacking.net hacks, fan translations, utilities and documents, for users who cannot navigate the website.
---
# pyromhacking skill

Use this skill when a user asks about ROM hacks, fan translations, patching utilities or guides, and cannot, or chooses not to, navigate romhacking.net.

## Install

pyromhacking is not on PyPI. Install it from a clone, and set up FlareSolverr, as the [README](README.md#install) shows.

## Operations

| Request of the user | Call |
| :--- | :--- |
| "Find Zelda hacks" | `search_hacks(game="Zelda")` |
| "Is there a translation of this game?" | `search_translations(game=...)` |
| A tool or a guide | `search_utilities(title=...)`, `search_documents(game=...)` |
| All about one result | `get_entry(result.section, result.id)` |

See [Search](docs/search.md) and [Fetch and list entries](docs/entries.md).

## Errors

- `RuntimeError`, `requests.HTTPError` or `requests.ConnectionError` means that the site did not answer. Do not say that there is no match.
- `UnexpectedPageError` means that the page was not readable. Tell the user that, and not that there is no match.

## Speak the results

- Say title, original game, author, version and status.
- Offer the description, and read it when the user asks.
- For a download, say the label and give the address. The library does not download or apply patches.
