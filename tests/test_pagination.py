"""Offline tests for listing pagination, id-walking, and entry fetch.

``list_ids``, ``iter_ids``, ``get_entry`` and ``iter_entries`` all go through
``pyromhacking.transport.get_html``; here that call is monkeypatched to
replay the real recorded fixtures under ``tests/fixtures/`` instead of
hitting the network, so pagination/resume behaviour is exercised without
FlareSolverr.
"""
import pytest

from pyromhacking import hacks
import pyromhacking
from pyromhacking._parse import NotFoundError, parse_listing_next_page
from pyromhacking.models import Hack


# ---- parse_listing_next_page ----------------------------------------------


def test_parse_listing_next_page_hacks(listing_html):
    assert parse_listing_next_page(listing_html) == 449


def test_parse_listing_next_page_no_links():
    assert parse_listing_next_page("<html><body>no pagination here</body></html>") is None


# ---- list_ids / iter_ids ---------------------------------------------------


def test_list_ids_single_page(monkeypatch, listing_html):
    calls = []

    def fake_get_html(path, params=None, **kwargs):
        calls.append(path)
        return listing_html

    monkeypatch.setattr(hacks.transport, "get_html", fake_get_html)
    ids = hacks.list_ids("hacks", startpage=1)
    assert len(ids) == 20
    assert calls == ["/?page=hacks&startpage=1"]


def test_list_ids_unknown_section():
    with pytest.raises(ValueError):
        hacks.list_ids("bogus")


def _site(monkeypatch, pages, total=None):
    """Serve listing pages of the given ids; *total* adds the results caption."""
    def get_html(path, params=None, **kwargs):
        page = int(path.rsplit("=", 1)[1])
        ids = pages.get(page, [])
        links = "".join(f'<a href="/hacks/{i}/">x</a>' for i in ids)
        if total is None:
            return links or "<p>No results</p>"
        first = 2 * page - 1
        return (f"<table><caption>({first} to {first + len(ids) - 1}) of {total} Results"
                f"</caption></table>{links}")

    monkeypatch.setattr(hacks.transport, "get_html", get_html)


def test_iter_ids_walks_multiple_pages(monkeypatch):
    """Three pages of 2 ids each, then an empty page stops the walk."""
    _site(monkeypatch, {1: ["1", "2"], 2: ["3", "4"], 3: ["5", "6"]})
    assert list(hacks.iter_ids("hacks")) == ["1", "2", "3", "4", "5", "6"]


def test_iter_ids_respects_max_pages(monkeypatch):
    _site(monkeypatch, {1: ["1"], 2: ["2"], 3: ["3"]})
    assert list(hacks.iter_ids("hacks", max_pages=2)) == ["1", "2"]


def test_iter_ids_resumes_from_start_page(monkeypatch):
    _site(monkeypatch, {5: ["50"], 6: ["60"]})
    assert list(hacks.iter_ids("hacks", start=5)) == ["50", "60"]


def test_iter_ids_stops_on_all_duplicate_page(monkeypatch):
    """A page whose ids were already seen ends the walk (loop guard)."""
    _site(monkeypatch, {1: ["1", "2"], 2: ["1", "2"], 3: ["9"]})
    assert list(hacks.iter_ids("hacks")) == ["1", "2"]


def test_iter_ids_stops_at_the_last_page_that_the_caption_names(monkeypatch):
    _site(monkeypatch, {1: ["1", "2"], 2: ["3", "4"], 3: ["9"]}, total=4)
    assert list(hacks.iter_ids("hacks")) == ["1", "2", "3", "4"]


@pytest.mark.parametrize("second", [["1", "2"], []], ids=["repeated", "no-links"])
def test_iter_ids_raises_when_a_listing_stops_early(monkeypatch, second):
    _site(monkeypatch, {1: ["1", "2"], 2: second}, total=8)
    with pytest.raises(pyromhacking.UnexpectedPageError):
        list(hacks.iter_ids("hacks"))


