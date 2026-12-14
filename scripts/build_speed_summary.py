"""Compile the speed evidence into one client-readable, source-backed document."""
import json
from html import escape
from pathlib import Path
from speed_comparison import current_comparison_rows, speed_comparison_charts

ROOT = Path(__file__).resolve().parents[1]
proposal = json.loads((ROOT / 'report-assets/speed-proposal.json').read_text())
groups = [
    ('Pictures', [0, 2, 3], 'Load visible promotions and main product pictures promptly, remove their fade-in wait, request suitable image sizes, omit invisible recommendation pictures and defer later gallery pictures.', 'One homepage picture fell from 19,404 to 11,539 bytes, about 41% smaller. Thumbnail sources fell from 720 to 160 pixels. Invisible recommendation placeholders also stop requesting full-size pictures. These are image-level savings.'),
    ('Sliders and galleries', [1, 7, 8], 'Start lower sliders near the viewport, build mobile slides together, remove old handlers and limit product setup to the relevant panel.', 'Less repeated browser work; controls stay connected to the current gallery. No separate LCP saving was established for each cleanup.'),
    ('Shared styling', [5], 'Use the compiled component styling and retain the compatibility rules needed for the existing design.', 'Avoid roughly 40 KiB of overlapping older homepage CSS. This retained change is separate from the later rejected 9%-smaller stylesheet trial.'),
    ('Startup code', [4, 6, 10], 'Preload essential header code only, fetch zoom code when used, skip empty colour-picker setup and request eligible product-payment content as shoppers approach its controls.', 'Avoid about 26 KB of unused zoom code at startup on the inspected product page. Empty colour-picker components fell from 34 to zero. Eligible product pages keep the payment libraries out of the first-screen load.'),
    ('Filters and sorting', [9, 11, 12], 'Reuse mobile filter content, clean up old listeners, update checkboxes promptly and sort through section updates while preserving filters and history.', 'Remove the built-in 800 ms checkbox wait and avoid full-page sorting reloads. A request still needs time to return the updated products.'),
    ('Closed controls and menus', [13, 16], 'Load hidden price controls when opened and copy mobile-menu footer links on the first opening.', 'Keep about 10 KB of price-control code and 66 copied menu elements out of startup work. Menu links and price filtering remain available.'),
    ('Page stability', [14, 15], 'Apply spacing before the first paint and keep the desktop filter and product columns reserved throughout setup.', 'Remove a reproduced 48 px desktop / 30 px mobile upward jump and prevent a 258 px sideways move in the controlled sidebar-removal check.'),
]
covered = [index for _, indexes, _, _ in groups for index in indexes]
assert sorted(covered) == list(range(len(proposal['rows'])))
changes = ''.join('<tr><th scope="row">' + escape(label) + '</th><td>' + escape(action) + '</td><td>' + escape(result) + '</td></tr>' for label, _, action, result in groups)
rows = current_comparison_rows()
measurements = ''
for device in ['desktop', 'mobile']:
    for page in ['Homepage', 'Product', 'Hair Clippers']:
        before = next(row for row in rows if row['Device'] == device and row['Page'] == page and row['Version'] == 'Before measured fixes')
        after = next(row for row in rows if row['Device'] == device and row['Page'] == page and row['Version'] == 'Latest recorded draft')
        values = [device.title(), page, f"{before['Seconds']:g} s", f"{after['Seconds']:g} s", f"{after['Minimum']:g}–{after['Maximum']:g} s", after['Date']]
        measurements += '<tr>' + ''.join('<td>' + escape(value) + '</td>' for value in values) + '</tr>'

