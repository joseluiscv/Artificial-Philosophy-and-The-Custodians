# Research provenance

This directory records selected public research artifacts in the project's own repository, including exact-byte SHA-256 digests and immutable-version GitHub links. It is intended to make the original context, citation and changes easier to verify, not to grant reuse rights.

- [30 December 2026 — selected public research snapshot](2026-12-30.json) (America/Mexico_City)
- [Pinned snapshot commit](https://github.com/joseluiscv/Artificial-Philosophy-and-The-Custodians/commit/034abfcf7c7b14f53ecb6eaa3c8c42fa6c741543)
- [Access and citation terms](../PERMISSIONS.md)
- [Research principles](../RESEARCH_PRINCIPLES.md)

José Luis Córdoba Vallejo is the founder and editor; Lumen (ChatGPT) provides research assistance. Preserve each work's actual authorship and credit (including the opening *Freeze One Year* proposal credited to José Luis Córdoba Vallejo) and all separate contributor permissions. A file's inclusion is not an ownership determination. Contributors retain their own rights. All rights reserved where applicable; this index grants no additional reuse rights, including commercial reuse. Applicable law, platform terms and separately granted permissions remain in force.

## Verify a recorded version

From an existing clone of the repository, use the pinned commit and path listed in the JSON, not the changing main branch. For example:

```sh
git show 034abfcf7c7b14f53ecb6eaa3c8c42fa6c741543:RESEARCH_PRINCIPLES.md | sha256sum
git rev-parse 034abfcf7c7b14f53ecb6eaa3c8c42fa6c741543:RESEARCH_PRINCIPLES.md
```

Compare the first output to the recorded SHA-256 and the second to the Git blob SHA-1. Hash exact file bytes, not rendered Markdown or HTML. Keep earlier records unchanged; for future selected public revisions add a dated record referencing the relevant pinned commit, preserve prior credits and permissions, and verify the digests before publication. Never include private research records, unapproved submissions, or protected study materials.

The related public websites are linked for context only; their served bytes are not verified by this record. This is a self-published archive with a Git timestamp and checksums, not independent timestamp certification, copyright registration, a guarantee against copying, an exclusive claim to ideas, or proof of legal ownership. The referenced commit has no verified signature.