@pytest.mark.parametrize("second", [
    "<table><caption>0 Results</caption></table>",
    "<p>Access denied: no results for your address</p>",
    '<table><caption>(3 to 4) of 6 Results</caption></table><a href="/hacks/3/">x</a>'
    '<a href="/hacks/4/">x</a>',
], ids=["zero", "block", "short"])
def test_iter_ids_compares_with_the_total_of_the_pages_read(monkeypatch, second):
    pages = [
        '<table><caption>(1 to 2) of 6 Results</caption></table>'
        '<a href="/hacks/1/">x</a><a href="/hacks/2/">x</a>',
        second,
        "<table><caption>0 Results</caption></table>",
    ]
    monkeypatch.setattr(hacks.transport, "get_html",
                        lambda path, **kw: pages[int(path.rsplit("=", 1)[1]) - 1])
    with pytest.raises(pyromhacking.UnexpectedPageError, match="of 6 entries"):
        list(hacks.iter_ids("hacks"))


@pytest.mark.parametrize("pages", [
    [(1, 2, 4, "12"), (1, 2, 4, "12")],
    [(1, 2, 6, "12"), (3, 4, 6, "34"), (3, 4, 6, "34")],
    [(1, 2, 6, "12"), (3, 4, 6, "34"), (1, 2, 6, "12")],
    [(1, 2, 6, "12"), (3, 4, 6, "34"), (5, 6, 6, "34")],
], ids=["first-again", "second-again", "first-as-third", "repeat-that-claims-last"])
def test_iter_ids_raises_when_a_page_is_repeated(monkeypatch, pages):
    def get_html(path, **kwargs):
        first, to, total, ids = pages[int(path.rsplit("=", 1)[1]) - 1]
        links = "".join(f'<a href="/hacks/{i}/">x</a>' for i in ids)
        return f"<table><caption>({first} to {to}) of {total} Results</caption></table>{links}"

    monkeypatch.setattr(hacks.transport, "get_html", get_html)
    with pytest.raises(pyromhacking.UnexpectedPageError):
        list(hacks.iter_ids("hacks"))


def test_iter_ids_allows_an_entry_on_two_pages_and_a_new_total(monkeypatch):
    """An entry added during the walk moves one entry to the next page."""
    def page(first, to, total, *ids):
        links = "".join(f'<a href="/hacks/{i}/">x</a>' for i in ids)
        return f"<table><caption>({first} to {to}) of {total} Results</caption></table>{links}"

    pages = [page(1, 2, 4, 1, 2), page(3, 4, 5, 2, 3), page(5, 5, 5, 4)]
    monkeypatch.setattr(hacks.transport, "get_html",
                        lambda path, **kw: pages[int(path.rsplit("=", 1)[1]) - 1])
    assert list(hacks.iter_ids("hacks")) == ["1", "2", "3", "4"]


# ---- get_entry / iter_entries ---------------------------------------------


def test_get_entry_hack(monkeypatch, hack_html):
    monkeypatch.setattr(
        hacks.transport, "get_html", lambda path, params=None, **kw: hack_html
    )
    entry = hacks.get_entry("hacks", "1")
    assert isinstance(entry, Hack)
    assert entry.id == "1"


def test_get_entry_not_found_raises(monkeypatch):
    error_html = "<html><body><div class='topbar'><h2>Error Encountered!</h2></div></body></html>"
    monkeypatch.setattr(
        hacks.transport, "get_html", lambda path, params=None, **kw: error_html
    )
    with pytest.raises(NotFoundError):
        hacks.get_entry("hacks", "999999999")


def test_get_entry_unknown_section():
    with pytest.raises(ValueError):
        hacks.get_entry("bogus", "1")


def test_iter_entries_skips_404s(monkeypatch, hack_html):
    """iter_entries continues past a 404'd id instead of aborting the crawl."""
    error_html = "<html><body><div class='topbar'><h2>Error Encountered!</h2></div></body></html>"

    monkeypatch.setattr(hacks, "iter_ids", lambda section, **kw: iter(["1", "404", "2"]))

    def fake_get_html(path, params=None, **kw):
        if "/hacks/404/" in path:
            return error_html
        return hack_html

    monkeypatch.setattr(hacks.transport, "get_html", fake_get_html)
    entries = list(hacks.iter_entries("hacks"))
    assert len(entries) == 2
    assert all(isinstance(e, Hack) for e in entries)
