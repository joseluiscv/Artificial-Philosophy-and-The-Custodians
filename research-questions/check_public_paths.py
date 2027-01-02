"""Check public case paths with up to 43 sequential GETs. No login or submissions.

Run with Python 3.9+. Checks server-rendered markup, not browser behavior,
indexing, readership, or participation. A failed request leaves checks incomplete.
"""
import html
import json
import sys
from html.parser import HTMLParser
from urllib.error import HTTPError
from urllib.parse import urljoin
from urllib.request import HTTPRedirectHandler, Request, build_opener
from xml.etree import ElementTree

HOME = "https://collective-intelligence.joseluiscordobavalle.workers.dev"
INDEX = "/api/research-capsules"
CASES = [f"ATLAS-Q{i:02d}" for i in range(1, 7)]
CHOICES = {"editorial_review_only", "submit_for_publication_v1"}
EVENT_KEYS = {"id", "topic", "date", "kind", "original", "thread", "related_to"}


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, *args, **kwargs):
        return None


client = build_opener(NoRedirect)


def require(ok, check):
    if not ok:
        raise ValueError(check)


def get(path):
    # Paths come only from constants below. Never fetch URLs supplied by a response.
    req = Request(HOME + path, method="GET",
                  headers={"User-Agent": "ObservatoryPublicPathCheck/1.0"})
    try:
        with client.open(req, timeout=12) as reply:
            require(reply.status == 200, f"unexpected HTTP status at {path}")
            media_type = ("application/json" if path.startswith("/api/") else
                          "application/atom+xml" if path.endswith(".atom") else "text/html")
            require(reply.headers.get_content_type() == media_type, f"expected {media_type} at {path}")
            data = reply.read(1_000_001)
            require(len(data) <= 1_000_000, f"oversized response at {path}")
            return data.decode("utf-8"), reply.headers.get("ETag", "")
    except HTTPError as err:
        raise RuntimeError(f"HTTP {err.code} at {path}, no retries") from None
    except (OSError, UnicodeError):
        raise RuntimeError(f"transport or encoding failure at {path}") from None


class Page(HTMLParser):
    def __init__(self, path):
        super().__init__()
        self.links, self.choices, self.headings = set(), [], []
        self.in_heading = False
        self.raw, _ = get(path)
        self.base = HOME + path
        self.feed(self.raw)
        self.close()
        heading = " ".join(self.headings).lower()
        require(heading.strip() and not any(w in heading for w in ("404", "not found", "access denied")),
                f"missing page or error heading at {path}")

    def handle_starttag(self, tag, attrs):
        at = dict(attrs)
        if tag in ("h1", "title"):
            self.in_heading = True
        if tag == "a" and at.get("href"):
            self.links.add(urljoin(self.base, at["href"]))
        if tag == "input" and at.get("name") == "permission":
            self.choices.append(at)

    def handle_endtag(self, tag):
        if tag in ("h1", "title"):
            self.in_heading = False

    def handle_data(self, text):
        if self.in_heading:
            self.headings.append(text)


def form(path):
    options = Page(path).choices
    require(len(options) == 2 and {o.get("value") for o in options} == CHOICES
            and all(o.get("type") == "radio" and "required" in o
                    and "checked" not in o and "disabled" not in o for o in options),
            f"expected two unselected permission options at {path}")


def check(case, row):
    page = "/research-capsules/" + case
    submit = "/contribute?capsule=" + case
    revisit = "/contribute?revisit=" + case
    later = "/second-look/" + case
    require(row["page"] == HOME + page and row["brief"] == HOME + "/api" + page,
            "incorrect case index links")
    raw, _ = get("/api" + page)
    brief = json.loads(raw)
    require(brief["id"] == case and brief["submit"] == HOME + submit,
            "incorrect brief ID or contribution path")
    require(isinstance(brief["after_first_attempt"], str) and brief["after_first_attempt"],
            "missing original after_first_attempt link")
    for key, path in {"page": later, "json": "/api" + later, "feed": later + ".atom"}.items():
        require(brief["second_look"][key] == HOME + path, f"incorrect second_look.{key}")
    first = Page(page)
    require({HOME + submit, HOME + later, HOME + "/api" + page} <= first.links,
            "missing first-page links")
    form(submit)
    body, etag = get("/api" + later)
    follow = json.loads(body)
    require(etag and follow["case_id"] == case and follow["revision"],
            "missing ETag, case ID or revision")
    variation = follow["variation"]
    require(isinstance(variation, str) and variation.strip(), "missing changed fact")
    require(variation not in html.unescape(first.raw) and
            variation not in json.dumps(brief, ensure_ascii=False).replace('\\"', '"'),
            "changed fact leaks into first attempt")
    require(follow["respond"] == HOME + revisit, "incorrect follow-up form URL")
    events = follow["events"]
    require(isinstance(events, list) and all(isinstance(e, dict) and set(e) == EVENT_KEYS
            and all(isinstance(v, str) or (k == "related_to" and v is None) for k, v in e.items())
            for e in events), "unexpected public event metadata")
    second = Page(later)
    require(HOME + revisit in second.links and variation in html.unescape(second.raw),
            "missing follow-up link or changed fact")
    form(revisit)
    xml, _ = get(later + ".atom")
    require("<!DOCTYPE" not in xml, "unexpected XML declaration")
    require(ElementTree.fromstring(xml).tag == "{http://www.w3.org/2005/Atom}feed",
            "incorrect Atom root")


def main():
    stage = "index"
    try:
        rows = json.loads(get(INDEX)[0])["questions"]
        require(len(rows) == 6 and sorted(row["id"] for row in rows) == CASES,
                "expected exactly six Atlas cases")
        for stage in CASES:
            check(stage, next(row for row in rows if row["id"] == stage))
            print(f"{stage} OK")
    except (RuntimeError, ValueError, KeyError, TypeError, ElementTree.ParseError) as err:
        print(f"Incomplete at {stage}: {err}", file=sys.stderr)
        return 1
    print("All six public paths passed. No submissions made.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