trials = [
    ('Extra collection image hints', 'Earlier collection-page preloads, sizing changes and stylesheet-discovery trials did not demonstrate reliable gains and were removed. A product-page early image hint is retained with the later changes; no separate saving is assigned to it.'),
    ('Apps, Google tags and wholesale embeds', 'Separate and combined exclusions reduced some startup work, but did not consistently improve main-content loading. Integrations remain enabled; duplicate purchase tracking was not established.'),
    ('Hidden menus and leaner cards', 'Reducing active markup did not produce reliable speed gains. The hidden-menu trial also removed nested links from the active navigation until opening. Both were rejected.'),
    ('Smaller component stylesheets', 'The early hero-only trial saved about 810 bytes. The later 12-section trial saved 4,241 bytes (8.7%), with mobile medians of 2.3 s before and 2.4 s during the trial. Neither was kept as a proven speed fix.'),
    ('Fewer collection products', 'Reducing the first-page product count did not improve LCP reliably. The existing 30-product page size remains.'),
]
trial_rows = ''.join('<tr><th scope="row">' + escape(title) + '</th><td>' + escape(finding) + '</td></tr>' for title, finding in trials)
archive = [{'label': 'Earlier detailed action breakdown and chart notes', 'href': 'speed-action-details.html'}] + proposal['evidence']
archive = [link for link in archive if not link['href'].startswith('http')]
archive_links = ''.join('<li><a href="' + escape(link['href'], quote=True) + '">' + escape(link['label']) + '</a></li>' for link in archive)
readings = json.loads((ROOT / 'report-assets/retained-speed-readings.json').read_text())['samples']
report_links = ''.join('<li>' + escape(f"{row['device'].title()} · {row['page']} · run {row['run']}: {row['lcp_seconds']:g} s") + ' — <a href="' + escape(row['report'], quote=True) + '">Google report</a></li>' for row in readings)
chart_html = speed_comparison_charts()
product_mobile = next(row for row in rows if row['Device'] == 'mobile' and row['Page'] == 'Product' and row['Version'] == 'Latest recorded draft')
product_desktop = next(row for row in rows if row['Device'] == 'desktop' and row['Page'] == 'Product' and row['Version'] == 'Latest recorded draft')
product_target_position = 'below' if product_mobile['Seconds'] < 2.5 else 'at' if product_mobile['Seconds'] == 2.5 else 'above'
product_target_result = 'meets' if product_mobile['Seconds'] <= 2.5 else 'does not meet'
followup = json.loads((ROOT / 'report-assets/product-loading-followup.json').read_text())
stage_rows = ''.join('<tr><td>' + escape(group['stage']) + '</td><td>' + escape(', '.join(f"{value:g}" for value in group['readings'])) + '</td><td>' + f"{group['median']:g} s" + '</td></tr>' for group in followup['groups'])
followup_html = f"""<h2 id="product-followup">Latest product-page follow-up</h2>
<p>The latest retained product-page median is <strong>{product_mobile['Seconds']:g} s on mobile</strong> (range {product_mobile['Minimum']:g}–{product_mobile['Maximum']:g} s) and <strong>{product_desktop['Seconds']:g} s on desktop</strong>. The mobile median is {product_target_position} Google's 2.5-second Good limit; individual readings still vary.</p>
<p>Hidden recommendation placeholders no longer download full-size product pictures. An early hint prioritizes the selected picture. On eligible signed-out US product pages, the native payment content and its libraries are requested as shoppers approach the controls. Logged-in shoppers, other markets, lower-priced products and excluded layouts keep the previous payment rendering.</p>
<p>Gallery changes, a colour change before payment content arrived, the matching variant data and recovery from a simulated failed request were checked. The payment area kept its measured phone spacing. No order or payment was made. Payment completion and a fresh PRO-price comparison remain pre-publication work.</p>
<p><strong>Comparison limit:</strong> the fresh control median in this follow-up was 2.4 s, and intermediate main-draft batches measured 2.6–2.7 s. The latest result {product_target_result} the lab target, but these overlapping small batches do not prove a guaranteed 0.3-second saving. The earlier independent 2.7 s product result remains historical.</p>
<details><summary>All product follow-up stages and source readings</summary><p>All three readings are retained for each stage. The wallet-removal and inline-template experiments were not kept. Moving styles earlier was also rejected. The last retained mobile and desktop stages supply the current product bars.</p><div class="scroll"><table><thead><tr><th>Stage</th><th>Readings (seconds)</th><th>Median</th></tr></thead><tbody>{stage_rows}</tbody></table></div><p><a href="report-assets/product-loading-followup.json">Product follow-up evidence</a></p></details>"""


