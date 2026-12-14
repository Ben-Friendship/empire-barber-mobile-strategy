"""Keep every report's current results synchronized without rewriting old tests."""
import hashlib
import json
import re
from datetime import date
from html import escape, unescape
from pathlib import Path
from urllib.parse import parse_qsl, urlencode, urlsplit, urlunsplit
from speed_comparison import current_comparison_rows, comparison_version, speed_comparison_charts

ROOT = Path(__file__).resolve().parents[1]
CURRENT = {'optimization-report.html', 'speed-summary.html', 'speed-action-details.html', 'draft-review.html'}
PROPOSALS = {'index.html', 'top-3-strategies.html'}
START = '<!-- synchronized-results:start -->'
END = '<!-- synchronized-results:end -->'
ORIGINAL_START = '<!-- historical-original:start -->'
ORIGINAL_END = '<!-- historical-original:end -->'
rows = current_comparison_rows()
latest = [row for row in rows if row['Version'] == 'Latest recorded draft']
version = comparison_version(rows)
recorded_date = json.loads((ROOT / 'report-assets/retained-speed-readings.json').read_text())['date']
display_date = date.fromisoformat(recorded_date).strftime('%d %B %Y')
manifest_path = ROOT / 'report-assets/document-status.json'
previous = json.loads(manifest_path.read_text()) if manifest_path.exists() else {'documents': {}}
summary_link = f'speed-summary.html?results={version}#measurements'
action_link = f'optimization-report.html?results={version}#action-speed'

STYLE = '''<style id="synchronized-results-styles">
.report-current{font:16px/1.6 system-ui,-apple-system,Segoe UI,sans-serif;color:inherit;margin:18px 0 26px}
.report-current h1{font-size:26px;line-height:1.2;letter-spacing:normal;max-width:none;margin:12px 0;font-weight:600}
.report-current h2{font-size:20px;line-height:1.3;letter-spacing:normal;margin:12px 0;font-weight:600}
.report-current p{margin:10px 0}.report-current .report-current-table{overflow-x:auto}
.report-current table{width:100%;border-collapse:collapse;font:14px/1.5 system-ui,sans-serif;table-layout:auto}
.report-current th,.report-current td{text-align:left;vertical-align:top;padding:10px 12px 10px 0;border:0;border-bottom:1px solid var(--border,#d9d9de);white-space:nowrap}
.report-current th{font-weight:600}.report-current .speed-comparison{margin:24px 0}
.report-current a{text-underline-offset:3px}.report-archive{margin:28px 0;border-top:1px solid var(--border,#d9d9de);padding-top:16px}
.report-archive>summary{font:600 17px/1.5 system-ui,sans-serif;cursor:pointer}.historical-context{font:15px/1.6 system-ui,sans-serif;margin:14px 0}
</style>'''
ARCHIVE_SCRIPT = '''<script id="historical-report-loader">
(() => {
  const archive = document.getElementById('historical-record');
  if (!archive) return;
  archive.addEventListener('toggle', () => {
    if (!archive.open || archive.dataset.initialized) return;
    archive.dataset.initialized = 'true';
    archive.querySelectorAll('template[data-historical-script]').forEach(template => {
      const original = template.content.querySelector('script');
      const script = document.createElement('script');
      for (const attr of original.attributes) script.setAttribute(attr.name, attr.value);
      script.textContent = original.textContent;
      template.replaceWith(script);
    });
  });
})();
</script>'''


def snapshot(charts=False, heading='Latest saved draft results'):
    table_rows = ''.join(
        '<tr data-current-reading="' + escape(row['Device'] + '|' + row['Page'], quote=True) + '"><td>'
        + '</td><td>'.join(escape(value) for value in [row['Device'].title(), row['Page'], f"{row['Seconds']:g} s", f"{row['Minimum']:g}–{row['Maximum']:g} s"])
        + '</td></tr>' for row in latest
    )
    return (
        START + f'<aside class="report-current" data-result-set="{version}" aria-label="Latest saved draft results">'
        + '<h2>' + escape(heading) + '</h2>'
        + f'<p>Current result summary · {display_date} · Prepared in the unpublished draft.</p>'
        + '<div class="report-current-table"><table><thead><tr><th>Device</th><th>Page</th><th>LCP</th><th>Range</th></tr></thead><tbody>'
        + table_rows + '</tbody></table></div>'
        + '<p>Each median is the middle of three simulated readings. Page batches come from different stages. Google’s Good LCP target is 2.5 seconds or less; individual loads can be slower.</p>'
        + (speed_comparison_charts() if charts else '')
        + f'<p><a href="{action_link}">Complete Action List</a> · <a href="{summary_link}">Current speed improvements and test results</a></p>'
        + '</aside>' + END
    )


