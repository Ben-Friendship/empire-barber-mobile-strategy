# Empire Barber Supply reports

[Open the latest improvement plan and mockups](https://ben-friendship.github.io/empire-barber-mobile-strategy/optimization-report.html)

The report contains 20 items, each with a problem, proposed action and benefit. Five mobile fixes have separate before/draft mockups, draft status and links to the original and unpublished themes. Published as a static GitHub Pages document. This report does not modify the Shopify store.

Mobile entries cover carousel arrows, narrow-screen header fit, collection tap areas, product-card sizing and the searchable brand menu. All five are added to the unpublished draft. Earlier speed readings varied; the latest follow-up is linked below. The speed item describes the original loading and response issues and proposed fixes, rather than only the latest unresolved test findings.

Item 7 covers headings and missing search-description fallbacks across all collection templates. Its links include Clippers, Trimmers, Shavers, Razors, Brushes & Combs, and Barber Supplies.

The earlier mobile strategy remains on the homepage. Report images are stored in `report-assets/`.

[Read the measured speed results](https://ben-friendship.github.io/empire-barber-mobile-strategy/speed-measurement.html). The report includes the primary toolbar-hidden comparison and all 32 individual measurements.

Speed isolation follow-up: `speed-isolation.html` contains 24 valid homepage measurements across four unpublished variants and two devices. The earlier desktop slowdown was not consistently reproduced. Image delivery is smaller; a first-row promotion picture still loads lazily and waits for a fade. No live theme edits or transactions were made during the experiment.

Draft loading fixes: `draft-speed-results.html` records 36 matched measurements on homepage, product and collection pages. Six draft files changed for first-row loading, gallery thumbnails, collection image sizes, listener cleanup and filter parameter removal. Homepage middle LCP is good; mobile product/collection still exceed 2.5 seconds. Live theme remains unchanged.

Critical loading follow-up: `critical-loading-results.html` records 24 retained-version measurements, plus a separate reverted-priority experiment. Product and collection pages avoid a duplicate stylesheet, and gallery priority passes through correctly. Mobile speed is not cleared; no overall mobile gain is claimed. Live settings remain unchanged.

[Latest theme and mobile checks](https://ben-friendship.github.io/empire-barber-mobile-strategy/theme-work-results.html): five more draft files address zoom downloads, repeated slider handlers, unrelated tooltip work and mobile collection image hints. Eleven captured readings cover baseline, intermediate and retained stages, with stage labels. Product main-content loading is within target in three current readings; collection loading and startup blocking remain uneven. Manual phone-size controls passed, but slow-phone interaction throttling was unavailable. No live theme or cart changes.

[14 December app isolation and cleanup](https://ben-friendship.github.io/empire-barber-mobile-strategy/app-isolation-results.html): nine app-comparison readings and three retained-draft readings. Neither EcomSend nor Shopify Forms removal showed a consistent gain, so both stay enabled in the main draft. One snippet change avoids 34 empty colour-picker components without changing card geometry or real swatches. No overall laboratory speed gain was measured. Live-origin mobile CrUX data passes; this is not a draft-specific or page-specific pass.

[Draft review for approval](https://ben-friendship.github.io/empire-barber-mobile-strategy/draft-review.html): phone-size browser controls, category metadata and shipping wording reviewed. Sort controls are native buttons with larger mobile tap areas; buying-guide metadata matches its content; the unverified shipping-progress message is held off. Real slower-phone and fresh PRO checks remain for final review. The live theme is unchanged.

Client proposal update: Item 1 now lists 11 original speed and response problems with proposed actions and benefits, including all retained draft improvements. The actions are written as proposed live-store work; draft preparation is identified separately. Failed or reverted experiments are not presented as fixes. Mobile preview review is confirmed, and Shopify publication is not approved.

## Keep the main action list current

The main page is `optimization-report.html`. Keep its draft statuses, mockups and charts aligned with the latest saved evidence. Preserve original audited problems and keep test commentary out of Benefit entries. Do not mark rejected or restored trials as added to the draft.

For newer retained collection measurements, update `report-assets/speed-comparison-sources.json` to the complete batch from the retained draft. The chart generator reads its values and ranges from those source records and rejects records from a different theme. Keep baseline and historical reports intact; explain different measurement dates in the linked chart notes.

After an evidence or status update, run:

```sh
python3 scripts/build_speed_summary.py
python3 scripts/speed_proposal.py
python3 scripts/check_main_report.py
```

Also review visible mockups against the current draft: a disabled feature must not appear as an added draft feature. The main page's update date records the report review, not a new audit of the live store or every connected account.

The consolidated speed document is [speed-summary.html](speed-summary.html). It covers all 17 detailed speed fixes in seven groups, current page measurements and the removed trials. Item 1 links to it once. Original reports remain in its collapsed archive. Every latest page/device bar now uses `retained-speed-readings.json`, with original report provenance checked before publication.

Product loading follow-up: `report-assets/product-loading-followup.json` preserves every follow-up stage. Current product bars use its retained main-draft runs. Invisible recommendation images are omitted; eligible signed-out US equipment pages request native payment content near the controls. Other shoppers and excluded products retain the previous rendering. Payment completion remains untested.
