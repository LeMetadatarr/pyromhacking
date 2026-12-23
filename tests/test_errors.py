"""A page that is not the data asked for raises; it never becomes an empty result."""
import itertools

import pytest
import requests

import pyromhacking
from pyromhacking import dataset, hacks, transport
from pyromhacking._parse import parse_entry, parse_listing, parse_search_results

PAGES = {
    "empty": "",
    "bare": "<html></html>",
    "refused": "<html><title>Access denied</title><body><table><tr><td>x</td></tr></table></body></html>",
    "changed": "<table><caption>(1 to 20) of 174 Results</caption><tr><th>Title</th></tr>"
               "<tr><td><a href='/new/1'>x</a></td></tr></table>",
}


def _raises(call):
    with pytest.raises(pyromhacking.UnexpectedPageError):
        call()


@pytest.mark.parametrize("section", hacks.SECTIONS)
@pytest.mark.parametrize("page", PAGES)
def test_a_page_without_an_entry_raises(section, page):
    _raises(lambda: parse_entry(PAGES[page], section, "1"))


@pytest.mark.parametrize("section", hacks.SECTIONS)
def test_a_block_page_that_says_does_not_exist_is_not_a_missing_entry(section):
    page = "<html><body><p>Access denied: this resource does not exist. Error encountered.</p></body></html>"
    _raises(lambda: parse_entry(page, section, "1"))


def test_an_entry_table_without_a_title_raises():
    _raises(lambda: parse_entry("<div class='newsitem'><table class='entryinfo'></table></div>",
                                "hacks", "1"))


@pytest.mark.parametrize("parse", [parse_listing, parse_search_results])
@pytest.mark.parametrize("page", PAGES)
def test_a_page_without_results_that_does_not_say_so_raises(parse, page):
    _raises(lambda: parse(PAGES[page], "hacks"))


@pytest.mark.parametrize("parse", [parse_listing, parse_search_results])
def test_a_page_that_says_there_is_nothing_is_empty(parse):
    assert list(parse("<table><caption>0 Results</caption></table>", "hacks")) == []


def test_crawl_keeps_an_id_that_two_sections_use(monkeypatch, hack_html, translation_html):
    listing = "".join(f"<a href='/{s}/{i}/'>x</a>"
                      for s, i in itertools.product(["hacks", "translations"], [1, 2]))

    def get_html(path, params=None, **kwargs):
        if path.startswith("/?page="):
            return listing
        return hack_html if path.startswith("/hacks/") else translation_html

    monkeypatch.setattr(hacks.transport, "get_html", get_html)
    seen = {"hacks/2"}
    urls = [row["url"].split("/", 3)[3] for row in pyromhacking.crawl(seen=seen)]
    assert urls == ["hacks/1/", "translations/1/", "translations/2/"]
    assert seen == {"hacks/1", "hacks/2", "translations/1", "translations/2"}


def test_crawl_does_not_request_a_seen_entry(monkeypatch, hack_html):
    listing = "".join(f"<a href='/hacks/{i}/'>x</a>" for i in (1, 2))
    requested = []

    def get_html(path, params=None, **kwargs):
        if path.startswith("/?page="):
            return listing
        requested.append(path)
        return hack_html

    monkeypatch.setattr(hacks.transport, "get_html", get_html)
    rows = list(pyromhacking.crawl(["hacks"], seen={"hacks/1"}))
    assert requested == ["/hacks/2/"]
    assert [row["url"].split("/", 3)[3] for row in rows] == ["hacks/2/"]


def test_every_request_has_a_timeout(monkeypatch):
    calls = []

    class Session:
        timeout = None

        def get(self, url, **kwargs):
            calls.append(kwargs)
            response = requests.Response()
            response.status_code, response._content = 200, b"x"
            return response

    monkeypatch.setattr(transport, "get_session", Session)
    monkeypatch.setattr(transport, "_min_delay", 0.0)
    transport.get_html("/hacks/1/")
    Session.timeout = 5
    transport.get_html("/hacks/1/")
    assert [c["timeout"] for c in calls] == [60, 5]


def test_a_failed_export_keeps_the_old_file(tmp_path, monkeypatch, hack_html):
    def entries(section, **kwargs):
        yield parse_entry(hack_html, "hacks", "1")
        parse_entry("<html></html>", "hacks", "2")

    monkeypatch.setattr(hacks, "iter_entries", entries)
    out = tmp_path / "hacks.jsonl"
    out.write_text("old\n")
    _raises(lambda: dataset.export_jsonl("hacks", str(out)))
    assert out.read_text() == "old\n"
