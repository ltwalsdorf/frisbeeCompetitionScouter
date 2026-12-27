# Initial data-source feasibility (2026-12-27)

- The public [ultidb/source-data](https://github.com/ultidb/source-data) repository publishes schema-versioned JSON snapshots. It has no license shown in its repository metadata, so this project has not copied its implementation or bundled its data.
- Direct unauthenticated request to UltiVerse's team-search endpoint returned HTTP 403 with error code 1010 from the cloud runtime. No live API integration is established; no access controls were bypassed.
- The public live-branch GitHub directory contained 449 USAU 2026 tournament snapshots. Three independently inspected documents included Nebraska (Cornfed):
  - Midwest Throwdown: 24 teams, 7 Cornfed game records.
  - Western North Central D-I conferences: 7 teams, 5 Cornfed game records.
  - North Central D-I regionals: 12 teams, 6 Cornfed game records.
- All 18 identified game records were marked Final. These are historical snapshots dated August 28; not proof of live retrieval or of complete historical coverage. USAU pages could not be independently checked during this pass.
- Each Nebraska team object was missing sourceTeamId and URL, despite the schema carrying those fields. Never merge identities across events on a name alone. Placements and future opponent logic require further verification.
- `snapshot_import.py` is an independently written, local-file-only importer for authorized snapshots. It emits team-oriented game records, preserves source provenance and excludes roster details. It does not use the live backend or store upstream data in this repository.

Run:

```
python -m unittest discover -v
python snapshot_import.py /path/to/authorized-snapshot.json --team Nebraska
```

Next: establish a permitted, reliable live or recurring data source, verify results directly against USAU, and resolve stable team identity before building the website. No polling is enabled.

## Alternative: Apache-licensed usau-scraper

Tested the published `usau-scraper 0.2.0` package in an isolated Python 3.12 environment on December 27. Installation succeeded, including dependencies. The release exports team functions, but its tournament-pool function is an empty stub, even though the later GitHub main branch implements tournament pool and bracket parsing. A bounded invocation of the published team-schedule function for Nebraska/Cornfed returned HTTP 503 from USAU's team rankings page before it could retrieve a team. No data was recovered and no request was retried or routed around the failure. The 503 does not prove the parser is incompatible; the live retrieval is simply unverified. The package currently performs worse than the three retrievable historical snapshots, but could be retested if normal USAU access becomes available. No dependency was adopted.