document = '''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><meta name="robots" content="noindex,nofollow"><title>Empire Barber Supply — Speed Improvements and Test Results</title>
<style>
:root{color-scheme:light dark;--background:light-dark(#fff,#181818);--foreground:light-dark(#24262b,#eee);--border:light-dark(#dedee2,#46464b);--primary:light-dark(#2768b2,#91c0ff);--font-sans:system-ui,-apple-system,Segoe UI,sans-serif}
body{margin:0;background:var(--background);color:var(--foreground);font:16px/1.6 var(--font-sans)}main{max-width:1080px;margin:auto;padding:28px 20px 48px}h1{font-size:30px;line-height:1.2;font-weight:600;margin:20px 0 12px}h2{font-size:21px;font-weight:600;margin:30px 0 10px}p{margin:10px 0}a{color:var(--primary);text-underline-offset:3px}nav{display:flex;flex-wrap:wrap;gap:8px 20px;margin:20px 0}table{width:100%;border-collapse:collapse;font-size:14px}th,td{text-align:left;vertical-align:top;padding:12px 12px 12px 0;border-bottom:1px solid var(--border)}th{font-weight:600}.scroll{overflow-x:auto}details{margin:18px 0;border-top:1px solid var(--border);padding-top:12px}summary{font-weight:600;cursor:pointer}li{margin:7px 0}.date{opacity:.75}.result{padding:10px 0;border-top:1px solid var(--border);border-bottom:1px solid var(--border)}.changes th{width:18%}.changes td{width:41%}#empire-speed-comparison{margin:24px 0}.foot{margin-top:24px;font-size:14px}
@media(max-width:600px){main{padding:20px 16px}h1{font-size:25px}.changes table,.changes tbody,.changes tr,.changes th,.changes td{display:block;width:auto}.changes tr{padding:8px 0;border-bottom:1px solid var(--border)}.changes th,.changes td{border:0;padding:5px 0}.changes thead{display:none}}
@media print{body{background:#fff;color:#000}main{max-width:none;padding:0}nav{display:none}h2{break-after:avoid}tr{break-inside:avoid}a{color:inherit}.scroll{overflow:visible}details{break-inside:avoid}}
</style></head><body><main>
<p><a href="optimization-report.html#action-speed">← Complete Action List · Item 1</a></p>
<h1>Speed improvements and test results</h1><p class="date">Consolidated test evidence · Prepared in the unpublished draft</p>
<p class="result">The draft reduces unnecessary image downloads, styling and startup work, improves filter response and steadies the product layout. Additional experiments without reliable gains were removed. This document replaces the separate reading trail with one current summary.</p>
<nav aria-label="Report sections"><a href="#prepared">Prepared fixes</a><a href="#measurements">Results and dates</a><a href="#trials">Removed trials</a><a href="#interpretation">Google guidance and scope</a></nav>
<h2 id="prepared">1. What is prepared in the draft</h2>
<div class="changes"><table><thead><tr><th>Area</th><th>Prepared change</th><th>Supported outcome</th></tr></thead><tbody>''' + changes + '''</tbody></table></div>
<h2 id="measurements">2. Measurements and dates</h2>
<p>LCP measures when the main picture or text appears. Each bar is the median—the middle of three readings. The range includes all three readings; these figures are not averages.</p>
''' + chart_html + '''
<div class="scroll"><table><thead><tr><th>Device</th><th>Page</th><th>Saved baseline</th><th>Latest median</th><th>Latest range</th><th>Latest batch</th></tr></thead><tbody>''' + measurements + '''</tbody></table></div>
<p><strong>Dates matter.</strong> Baselines are from 11 December. Latest columns use the newest saved batch for each page and device; measurement dates appear in the table. These are different stages, not one simultaneous retest of the complete final theme. The product page was retested in the latest follow-up below. Its older 2.7 s independent-audit and 1.7 s earlier-round results are historical; the homepage’s newer 1.7 s median supersedes its older 2.3 s reading.</p>
<p>The original matched Hair Clippers mobile comparison was 5.8 → 2.6 s, about 55% sooner. The newer 2.3 s reading is from another batch. Do not calculate a new controlled improvement from 5.8 → 2.3 s or add savings from separate experiments.</p>
<p><strong>Layout movement:</strong> in the final layout-fix comparison, the median CLS score fell from 0.036 to 0.009 on desktop and from 0.029 to 0.001 on mobile. Lower means less movement. The controlled sidebar failure was fixed; the exact cause of every earlier intermittent shift was not established.</p>
''' + followup_html + '''
<h2 id="trials">3. Trials that were not kept</h2>
<table><thead><tr><th>Trial group</th><th>Finding and decision</th></tr></thead><tbody>''' + trial_rows + '''</tbody></table>
<p>The delayed menu-footer setup was retained as a small cleanup. Its reassessment did not reproduce the original large speed gain, so no guaranteed LCP saving is assigned to it.</p>
<h2 id="interpretation">4. Google guidance and practical scope</h2>
<p>Google’s “Good” LCP threshold is 2.5 seconds or less. These charts are simulated lab results. Google’s real-visitor Core Web Vitals assessment uses the 75th percentile over a 28-day period; an individual slower lab run does not establish a Google assessment failure. These tests do not establish a change in rankings or sales.</p>
<p>Layout and control checks covered phone, intermediate and desktop widths; menus, filters, sorting, history and gallery changes were exercised in the recorded browser checks. These are not field tap-response certification. No purchases or cart writes were made, and required app, tracking and PRO-pricing settings were preserved.</p>
<p>Three-reading batches are small and vary with the device simulation, network and third-party work. Image traces found short downloads with longer waits before request and display; they did not isolate one script as the remaining cause. Observed trace subphases and Lighthouse’s simulated headline LCP are different measurements and should not be added together.</p>
<p class="foot"><a href="https://developers.google.com/speed/docs/insights/v5/about">Google’s measurement guidance</a> · <a href="report-assets/retained-speed-readings.json">Latest saved readings</a> · <a href="report-assets/speed-comparison.json">Chart data</a></p>
<details><summary>Source reports for the latest 18 readings</summary><ul>''' + report_links + '''</ul></details>
<details><summary>Original detailed reports and experiment archive</summary><p>Preserved for traceability. Older stage figures and recommendations are historical; the current decisions and measurements are summarized above.</p><ul>''' + archive_links + '''</ul></details>
</main></body></html>'''
(ROOT / 'speed-summary.html').write_text(document)
(ROOT / 'report-assets/speed-summary-index.json').write_text(json.dumps({'updated': '2026-12-14', 'compiled_reports': archive, 'covered_fixes': [row['label'] for row in proposal['rows']], 'source_readings': 'report-assets/retained-speed-readings.json', 'retained_groups': [label for label, _, _, _ in groups], 'removed_trial_groups': [label for label, _ in trials]}, ensure_ascii=False, indent=2) + '\n')
print('Consolidated 17 detailed fixes into seven groups; six current page/device batches and five removed-trial groups included.')