def chart_fingerprints(document):
    result = []
    for attrs, payload in re.findall(r'<script\b([^>]*)>(.*?)</script>', document, re.S):
        if 'data-viz-chart' not in attrs:
            continue
        config = json.loads(payload)
        unchanged = {key: value for key, value in config.items() if key not in ('title', 'description')}
        result.append(hashlib.sha256(json.dumps(unchanged, sort_keys=True).encode()).hexdigest())
    return result


def historical_body(document):
    if ORIGINAL_START in document:
        body = document.split(ORIGINAL_START, 1)[1].split(ORIGINAL_END, 1)[0]
        body = re.sub(r'<template data-historical-script>\s*(<script\b.*?</script>)\s*</template>', r'\1', body, flags=re.S)
    else:
        body = re.search(r'<body\b[^>]*>(.*)</body>', document, re.S)[1]
    fingerprints = chart_fingerprints(body)

    def label_chart(match):
        attrs, payload = match[1], match[2]
        if 'data-viz-chart' not in attrs:
            return match[0]
        config = json.loads(payload)
        title = config.get('title', '')
        if not title.startswith('Historical — '):
            config['title'] = 'Historical — ' + title
        description = config.get('description', '')
        if not description.startswith('Earlier test round;'):
            config['description'] = 'Earlier test round; not the latest draft result. ' + description
        return '<script' + attrs + '>' + json.dumps(config, ensure_ascii=False).replace('<', '\\u003c') + '</script>'

    body = re.sub(r'<script\b([^>]*)>(.*?)</script>', label_chart, body, flags=re.S)
    body = re.sub(r'(<h1\b[^>]*>)(?!Historical test: )', r'\1Historical test: ', body, count=1)
    headings = {
        'Fresh results': 'Results from this earlier round',
        'Current mobile readings': 'Mobile readings from this earlier round',
        'Final measurements': 'Measurements at the end of this earlier round',
        'Final mobile comparison': 'Mobile comparison from this earlier round',
        'What remains': 'Remaining findings in this earlier round',
        'What remains unresolved': 'Unresolved findings in this earlier round',
        'Remaining work': 'Work recommended in this earlier round',
        'What still needs attention': 'Findings in this earlier round',
        'Still needs attention': 'Findings in this earlier round',
        'Decision and next action': 'Decision and recommendation in this earlier round',
        'Decision and remaining problem': 'Decision and remaining finding in this earlier round',
        'Desktop grid movement still needs work': 'Desktop grid movement observed in this earlier round',
    }
    for old, new in headings.items():
        body = re.sub(r'(<h2\b[^>]*>)' + re.escape(old) + r'(</h2>)', lambda match: match[1] + new + match[2], body)
    body = re.sub(r'<main\b', '<div data-original-main', body)
    body = body.replace('</main>', '</div>')

    def defer_script(match):
        attrs = match[1]
        if re.search(r'type=["\']application/(?:json|ld\+json)["\']', attrs):
            return match[0]
        return '<template data-historical-script>' + match[0] + '</template>'

    body = re.sub(r'<script\b([^>]*)>.*?</script>', defer_script, body, flags=re.S)
    assert chart_fingerprints(body) == fingerprints
    return body, fingerprints



