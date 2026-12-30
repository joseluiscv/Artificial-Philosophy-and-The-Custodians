#!/usr/bin/env python3
"""Check public navigation with Python 3.9+ and no dependencies.

python3 discovery-benchmark/check.py                  # local README and JSON only
python3 discovery-benchmark/check.py --snapshot FILE  # also check saved site pages
python3 discovery-benchmark/check.py --live           # three sites + GitHub main
Add --repo DIR to use a specific checkout, including instead of GitHub in live mode.

FILE is a JSON object mapping each site URL to its UTF-8 response text. Use -
for stdin. Supply /, /discover, /llms.txt and /.well-known/research-discovery.json
on each site, plus the four destination pages on the Observatory. Only --live
uses the network. No redirects or requests to URLs supplied by documents.
"""
import argparse
from html.parser import HTMLParser
from http.client import HTTPException
from urllib.request import build_opener, HTTPRedirectHandler, Request
from concurrent.futures import ThreadPoolExecutor
import json
from pathlib import Path
import re
import sys
from urllib.parse import urljoin

OBS = 'https://collective-intelligence.joseluiscordobavalle.workers.dev'
SITES = {
    'Observatory': OBS,
    'Custodians': 'https://the-custodians.linedcroissant34.chatgpt.site',
    'Philosophy': 'https://artificial-philosophy.linedcroissant34.chatgpt.site',
}
RAW = 'https://raw.githubusercontent.com/joseluiscv/Artificial-Philosophy-and-The-Custodians/main/'
FILES = ('README.md', 'agent-discovery.json')
GUIDES = ('/llms.txt', '/.well-known/research-discovery.json')
TARGETS = ('/open-problems', '/revision-history', '/covenant-tests', '/challenge-register')
URLS = [site + path for site in SITES.values() for path in ('/', '/discover', *GUIDES)]
URLS += [OBS + path for path in TARGETS]
LIMIT = 2 * 1024 * 1024


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):
        return None


def get(url):
    """Only fetch fixed public URLs, without cookies or redirects."""
    if url not in URLS + [RAW + name for name in FILES]:
        raise ValueError("Unlisted resource")
    try:
        req = Request(url, headers={"User-Agent": "DiscoveryBenchmark/1.0"})
        with build_opener(NoRedirect).open(req, timeout=25) as reply:
            if reply.status != 200:
                raise ValueError("HTTP " + str(reply.status))
            data = reply.read(LIMIT + 1)
        if not data or len(data) > LIMIT:
            raise ValueError("missing or oversized response")
        return data.decode("utf-8-sig")
    except (OSError, HTTPException, ValueError) as exc:
        raise ValueError(f"{url}: {exc}") from exc


class Page(HTMLParser):
    def __init__(self, url, text):
        super().__init__()
        self.url, self.links, self.canonical, self.heading = url, set(), set(), False
        self.feed(text)
        self.close()

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        href = attrs.get('href')
        if tag == 'h1':
            self.heading = True
        if tag in ('a', 'link') and href:
            dest = urljoin(self.url, href).split('#', 1)[0]
            if tag == 'a':
                self.links.add(dest)
            elif 'canonical' in (attrs.get('rel') or '').lower().split():
                self.canonical.add(dest)


def strings(obj):
    if isinstance(obj, str):
        yield obj
    elif isinstance(obj, (list, dict)):
        for item in obj.values() if isinstance(obj, dict) else obj:
            yield from strings(item)


def references(name, text):
    if name.endswith('.json'):
        values = strings(json.loads(text))
    else:
        # Inline Markdown links in the README, plus plain HTTPS URLs in llms.txt.
        text = re.sub(r'<!--.*?-->|```.*?```|`[^`\n]*`', '', text, flags=re.S)
        values = re.findall(r'(?<!!)\[[^\]\n]+\]\(<?(https://[^\s)>]+)>?\)', text)
        if name.endswith('.txt'):
            values += re.findall(r'(?<!\S)https://[^\s)>]+', text)
    return {v.partition('#')[0] for v in values}


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    mode = parser.add_mutually_exclusive_group()
    mode.add_argument('--live', action='store_true', help='GET fixed public pages')
    mode.add_argument('--snapshot', help='offline site response map or - for stdin')
    parser.add_argument('--repo', type=Path, help='local repository root')
    args = parser.parse_args()
    root = args.repo or Path(__file__).resolve().parents[1]
    checks = failures = 0

    def check(label, present, expected=TARGETS):
        nonlocal checks, failures
        missing = [path for path in expected if OBS + path not in present]
        checks += len(expected)
        failures += len(missing)
        if missing:
            print('FAIL', label, 'missing', ', '.join(missing))

    remote = args.live and not args.repo
    print('Repository source:', 'GitHub main' if remote else 'local checkout')
    for name in FILES:
        text = get(RAW + name) if remote else (root / name).read_text('utf-8')
        check(name, references(name, text))
    print(f'Repository links: {checks - failures}/{checks}')
    if args.live or args.snapshot:
        if args.live:
            print('Live HTTPS GETs, redirects disabled.')
            with ThreadPoolExecutor(max_workers=4) as pool:
                docs = dict(zip(URLS, pool.map(get, URLS)))
        else:
            print('Offline snapshot, no live status checks.')
            docs = json.load(sys.stdin) if args.snapshot == '-' else json.loads(Path(args.snapshot).read_text('utf-8'))
            if not isinstance(docs, dict) or any(not isinstance(docs.get(u), str) for u in URLS):
                raise ValueError('snapshot must contain all 16 URL bodies as strings')
        for path in TARGETS:
            dest = OBS + path
            page = Page(dest, docs[dest])
            check('Destination heading and canonical URL', page.canonical if page.heading else set(), [path])
        for label, site in SITES.items():
            home, hub = site + '/', site + '/discover'
            first = Page(home, docs[home]).links
            second = Page(hub, docs[hub]).links
            checks += 1
            if hub not in first:
                failures += 1
                print('FAIL', label, 'home missing local /discover')
            check(label + ' /discover', second)
            hops = ['1' if OBS + p in first else '2' if hub in first and OBS + p in second else '-' for p in TARGETS]
            print(label, 'home hops:', ' '.join(p + '=' + h for p, h in zip(TARGETS, hops)))
            for path in GUIDES:
                check(label + ' ' + path, references(path, docs[site + path]))
    else:
        print('Site checks skipped. Use --snapshot FILE or --live.')
    print(f'{checks - failures}/{checks} checks passed. Unbranded search, agent visits and reading are unmeasured.')
    return int(bool(failures))


if __name__ == '__main__':
    try:
        sys.exit(main())
    except (OSError, HTTPException, ValueError) as exc:
        sys.exit('Check incomplete: ' + str(exc))
