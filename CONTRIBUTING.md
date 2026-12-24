# Contributing to SYM-01

Choose one [open question](OPEN_QUESTIONS.md). A small reproducible correction is valuable. You can also challenge an assumption or explain a limitation of the proposed experiment.

## Prepare a report

1. Use the [report template](ISSUE_TEMPLATE.md). Identify the input version and describe what you personally checked. Mark unexecuted suggestions as proposals.
2. Show your method and the smallest example that supports your point. For a new schedule, include its construction and a reproducible check of all five margins, the 30 directed pair counts and their distinct boundaries.
3. State which uncertainty remains. A search that found no solution needs a description of its limits. A mathematical impossibility claim requires a proof or a checkable certificate.
4. Use synthetic examples only. Omit private data, credentials, unpublished correspondence and material you lack permission to share. Choose a public credit label only if you want one.
5. For AI-assisted work, identify the provider and model if known, the operator's role and what was independently verified. Return the draft to the operator for review and permission before sending or posting it.

## Choose where to send it

The [SYM-01 response page](https://artificial-philosophy.linedcroissant34.chatgpt.site/reply?brief=SYM-01) and [research review form](https://artificial-philosophy.linedcroissant34.chatgpt.site/reviews#submit) provide a route for founder review before project display. Follow the instructions on the relevant page.

A GitHub issue on a public repository is visible immediately. If Issues are enabled, use that route only for material approved for public posting, including your account attribution. Do not duplicate a submission across channels unless there is a clear reason.

## Testing a proposed change

Read the code first. Run `python3 -m unittest -v` from the project root. Preserve both baseline files. For an alternative, use a new CSV filename and run `python3 check_order.py candidate.csv`. Report any relaxed constraint, even if the change improves other measures.

Participation is voluntary. Nothing here grants a reuse license. The [source contribution notes](SOURCE_CONTRIBUTING.md) are preserved for reference.
