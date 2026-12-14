# Empire Barber Supply reports

    [Complete Action List](https://ben-friendship.github.io/empire-barber-mobile-strategy/optimization-report.html?results=016448999503) · [Consolidated speed report](https://ben-friendship.github.io/empire-barber-mobile-strategy/speed-summary.html?results=016448999503) · [Draft review](https://ben-friendship.github.io/empire-barber-mobile-strategy/draft-review.html?results=016448999503)

    The Action List contains 20 items with Problem, Proposed action and Benefit columns, draft status, mockups and relevant page links. Shopify publication is not approved. Keep original audited problems and shopper benefits separate from test commentary.

    ## Latest saved draft results

    14 December 2026 · Each figure is the median of three simulated readings. Page batches come from different stages; these are not new tests run during this document update.

    | Page | Desktop LCP | Desktop range | Mobile LCP | Mobile range |
    | --- | ---: | ---: | ---: | ---: |
    | Homepage | 0.5 s | 0.5–0.5 s | 1.7 s | 1.7–2.9 s |
| Product | 0.4 s | 0.4–0.4 s | 2.4 s | 1.6–2.8 s |
| Hair Clippers | 0.6 s | 0.5–0.7 s | 2.3 s | 2.2–2.9 s |

Google’s Good LCP target is 2.5 seconds or less. Individual loads can exceed the target. These lab readings do not establish Google’s real-visitor assessment or a change in rankings.

The draft omits hidden recommendation-image downloads and requests native payment content near the controls on eligible signed-out US product pages. Other shoppers and excluded products retain the previous rendering. Payment completion remains untested. See the consolidated report for the full prepared changes and scope.

## Current documents and historical evidence

The Action List, consolidated speed report, detailed fixes and draft review use the same current measurement source. Every earlier speed report opens with the synchronized results and graphs. Its original tests, recommendations and graphs are clearly marked historical and preserved in an expandable section. The two early strategy proposals point readers to the current Action List.

`report-assets/document-status.json` lists every published document, its status and result-set version. It also distinguishes current data files from historical experiment data. Do not overwrite earlier trial values to make them match current results.

## Update and verify all documents

Update the complete retained batches in `report-assets/retained-speed-readings.json` and their provenance in `speed-comparison-sources.json`. Update prepared actions in `speed-proposal.json` when the draft changes. Then run:

```sh
python3 scripts/build_speed_summary.py
python3 scripts/speed_proposal.py
python3 scripts/sync_report_documents.py
python3 scripts/check_main_report.py
python3 scripts/check_all_reports.py
```

The synchronization step refreshes every current graph, summary table, archive notice and this README. Checks reject stale figures, mismatched graph data, missing documents and changed historical chart values. The report review date does not imply a fresh test of every page or connected account.
