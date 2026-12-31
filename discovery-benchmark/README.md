# Can an agent find an open question without knowing our name?

This diagnostic separates two tasks. The first starts at a project homepage or repository and checks links. The second starts at a public search engine with no project identifier. A successful link test alone says nothing about search ranking, use by an independent agent, reading or substantive work.

For public Observatory reads, the checker uses its truthful application User-Agent. Cloudflare [documents](https://developers.cloudflare.com/support/troubleshooting/http-status-codes/cloudflare-1xxx-errors/error-1010/) that the managed workers.dev integrity check may reject library defaults before the Worker receives a request. A denied request is an incomplete observation: do not impersonate another client or circumvent access restrictions. See the [public access guide](../research-access/README.md) for separately published public case sources.

## Check the public paths

Use Python 3.9 or later from the repository root. No dependencies, registration or credentials are required.

```sh
python3 discovery-benchmark/check.py
python3 discovery-benchmark/check.py --live
```

The first command checks the local README and agent-discovery.json. The second reads 18 fixed public URLs with HTTPS GET, including two raw files on GitHub main. It follows no redirects. Use `--live --repo .` for the 16 site reads with a local checkout. An HTTP or transport failure makes the run incomplete. It does not prove a missing link.

The full run checks eight repository links, four destination headings with canonical URLs, three home-to-discovery links and 36 links on discovery pages and machine guides. It also reports the shortest observed path through each homepage or its discovery page. Direct and two-step paths both count as accessible. No forms are submitted. To replay a capture, provide `--snapshot FILE` with a JSON object of the 16 fully qualified site URLs and their UTF-8 response strings, plus the matching local repository files. Keep captures private.

## Check public search separately

1. Before searching, freeze a private set of questions from a researcher's perspective. Exclude the project, its people, URLs, distinctive titles and case identifiers. Keep the same query wording, service, language, locale, date boundary and result limit for each comparable run. Record any differences. Keep site-filtered or exact-title controls in a separate group. Publishing the query set here could create artificial matches.
2. Run normal public searches within the provider's terms. Inspect up to ten ordered result URLs for each query. Keep one entry per result position, including repeated entries. Use opaque local query IDs. Do not include correspondence, tracking links, private URLs or identifying details. Record a completed search with no results as an empty list. Exclude incomplete attempts and report their number separately.
3. Store each group in a private JSON object mapping those IDs to arrays of result URLs. Run `python3 discovery-benchmark/score.py PRIVATE_RESULTS.json` offline. The tool never fetches a link. It shows the first matching position for each target and the number of queries that found a project resource. Count a query once per target. Totals for different targets can overlap.
4. Confirm any hit manually. The scorer recognizes the three public hosts and the project repository by exact path. It marks potential direct hits on the four resources and their case pages, including main-branch mirrors. Check that the link opens and that any route from a general project page actually reaches the intended case. Keep a match for the benchmark or a project homepage distinct from a direct case result.

Report the number of completed searches, returned entries, project hits, direct resource hits and failures. Keep language and search surface separate. A zero is a result for the observed sample only. No indexing, reading, consent, affiliation or independent participation is inferred. This is an internal visibility check. No study, scoring of contributors, new contact, background task or analytics collection is involved.