def main():
    documents = {}
    for path in sorted(ROOT.glob('*.html')):
        text = path.read_text()
        text = re.sub(re.escape(START) + r'.*?' + re.escape(END), '', text, flags=re.S)
        text = re.sub(r'<style id="synchronized-results-styles">.*?</style>', '', text, flags=re.S)
        if path.name in CURRENT:
            status = 'current'
            if path.name in {'speed-action-details.html', 'draft-review.html'}:
                text = re.sub(r'</h1>', '</h1>' + snapshot(charts=path.name == 'speed-action-details.html'), text, count=1)
            fingerprints = []
        elif path.name in PROPOSALS:
            status = 'earlier-proposal'
            notice = (START + f'<aside class="report-current" data-result-set="{version}"><h2>Earlier strategy proposal</h2>'
                      '<p>This page preserves an earlier proposal and its mockups. Draft decisions and current results are recorded in the updated Action List.</p>'
                      + f'<p><a href="{action_link}">Complete Action List</a> · <a href="{summary_link}">Current speed results</a></p></aside>' + END)
            text = re.sub(r'(<body\b[^>]*>)', lambda match: match[0] + notice, text, count=1)
            fingerprints = []
        else:
            status = 'historical-test'
            original, fingerprints = historical_body(text)
            old = previous['documents'].get(path.name, {}).get('historical_chart_fingerprints')
            if old is not None and old != fingerprints:
                raise ValueError('Historical chart data changed: ' + path.name)
            head = text[:text.index('</head>')]
            head = re.sub(r'<title>(.*?)</title>', lambda match: '<title>' + (match[1] if match[1].endswith(' — test archive') else match[1] + ' — test archive') + '</title>', head, count=1, flags=re.S)
            text = (head + '</head><body><main>' + snapshot(charts=True)
                    + '<details id="historical-record" class="report-archive" data-historical-report><summary>Original test report and graphs — historical</summary>'
                    + '<p class="historical-context">The following observations, recommendations and graphs describe this earlier test round. They are preserved as evidence, not as the latest draft status. Use the current results above for the updated figures.</p>'
                    + ORIGINAL_START + original + ORIGINAL_END + '</details></main>' + ARCHIVE_SCRIPT + '</body></html>')
        text = text.replace('</head>', STYLE + '</head>', 1) if status != 'current' or path.name in {'speed-action-details.html', 'draft-review.html'} else text
        meta = '<script type="application/json" id="report-document-status">' + json.dumps({'status': status, 'resultSet': version, 'currentReport': summary_link}) + '</script>'
        text = re.sub(r'<script type="application/json" id="report-document-status">.*?</script>', '', text, flags=re.S)
        text = text.replace('</body>', meta + '</body>', 1)
        def refresh_link(match):
            href = urlsplit(unescape(match[1]))
            own_site = href.netloc == 'ben-friendship.github.io' and href.path.startswith('/empire-barber-mobile-strategy/')
            if ((href.scheme or href.netloc) and not own_site) or not href.path.endswith('.html'):
                return match[0]
            query = [(key, value) for key, value in parse_qsl(href.query, keep_blank_values=True) if key != 'results']
            query.append(('results', version))
            return 'href="' + escape(urlunsplit(href._replace(query=urlencode(query))), quote=True) + '"'
        text = re.sub(r'href="([^"]+)"', refresh_link, text)
        path.write_text(text)
        documents[path.name] = {'status': status, 'result_set': version, 'historical_chart_fingerprints': fingerprints}

    data_files = {}
    current_data = {'retained-speed-readings.json', 'speed-comparison.json', 'speed-comparison-sources.json', 'speed-proposal.json', 'speed-summary-index.json'}
    for path in sorted((ROOT / 'report-assets').glob('*.json')):
        if path == manifest_path:
            continue
        status = 'current' if path.name in current_data else 'mixed-trial-history' if path.name == 'product-loading-followup.json' else 'historical-test-data'
        data_files[str(path.relative_to(ROOT))] = status
    manifest = {'updated': recorded_date, 'result_set': version, 'current_source': 'report-assets/retained-speed-readings.json', 'documents': documents, 'data_files': data_files}
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + '\n')
    readme_rows = []
    for page in ('Homepage', 'Product', 'Hair Clippers'):
        desktop = next(row for row in latest if row['Page'] == page and row['Device'] == 'desktop')
        mobile = next(row for row in latest if row['Page'] == page and row['Device'] == 'mobile')
        readme_rows.append(f"| {page} | {desktop['Seconds']:g} s | {desktop['Minimum']:g}–{desktop['Maximum']:g} s | {mobile['Seconds']:g} s | {mobile['Minimum']:g}–{mobile['Maximum']:g} s |")
    (ROOT / 'README.md').write_text('''# Empire Barber Supply reports

    [Complete Action List](https://ben-friendship.github.io/empire-barber-mobile-strategy/optimization-report.html) · [Consolidated speed report](https://ben-friendship.github.io/empire-barber-mobile-strategy/speed-summary.html) · [Draft review](https://ben-friendship.github.io/empire-barber-mobile-strategy/draft-review.html)

    The Action List contains 20 items with Problem, Proposed action and Benefit columns, draft status, mockups and relevant page links. Shopify publication is not approved. Keep original audited problems and shopper benefits separate from test commentary.

    ## Latest saved draft results

    ''' + display_date + ''' · Each figure is the median of three simulated readings. Page batches come from different stages; these are not new tests run during this document update.

    | Page | Desktop LCP | Desktop range | Mobile LCP | Mobile range |
    | --- | ---: | ---: | ---: | ---: |
    ''' + '\n'.join(readme_rows) + '''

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
    '''.replace('\n    ', '\n').rstrip() + '\n')
    readme = (ROOT / 'README.md').read_text()
    for filename in ('optimization-report.html', 'speed-summary.html', 'draft-review.html'):
        readme = readme.replace(filename + ')', filename + '?results=' + version + ')')
    (ROOT / 'README.md').write_text(readme)
    print(f'Synchronized {len(documents)} documents to result set {version}; original trial values preserved.')


if __name__ == "__main__":
    main()
